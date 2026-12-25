"""Instance construction, checking and file I/O. Every generator takes a random.Random."""
import hashlib
import math
import random

import numpy as np

REL_TOL = 1e-9  # same rule as include/tsp_utils.h


def euclidean(points):
    n = len(points)
    d = np.zeros((n, n))
    for i in range(n):
        for j in range(i + 1, n):
            dx, dy = points[i][0] - points[j][0], points[i][1] - points[j][1]
            d[i, j] = d[j, i] = math.sqrt(dx * dx + dy * dy)
    return d


def uniform(rng, n):
    """Distinct uniform points in [0, 100]^2."""
    points = []
    while len(points) < n:
        p = (rng.uniform(0, 100), rng.uniform(0, 100))
        if p not in points:
            points.append(p)
    return euclidean(points)


def clustered(rng, n, clusters=4, sigma=2.5):
    """Gaussian points around random centres; each point picks its cluster at random."""
    centres = [(rng.uniform(10, 90), rng.uniform(10, 90)) for _ in range(clusters)]
    points = []
    while len(points) < n:
        cx, cy = rng.choice(centres)
        p = (rng.gauss(cx, sigma), rng.gauss(cy, sigma))
        if p not in points:
            points.append(p)
    return euclidean(points)


def grid(rng, n, spacing=10.0):
    """Random distinct nodes of a square lattice that has at least 1.5 n nodes."""
    side = math.ceil(math.sqrt(1.5 * n))
    nodes = [(x * spacing, y * spacing) for x in range(side) for y in range(side)]
    return euclidean(rng.sample(nodes, n))


def nonmetric(rng, n):
    """Symmetric weights uniform in [1, 100], redrawn until a triangle violation exists."""
    while True:
        d = np.zeros((n, n))
        for i in range(n):
            for j in range(i + 1, n):
                d[i, j] = d[j, i] = rng.uniform(1, 100)
        if not is_metric(d):
            return d


def adversarial(rng, n, big):
    """Star that forces MST shortcuts onto edges of weight `big` (proof: docs/correctness_proofs.md).

    Depot edges lie in [1, 1.2]. A random Hamiltonian path over the leaves, never joining
    consecutive indices, has edges in [1.5, 2]. Every other leaf pair costs `big`.
    """
    if n < 6 or big < 3:
        raise ValueError("adversarial needs n >= 6 and M >= 3")
    leaves = list(range(1, n))
    while True:
        rng.shuffle(leaves)
        if all(abs(a - b) != 1 for a, b in zip(leaves, leaves[1:])):
            break
    d = np.full((n, n), float(big))
    np.fill_diagonal(d, 0.0)
    for v in range(1, n):
        d[0, v] = d[v, 0] = rng.uniform(1.0, 1.2)
    for a, b in zip(leaves, leaves[1:]):
        d[a, b] = d[b, a] = rng.uniform(1.5, 2.0)
    return d


METRIC = {"uniform": uniform, "clustered": clustered, "grid": grid}


def worst_violation(d):
    """Largest d(i,j) - d(i,k) - d(k,j) over all triples (0 if none is positive)."""
    return max(0.0, max(float((d - d[:, k, None] - d[None, k, :]).max()) for k in range(len(d))))


def is_metric(d, violation=None):
    violation = worst_violation(d) if violation is None else violation
    return violation <= REL_TOL * max(1.0, float(d.max()))


def verify(family, d):
    """Raise if an instance lacks the properties its family promises; return its worst violation."""
    n = len(d)
    off = d[~np.eye(n, dtype=bool)]
    if not (np.isfinite(d).all() and (np.diag(d) == 0).all() and (off > 0).all() and (d == d.T).all()):
        raise ValueError(f"{family}: malformed matrix")
    violation = worst_violation(d)
    if is_metric(d, violation) != (family in METRIC):
        raise ValueError(f"{family}: wrong metric status")
    if family == "adversarial":
        leaf = d[1:, 1:][~np.eye(n - 1, dtype=bool)]
        if not d[0, 1:].max() < leaf.min():
            raise ValueError("adversarial: star is not the unique MST")
        if not all(d[i, i + 1] == d.max() for i in range(1, n - 1)):
            raise ValueError("adversarial: preorder does not use the expensive edges")
    return violation


def make(master_seed, family, n, index, big=None):
    """Build and verify one instance. M is not part of the seed: M is the only thing that changes."""
    seed = f"{master_seed}:{family}:{n}:{index}"
    rng = random.Random(seed)
    if family == "adversarial":
        d = adversarial(rng, n, big)
    elif family == "nonmetric":
        d = nonmetric(rng, n)
    else:
        d = METRIC[family](rng, n)
    return seed, d, verify(family, d)


def to_text(d, comment):
    rows = "\n".join(" ".join(repr(float(x)) for x in row) for row in d)
    return f"# {comment}\n{len(d)}\n{rows}\n"


def sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()
