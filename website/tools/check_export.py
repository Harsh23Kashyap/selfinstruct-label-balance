"""Check an exported label comparison against the published data.json. Exit 1 on any mismatch."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        p = os.path.join(HERE, rel)
        if os.path.exists(p):
            return json.load(open(p))
    raise SystemExit("data.json not found")


def main(path):
    exp = json.load(open(path))
    data = load_data()
    problems = []
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the published data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    ids = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= ids:
        problems.append("claim_ids missing or unknown")
    cases = {c["case_id"]: c for c in data["cases"]}
    for slot in ("task_a", "task_b"):
        t = exp.get(slot) or {}
        c = cases.get(t.get("case_id"))
        if c is None:
            problems.append(f"{slot}: unknown case_id")
            continue
        labels = [i["label"] for i in c["instances"]]
        if t.get("labels") != labels or t.get("cohort_rank") != c["cohort_rank"]:
            problems.append(f"{slot}: labels or rank differ from data")
        if t.get("yes") != labels.count("yes") or t.get("instances") != len(labels):
            problems.append(f"{slot}: counts differ from labels")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main(sys.argv[1])
