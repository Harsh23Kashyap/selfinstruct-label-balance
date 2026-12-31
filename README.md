# Binary label balance in the released Self-Instruct data

[Open the interactive study](https://harsh23kashyap.github.io/selfinstruct-label-balance/)

This project replays statistics from the Self-Instruct paper (arXiv 2212.10560v2) on its released data and measures one limitation the paper names without a number: whether generated yes/no tasks have balanced labels.

## Question

In the released Self-Instruct generations, is the pooled share of "yes" among yes/no outputs inside 0.45 to 0.55?

## Finding

In 500 evaluation tasks, 989 yes/no instances have a yes share of 0.5096, with a 95% task-cluster bootstrap interval of [0.5040, 0.5157]. The interval sits inside the sealed margin, so the registered outcome is "balanced within margin". The control, human-written SuperNI training data from the same repository, gives 0.4989 over 4,456 instances in 75 tasks, interval [0.4701, 0.5281], reported as descriptive only.

Main limit: most tasks hold exactly 2 yes/no instances, one of each, so a share near 0.5 follows almost directly from output-first generation. Within-task imbalance rests on only 6 tasks with 3 or more instances. Details are in FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced (released-output replay): Table 1 counts 82,439 instances, 52,445 unique instructions and 35,878 empty inputs, all exact; mean lengths within tolerance; Figure 4 on a development slice of 5,198 instructions.
- Extended and measured (actual local execution): yes/no label balance, a mechanism check on all-equal labels within tasks, a true/false secondary measure and the SuperNI control.
- Application: a static website with the result, an interval chart, and a case viewer of 14 real tasks with compare and JSON export.

## Install and run

Data: clone github.com/yizhongw/self-instruct at commit 0b26ccaa415992100fa32df62d41b994cf928e23 to `../../cache/repos/self-instruct-0b26cca`, or set `SELFINSTRUCT_REPO` (see environment/README.md).

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python scripts/baseline.py
environment/.venv/bin/python scripts/run_extension.py
environment/.venv/bin/python validate/validate_extension.py my-validation.json
```

The runner and baseline refuse to overwrite existing outputs; run them in a fresh copy. The validator writes `results/<name>`.

Website:

```
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels

released-output replay (Table 1, Figure 4 slice), actual local execution (extension run), locally frozen (protocol and code sealed in results/freeze.json), separately implemented local validation (42 of 42 checks, 9 of 9 corruptions rejected), clean rerun (48 of 48 fields matched), locally QA checked (website), awaiting deployment (hosting).

## Limits

- Exact-match labelling on "yes" or "no" misses binary tasks with other label words.
- The released file has no classification flag, so the study cannot restrict to the paper's classification tasks.
- Figure 4 was checked on a development slice only.
- No model was run; the result covers the released file only.
- The protocol wording on the split rule says "sha256 is 0 mod 10", but the run used the first 8 hex digits; the full-digest reading gives the same outcome (FINDINGS.md).

## Licenses and credits

Our code is MIT (LICENSE). Self-Instruct data and code are Apache License 2.0 by their authors. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

This project was prepared with AI assistance, and every number comes from a local run recorded in results/. It is not affiliated with or endorsed by the Self-Instruct authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
