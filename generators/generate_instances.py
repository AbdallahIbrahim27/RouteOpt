"""Generate every instance of a profile, plus a manifest with seeds and SHA-256 hashes.

    python generators/generate_instances.py --profile full
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generators"))
import instance_utils as iu  # noqa: E402


def specs(cfg):
    """Unique (family, n, index, M) tuples needed by all blocks of a profile."""
    out = {}
    for block in cfg["blocks"]:
        for family in block["families"]:
            for n in sorted({n for sizes in block["algorithms"].values() for n in sizes}):
                for big in block.get("M", [None]):
                    for i in range(block["instances"]):
                        out[instance_id(family, n, i, big)] = (family, n, i, big)
    return out


def instance_id(family, n, index, big):
    return f"{family}_n{n:03d}_i{index:02d}" + (f"_M{big}" if big is not None else "")


def generate(profile):
    config = json.loads((ROOT / "benchmarks/benchmark_config.json").read_text())
    cfg = config["profiles"][profile]
    out = ROOT / "data/instances" / profile
    out.mkdir(parents=True, exist_ok=True)
    manifest_path = out / "manifest.json"
    old = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    manifest = {}
    for name, (family, n, i, big) in specs(cfg).items():
        seed, d, violation = iu.make(config["master_seed"], family, n, i, big)
        text = iu.to_text(d, f"{name} seed={seed}")
        digest = iu.sha256(text)
        if name in old and old[name]["sha256"] != digest:
            raise SystemExit(f"{name}: regenerated instance differs from the recorded hash")
        (out / f"{name}.txt").write_text(text, newline="\n")
        manifest[name] = {"family": family, "n": n, "index": i, "M": big, "seed": seed,
                          "is_metric": iu.is_metric(d, violation), "worst_violation": violation,
                          "sha256": digest}
    manifest_path.write_text(json.dumps(manifest, indent=1) + "\n", newline="\n")
    print(f"{len(manifest)} instances verified and written to {out}")
    return manifest


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--profile", default="smoke", choices=["smoke", "full"])
    generate(p.parse_args().profile)
