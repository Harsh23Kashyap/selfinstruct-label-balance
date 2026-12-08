"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    ext = json.load(open(os.path.join(PKG, "results", "extension", "extension.json")))
    val = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    src = {"C1": ext["primary"], "C9": val["sensitivity_full_digest_rule"], "C6": ext["secondary_true_false"], "C5": ext["control_superni"]}
    for iv in data["intervals"]:
        s = src[iv["claim"]]
        if iv["share"] != s["yes_share"] or iv["ci95"] != s["ci95"] or iv["instances"] != s["instances"]:
            problems.append(f"interval {iv['name']} differs from results")
    if data["margin"] != [0.5 - ext["settings"]["margin"], 0.5 + ext["settings"]["margin"]]:
        problems.append("margin differs from results")
    sys.path.insert(0, os.path.dirname(__file__))
    from project_data import build_cases
    cases, redactions = build_cases()
    if cases != data["cases"] or redactions != data["redactions"]:
        problems.append("cases differ from a fresh projection of the released file")
    for c in data["cases"]:
        for i in c["instances"]:
            for field in ("input", "output"):
                if "@" in i[field]:
                    problems.append(f"case {c['case_id']}: unredacted email")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
