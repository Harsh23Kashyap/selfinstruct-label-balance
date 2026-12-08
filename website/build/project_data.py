"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os
import re
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
sys.path.insert(0, PKG)
from src import labels as L  # noqa: E402

CASE_COUNT_SHORT = 8
SKIP = re.compile(r"(?i)porn|fuck|shit|swear")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<!\d)(?:\+?\d{1,2}[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?!\d)")
# Full names: a capitalised first name from this list followed by a capitalised surname.
FIRST = "John|Jane|Mary|James|Michael|David|Sarah|Robert|William|Emily|Jessica|Daniel|Thomas|Linda|Susan|Karen|Mark|Paul|Peter|Anna|Alice|Bob|Tom|Jack|Emma|Olivia|Chris|Steve|Kevin|Laura|Lisa|Amy|Joe|George|Richard|Joseph|Charles|Elizabeth|Barack|Donald|Bill|Hillary|Leonardo|Richard|Abraham|Franklin|Martin|Taylor|Justin|Kim|Elon|Jeff|Steve"
NAME = re.compile(rf"\b(?:{FIRST})\s+(?:[A-Z]\.\s+)?[A-Z][A-Za-z\'-]+")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def resolve(rel):
    local = os.path.join(PKG, rel)
    if os.path.exists(local):
        return local
    for upstream in (L.SI_FILE, L.SN_FILE):
        if os.path.basename(upstream) == os.path.basename(rel):
            return L.path(upstream)
    raise FileNotFoundError(rel)


def redact(text):
    count = 0
    for pat in (EMAIL, PHONE, NAME):
        text, n = pat.subn("[redacted]", text)
        count += n
    return text, count


def build_cases():
    rows = {}
    for row in L.read_jsonl(L.SI_FILE):
        rows.setdefault(row["instruction"], []).append(row)
    cohort_labels = L.labelled({k: [r["output"] for r in v] for k, v in rows.items()}, L.YES_NO, "eval")
    order = sorted(cohort_labels, key=lambda k: hashlib.sha256(k.encode("utf-8")).hexdigest())[:500]
    longer = [k for k in order if len(cohort_labels[k]) >= 3]
    short = [k for k in order if len(cohort_labels[k]) < 3 and not SKIP.search(" ".join([k] + [r["input"] + r["output"] for r in rows[k]]))][:CASE_COUNT_SHORT]
    cases, redactions = [], 0
    for rank, key in enumerate(order):
        if key not in longer and key not in short:
            continue
        instr, n = redact(key)
        redactions += n
        items = []
        for r in rows[key]:
            lab = L.binary_label(r["output"], L.YES_NO)
            if lab is None:
                continue
            inp, a = redact(r["input"])
            out, b = redact(r["output"])
            redactions += a + b
            items.append({"input": inp, "output": out, "label": "yes" if lab else "no"})
        assert [1 if i["label"] == "yes" else 0 for i in items] == cohort_labels[key]
        cases.append({"case_id": hashlib.sha256(key.encode("utf-8")).hexdigest()[:12], "cohort_rank": rank + 1,
                      "instruction": instr, "instances": items})
    return cases, redactions


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    ext = json.load(open(os.path.join(PKG, "results", "extension", "extension.json")))
    val = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    cases, redactions = build_cases()
    sens = val["sensitivity_full_digest_rule"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "intervals": [
            {"name": "Self-Instruct yes/no, evaluation cohort", "claim": "C1", "share": ext["primary"]["yes_share"], "ci95": ext["primary"]["ci95"], "instances": ext["primary"]["instances"]},
            {"name": "Same cohort, full-digest split reading", "claim": "C9", "share": sens["yes_share"], "ci95": sens["ci95"], "instances": sens["instances"]},
            {"name": "Self-Instruct true/false", "claim": "C6", "share": ext["secondary_true_false"]["yes_share"], "ci95": ext["secondary_true_false"]["ci95"], "instances": ext["secondary_true_false"]["instances"]},
            {"name": "SuperNI yes/no control", "claim": "C5", "share": ext["control_superni"]["yes_share"], "ci95": ext["control_superni"]["ci95"], "instances": ext["control_superni"]["instances"]},
        ],
        "margin": [0.5 - ext["settings"]["margin"], 0.5 + ext["settings"]["margin"]],
        "cases": cases,
        "redactions": redactions,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(cases), "cases", redactions, "redactions")


if __name__ == "__main__":
    main()
