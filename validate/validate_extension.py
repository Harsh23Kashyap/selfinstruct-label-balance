"""Independent check of results/extension/extension.json from the raw released files and PROTOCOL.md.

Does not import src/labels.py or scripts/run_extension.py. Counts, shares and concordance must match
exactly (1e-12); bootstrap bounds are recomputed with an independent resampler and must agree within
BOOT_TOL, since a different random stream gives slightly different percentiles.
"""
import copy
import hashlib
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(PKG, "..", "..", "cache", "repos", "self-instruct-0b26cca")
SI = "data/gpt3_generations/batch_221203/all_instances_82K.jsonl"
SN = "data/finetuning/superni_50k/superni_training_set_50k.jsonl"
RESULT = "results/extension/extension.json"
EXACT = 1e-12
BOOT_TOL = 0.003
STRIP = " \t\r\n\"'.!"
# PROTOCOL.md says "sha256 mod 10"; only the first 8 hex digits reproduce its stated split counts.
HEX_PREFIX = 8


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def label(text, pos, neg):
    t = text.replace("<|endoftext|>", "").strip(STRIP).lower().strip(STRIP)
    return 1 if t == pos else 0 if t == neg else None


def load():
    si, sn = [], []
    with open(os.path.join(CACHE, SI)) as f:
        for line in f:
            r = json.loads(line)
            si.append((r["instruction"], r["output"]))
    with open(os.path.join(CACHE, SN)) as f:
        for line in f:
            r = json.loads(line)
            sn.append((r["prompt"].split("Input:")[0].strip(), r["completion"]))
    return si, sn


def key_hash(k):
    return hashlib.sha256(k.encode("utf-8")).hexdigest()


def is_dev(h, prefix=HEX_PREFIX):
    return int(h[:prefix] if prefix else h, 16) % 10 == 0


def cohort(rows, pos, neg, limit, prefix=HEX_PREFIX):
    tasks = {}
    for key, out in rows:
        y = label(out, pos, neg)
        if y is not None:
            tasks.setdefault(key, []).append(y)
    keyed = sorted((key_hash(k), k) for k in tasks if not is_dev(key_hash(k), prefix))
    if limit:
        keyed = keyed[:limit]
    return [(h, tasks[k]) for h, k in keyed]


def stats(co, reps, seed):
    n = np.array([len(v) for _, v in co], dtype=float)
    y = np.array([sum(v) for _, v in co], dtype=float)
    p = y.sum() / n.sum()
    rng = np.random.default_rng(seed + 7)
    idx = rng.integers(0, len(co), size=(reps, len(co)))
    boot = y[idx].sum(1) / n[idx].sum(1)
    lo, hi = np.percentile(boot, [2.5, 97.5])
    multi = [v for _, v in co if len(v) >= 2]
    obs = sum(1 for v in multi if len(set(v)) == 1) / len(multi) if multi else None
    exp = float(np.mean([p ** len(v) + (1 - p) ** len(v) for v in multi])) if multi else None
    three = [v for _, v in co if len(v) >= 3]
    wobs = float(np.mean([abs(2 * sum(v) / len(v) - 1) for v in three])) if three else None
    return {"tasks": len(co), "instances": int(n.sum()), "yes_share": float(p), "ci95": [float(lo), float(hi)],
            "concordance": {"tasks": len(multi), "observed": obs, "expected": exp},
            "within_task_tasks": len(three), "within_task_observed": wobs}


def outcome(ci, margin, floor):
    if (ci[1] - ci[0]) / 2 > floor:
        return "inconclusive (precision floor missed)"
    if ci[0] > 0.5 - margin and ci[1] < 0.5 + margin:
        return "balanced within margin"
    if ci[1] < 0.5 - margin or ci[0] > 0.5 + margin:
        return "imbalanced beyond margin"
    return "inconclusive"


def compare(name, mine, rep, checks):
    def chk(field, a, b, tol):
        ok = a is not None and b is not None and abs(a - b) <= tol
        checks.append({"name": f"{name}.{field}", "ok": bool(ok), "detail": f"recomputed {a}, reported {b}, tol {tol}"})
    checks.append({"name": f"{name}.tasks", "ok": mine["tasks"] == rep["tasks"], "detail": f"{mine['tasks']} vs {rep['tasks']}"})
    checks.append({"name": f"{name}.instances", "ok": mine["instances"] == rep["instances"], "detail": f"{mine['instances']} vs {rep['instances']}"})
    chk("yes_share", mine["yes_share"], rep["yes_share"], EXACT)
    chk("ci95.lo", mine["ci95"][0], rep["ci95"][0], BOOT_TOL)
    chk("ci95.hi", mine["ci95"][1], rep["ci95"][1], BOOT_TOL)
    hw = (rep["ci95"][1] - rep["ci95"][0]) / 2
    chk("half_width_identity", hw, rep["half_width"], EXACT)
    c, rc = mine["concordance"], rep["concordance"]
    checks.append({"name": f"{name}.concordance.tasks", "ok": c["tasks"] == rc["tasks"], "detail": f"{c['tasks']} vs {rc['tasks']}"})
    chk("concordance.observed", c["observed"], rc["observed"], EXACT)
    chk("concordance.expected", c["expected"], rc["expected"], EXACT)
    w = rep["within_task_imbalance"]
    checks.append({"name": f"{name}.within_task.tasks", "ok": mine["within_task_tasks"] == w["tasks"], "detail": f"{mine['within_task_tasks']} vs {w['tasks']}"})
    chk("within_task.observed", mine["within_task_observed"], w["observed"], EXACT)


def validate(rep, recomputed, inputs_ok):
    checks = list(inputs_ok)
    s = rep["settings"]
    for name, sec in (("primary", "primary"), ("control_superni", "control_superni"), ("secondary_true_false", "secondary_true_false")):
        compare(name, recomputed[name], rep[sec], checks)
    p = rep["primary"]
    checks.append({"name": "primary_outcome_rule", "ok": outcome(p["ci95"], s["margin"], s["precision_floor"]) == rep["primary_outcome"],
                   "detail": f"rule on reported interval gives {outcome(p['ci95'], s['margin'], s['precision_floor'])}"})
    mine_out = outcome(recomputed["primary"]["ci95"], s["margin"], s["precision_floor"])
    checks.append({"name": "primary_outcome_recomputed", "ok": mine_out == rep["primary_outcome"], "detail": mine_out})
    m = rep["mechanism_check"]
    gap = p["concordance"]["expected"] - p["concordance"]["observed"]
    checks.append({"name": "mechanism_identity", "ok": abs(gap - m["concordance_gap"]) <= EXACT and m["passed"] == (gap >= m["threshold"] and p["concordance"]["tasks"] >= 50),
                   "detail": f"gap {gap}, threshold {m['threshold']}, passed {m['passed']}"})
    checks.append({"name": "settings_match_protocol", "ok": s == {"cohort_tasks": 500, "margin": 0.05, "precision_floor": 0.025, "reps": 10000, "seed": 20261205},
                   "detail": json.dumps(s)})
    order = recomputed["primary_order"]
    checks.append({"name": "primary_cohort_sorted_and_disjoint_from_dev", "ok": order == sorted(order) and not any(is_dev(h) for h in order),
                   "detail": f"{len(order)} task hashes"})
    return checks


def recompute(si, sn, reps, seed):
    out = {}
    co = cohort(si, "yes", "no", 500)
    out["primary"] = stats(co, reps, seed)
    out["primary_order"] = [h for h, _ in co]
    out["primary_cohort"] = co
    out["control_superni"] = stats(cohort(sn, "yes", "no", None), reps, seed)
    out["secondary_true_false"] = stats(cohort(si, "true", "false", 500), reps, seed)
    return out


def corruption_tests(rep, recomputed, inputs_ok):
    def run(mutated_rep=None, mutated_rec=None):
        return all(c["ok"] for c in validate(mutated_rep or rep, mutated_rec or recomputed, inputs_ok))
    tests = []
    r = copy.deepcopy(rep); r["primary"]["yes_share"] += 0.001
    tests.append({"name": "score change: primary yes share +0.001", "rejected": not run(mutated_rep=r)})
    r = copy.deepcopy(rep); r["primary"]["ci95"] = [r["primary"]["ci95"][0] - 0.01, r["primary"]["ci95"][1]]
    tests.append({"name": "score change: lower interval bound -0.01", "rejected": not run(mutated_rep=r)})
    r = copy.deepcopy(rep); r["primary"]["instances"] += 1
    tests.append({"name": "count change: instances +1", "rejected": not run(mutated_rep=r)})
    r = copy.deepcopy(rep); r["primary_outcome"] = "inconclusive"
    tests.append({"name": "outcome label swapped", "rejected": not run(mutated_rep=r)})
    r = copy.deepcopy(rep); r["mechanism_check"]["passed"] = False
    tests.append({"name": "mechanism flag flipped", "rejected": not run(mutated_rep=r)})

    def with_cohort(co):
        m = dict(recomputed)
        m["primary"] = stats(co, rep["settings"]["reps"], rep["settings"]["seed"])
        m["primary_order"] = [h for h, _ in co]
        return m
    co = recomputed["primary_cohort"]
    swapped = list(co); swapped[0], swapped[1] = swapped[1], swapped[0]
    tests.append({"name": "reorder: first two cohort tasks swapped", "rejected": not run(mutated_rec=with_cohort(swapped))})
    flipped = [(h, list(v)) for h, v in co]
    flipped[0][1][0] = 1 - flipped[0][1][0]
    tests.append({"name": "label flip: one instance in the first task", "rejected": not run(mutated_rec=with_cohort(flipped))})
    member = list(co[:-1]) + [recomputed["primary_next"]]
    tests.append({"name": "membership change: last task replaced by task 501", "rejected": not run(mutated_rec=with_cohort(member))})
    r = copy.deepcopy(rep); r["control_superni"]["concordance"]["observed"] = 0.0
    tests.append({"name": "control concordance zeroed", "rejected": not run(mutated_rep=r)})
    return tests


def main():
    rep = json.load(open(os.path.join(PKG, RESULT)))
    inputs_ok = []
    for rel, want in rep["inputs"].items():
        got = sha256_file(os.path.join(CACHE, rel))
        inputs_ok.append({"name": f"input sha256 {os.path.basename(rel)}", "ok": got == want, "detail": got})
    si, sn = load()
    s = rep["settings"]
    rec = recompute(si, sn, s["reps"], s["seed"])
    rec["primary_next"] = cohort(si, "yes", "no", 501)[-1]
    checks = validate(rep, rec, inputs_ok)
    for name, rows, want_dev, want_eval in (("self_instruct", si, 219, 2008), ("superni", sn, 9, 75)):
        hs = {key_hash(k) for k, o in rows if label(o, "yes", "no") is not None}
        dev = sum(1 for h in hs if is_dev(h))
        checks.append({"name": f"split_counts_match_protocol.{name}", "ok": (dev, len(hs) - dev) == (want_dev, want_eval),
                       "detail": f"development {dev}, evaluation available {len(hs) - dev}; PROTOCOL.md states {want_dev} and {want_eval}"})
    lit = stats(cohort(si, "yes", "no", 500, prefix=None), s["reps"], s["seed"])
    sensitivity = {"rule": "full sha256 digest mod 10", "tasks": lit["tasks"], "instances": lit["instances"], "yes_share": lit["yes_share"],
                   "ci95": lit["ci95"], "outcome": outcome(lit["ci95"], s["margin"], s["precision_floor"])}
    tests = corruption_tests(rep, rec, inputs_ok)
    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in tests)
    record = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {RESULT: sha256_file(os.path.join(PKG, RESULT)), **{os.path.basename(k): v for k, v in rep["inputs"].items()}},
        "passed": passed,
        "tolerances": {"counts": "exact", "shares and concordance": EXACT, "bootstrap bounds": BOOT_TOL},
        "protocol_wording_note": "PROTOCOL.md says sha256 mod 10; its own stated counts fit only the first 8 hex digits mod 10, which the run used",
        "sensitivity_full_digest_rule": sensitivity,
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec["primary"]["yes_share"], "primary_ci95_independent_resampler": rec["primary"]["ci95"],
                       "primary_tasks": rec["primary"]["tasks"], "primary_instances": rec["primary"]["instances"]},
    }
    out = os.path.join(PKG, "results", sys.argv[1] if len(sys.argv) > 1 else "extension-validation.json")
    if os.path.exists(out):
        sys.exit(f"refusing to overwrite {out}")
    with open(out, "w") as f:
        json.dump(record, f, indent=1)
    bad = [c for c in checks if not c["ok"]] + [t for t in tests if not t["rejected"]]
    print("passed" if passed else "FAILED", len(checks), "checks", len(tests), "corruption tests")
    for b in bad:
        print(" ", b)


if __name__ == "__main__":
    main()
