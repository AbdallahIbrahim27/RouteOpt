"""Run every benchmark job in random order, one fresh process per measurement.

Jobs run one at a time: parallel runs would compete for the CPU and distort timings.
Every job leaves one CSV row, including timeouts, unsupported sizes and failures.
"""
import argparse
import csv
import datetime
import json
import os
import platform
import random
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generators"))
from generate_instances import instance_id  # noqa: E402

EXE = ROOT / "build" / ("routeopt.exe" if os.name == "nt" else "routeopt")
FIELDS = ["run_order", "block", "family", "n", "M", "instance", "instance_seed", "instance_sha256",
          "algorithm", "repeat", "status", "exit_code", "cost", "cost_recomputed", "cost_python",
          "tour_valid", "runtime_ms", "iterations", "peak_rss_before_kb", "peak_rss_kb", "aux_bytes",
          "matrix_bytes", "mst_weight", "is_metric", "worst_triangle_violation", "guarantee_applies",
          "tour", "timeout_ms", "warmup_calls", "min_batch_ms", "started_utc", "error"]


def out_dir(profile):
    return ROOT / ("data/raw" if profile == "full" else "data/smoke")


def cpu_name():
    if os.name == "nt":
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"HARDWARE\DESCRIPTION\System\CentralProcessor\0") as k:
            return winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
    return platform.processor()


def environment(config, profile):
    battery = psutil.sensors_battery()
    return {
        "cpu": cpu_name(), "physical_cores": psutil.cpu_count(logical=False),
        "logical_cores": psutil.cpu_count(), "ram_total_gb": round(psutil.virtual_memory().total / 2**30, 2),
        "ram_available_gb_at_start": round(psutil.virtual_memory().available / 2**30, 2),
        "cpu_load_percent_at_start": psutil.cpu_percent(interval=1),
        "on_ac_power": battery.power_plugged if battery else None,
        "os": platform.platform(), "python": platform.python_version(),
        "packages": {p: version(p) for p in ("numpy", "matplotlib", "psutil")},
        "routeopt_build": json.loads(subprocess.check_output([str(EXE), "--version"], text=True)),
        "timed_region": "solver call only (std::chrono::steady_clock); parsing, validation, metric check, "
                        "tour verification and output are excluded",
        "memory_method": "Windows PeakWorkingSetSize of the whole process, read after the solver; "
                         "includes the runtime, the matrix and parsing buffers",
        "profile": profile, "config": {**config, "profiles": {profile: config["profiles"][profile]}},
    }


def read_matrix(path):
    lines = [s for s in path.read_text().splitlines() if s and s[0] != "#"]
    return [[float(x) for x in row.split()] for row in lines[1:]]


def build_jobs(config, profile):
    jobs = []
    for b in config["profiles"][profile]["blocks"]:
        for family in b["families"]:
            for algorithm, sizes in b["algorithms"].items():
                for n in sizes:
                    for big in b.get("M", [None]):
                        for i in range(b["instances"]):
                            for rep in range(b["repeats"]):
                                jobs.append((b, family, algorithm, n, big, i, rep))
    random.Random(config["order_seed"]).shuffle(jobs)
    return jobs


def run_job(job, order, config, folder, manifest, matrices):
    b, family, algorithm, n, big, i, rep = job
    name = instance_id(family, n, i, big)
    limit = b.get("timeout_ms", config["timeout_ms"])
    path = folder / f"{name}.txt"
    row = dict.fromkeys(FIELDS, "")
    row.update(run_order=order, block=b["name"], family=family, n=n, M="" if big is None else big,
               instance=name, instance_seed=manifest[name]["seed"], instance_sha256=manifest[name]["sha256"],
               algorithm=algorithm, repeat=rep, matrix_bytes=8 * n * n, timeout_ms=limit,
               warmup_calls=config["warmup_calls"], min_batch_ms=config["min_batch_ms"],
               started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds"))
    cmd = [str(EXE), "--algorithm", algorithm, "--input", str(path), "--json", "--timeout-ms", str(limit),
           "--warmup", str(config["warmup_calls"]), "--min-batch-ms", str(config["min_batch_ms"])]
    try:
        # The solver enforces its own limit; this outer limit only catches a hang.
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=limit / 1000 + 30)
        row["exit_code"] = p.returncode
        res = json.loads(p.stdout)
    except subprocess.TimeoutExpired:
        row.update(status="timeout", error="killed by the outer time limit")
        return row
    except json.JSONDecodeError:
        row.update(status="crash", error=p.stderr.strip()[:200])
        return row
    for key in FIELDS:
        if key in res and key not in ("n", "algorithm") and res[key] is not None:
            row[key] = res[key]
    if res["status"] == "ok":
        tour = res["tour"]
        if name not in matrices:
            matrices[name] = read_matrix(path)
        d = matrices[name]
        cost = sum(d[a][c] for a, c in zip(tour, tour[1:]))
        row.update(cost_python=repr(cost), tour="-".join(map(str, tour)))
        good = tour[0] == tour[-1] == 0 and sorted(tour[:-1]) == list(range(n))
        if not good or abs(cost - res["cost"]) > 1e-6 * max(1.0, cost):
            row.update(status="verification_failed", error="Python check of tour or cost failed")
    return row


def benchmark(profile):
    config = json.loads((ROOT / "benchmarks/benchmark_config.json").read_text())
    folder = ROOT / "data/instances" / profile
    manifest = json.loads((folder / "manifest.json").read_text())
    out = out_dir(profile)
    out.mkdir(parents=True, exist_ok=True)
    env = environment(config, profile)
    env["started"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    jobs = build_jobs(config, profile)
    counts, matrices, start = {}, {}, time.time()
    partial = out / "results.partial.csv"  # renamed only when every job has a row
    with open(partial, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        for order, job in enumerate(jobs):
            row = run_job(job, order, config, folder, manifest, matrices)
            w.writerow(row)
            f.flush()
            counts[row["status"]] = counts.get(row["status"], 0) + 1
            if (order + 1) % 500 == 0:
                print(f"  {order + 1}/{len(jobs)} runs, {time.time() - start:.0f} s", flush=True)
    partial.replace(out / "results.csv")
    env.update(elapsed_seconds=round(time.time() - start, 1), runs=len(jobs), status_counts=counts)
    (out / "environment.json").write_text(json.dumps(env, indent=1) + "\n", newline="\n")
    print(f"{len(jobs)} runs in {env['elapsed_seconds']} s: {counts}")
    if set(counts) - {"ok", "timeout", "unsupported"}:
        raise SystemExit("some runs failed; see the status column")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--profile", default="smoke", choices=["smoke", "full"])
    benchmark(p.parse_args().profile)
