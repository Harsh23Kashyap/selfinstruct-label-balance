"""Sealed extension runner: binary label balance in released Self-Instruct data (see PROTOCOL.md)."""
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import labels as L  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new, sha256_file  # noqa: E402

COHORT_TASKS = 500
MARGIN = 0.05
PRECISION_FLOOR = 0.025
REPS = 10000
SEED = 20261205


def key_order(k):
    return hashlib.sha256(k.encode("utf-8")).hexdigest()


def evaluation_cohort(task_labels, limit):
    keys = sorted(task_labels, key=key_order)
    return {k: task_labels[k] for k in keys[:limit]} if limit else task_labels


def bootstrap_share(task_labels, reps, seed):
    import random
    rng = random.Random(seed)
    groups = list(task_labels.values())
    stats = []
    for _ in range(reps):
        r = [groups[rng.randrange(len(groups))] for _ in groups]
        stats.append(sum(sum(g) for g in r) / sum(len(g) for g in r))
    stats.sort()
    return stats[int(0.025 * reps)], stats[int(0.975 * reps) - 1]


def within_task_imbalance(task_labels, min_n=3):
    rows = [v for v in task_labels.values() if len(v) >= min_n]
    if not rows:
        return {"tasks": 0, "observed": None, "expected_if_fair": None}
    from math import comb
    obs = sum(abs(2 * sum(v) / len(v) - 1) for v in rows) / len(rows)
    exp = sum(sum(comb(len(v), k) * 0.5 ** len(v) * abs(2 * k / len(v) - 1) for k in range(len(v) + 1)) for v in rows) / len(rows)
    return {"tasks": len(rows), "observed": obs, "expected_if_fair": exp}


def summarize(task_labels, reps, seed):
    p, n = L.pooled_share(task_labels)
    lo, hi = bootstrap_share(task_labels, reps, seed)
    return {"tasks": len(task_labels), "instances": n, "yes_share": p, "ci95": [lo, hi], "half_width": (hi - lo) / 2,
            "concordance": L.concordance(task_labels), "within_task_imbalance": within_task_imbalance(task_labels)}


def classify(ci, margin):
    lo, hi = ci
    if 0.5 - margin < lo and hi < 0.5 + margin:
        return "balanced within margin"
    if hi < 0.5 - margin or lo > 0.5 + margin:
        return "imbalanced beyond margin"
    return "inconclusive"


def run(pkg, out_dir):
    problems = check_seal(pkg)
    if problems:
        raise SystemExit(f"seal check failed: {problems}")
    out_path = os.path.join(out_dir, "extension.json")
    if os.path.exists(out_path):
        raise SystemExit(f"refusing to overwrite {out_path}")
    progress = os.path.join(out_dir, "progress.jsonl")
    os.makedirs(out_dir, exist_ok=True)
    append_progress(progress, {"t": time.time(), "event": "start"})
    si = evaluation_cohort(L.labelled(L.self_instruct_tasks(), L.YES_NO, "eval"), COHORT_TASKS)
    sn = L.labelled(L.superni_tasks(), L.YES_NO, "eval")
    si_tf = evaluation_cohort(L.labelled(L.self_instruct_tasks(), L.TRUE_FALSE, "eval"), COHORT_TASKS)
    primary = summarize(si, REPS, SEED)
    record = {
        "label": "actual local execution",
        "inputs": {rel: sha256_file(L.path(rel)) for rel in (L.SI_FILE, L.SN_FILE)},
        "settings": {"cohort_tasks": COHORT_TASKS, "margin": MARGIN, "precision_floor": PRECISION_FLOOR, "reps": REPS, "seed": SEED},
        "primary": primary,
        "primary_outcome": classify(primary["ci95"], MARGIN) if primary["half_width"] <= PRECISION_FLOOR else "inconclusive (precision floor missed)",
        "mechanism_check": {
            "concordance_gap": (primary["concordance"]["expected"] - primary["concordance"]["observed"])
            if primary["concordance"]["tasks"] else None,
            "threshold": 0.2,
        },
        "control_superni": summarize(sn, REPS, SEED),
        "secondary_true_false": summarize(si_tf, REPS, SEED),
    }
    gap = record["mechanism_check"]["concordance_gap"]
    record["mechanism_check"]["passed"] = gap is not None and gap >= 0.2
    with open_new(out_path) as f:
        json.dump(record, f, indent=1)
    append_progress(progress, {"t": time.time(), "event": "done", "outcome": record["primary_outcome"]})
    return record


if __name__ == "__main__":
    print(json.dumps(run(PKG, os.path.join(PKG, "results", "extension")), indent=1))
