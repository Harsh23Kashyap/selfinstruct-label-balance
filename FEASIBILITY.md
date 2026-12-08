# Feasibility

Checked 2026-12-05 on an Apple silicon laptop, 14 cores, macOS.

## Tools

- uv 0.11.31 (Homebrew). Python 3.12.13 (uv managed, pinned by `requires-python`).
- Direct pins in `environment/pyproject.toml`: rouge-score 0.1.2, numpy 2.2.6, pytest 8.3.5. Full resolution in `environment/uv.lock` (17 packages, sha256 cd73e513831e8816cf6c0ca0c555449ba85b6d65a57291ccc7eba45f529cbd8f).
- Install commands actually used: `cd environment && uv lock && uv sync` with `UV_CACHE_DIR` set to the shared cache.

## Inputs

All from github.com/yizhongw/self-instruct at commit 0b26ccaa415992100fa32df62d41b994cf928e23 (Apache License 2.0), cloned into the shared cache (`cache/repos/self-instruct-0b26cca`):

| File | sha256 |
|---|---|
| data/gpt3_generations/batch_221203/all_instances_82K.jsonl | d9223a1ce9efb36566100a03d569252becab4592e79c12f07d7e1627d174d75a |
| data/seed_tasks.jsonl | 7779004fa198fdf27cf70a159363879d8a26c53329e11b436af17b3941875f48 |
| data/finetuning/superni_50k/superni_training_set_50k.jsonl | 0dd003afdf038029d7befe17e6f19155b17db4c02bde058788738412d01de0d2 |

## Preflight

- ROUGE-L speed (actual local execution): 18,929 pairs per second on one core for a pair of short instructions. Figure 4 on the 10% development slice is about 0.9 million pairs, under 2 minutes. The full 9,177,875 pairs would take about 8 minutes and is not needed for the extension.
- Tests: `environment/.venv/bin/python -m pytest -q tests` gave 8 passed.
- Missing input: `is_clf_or_not_davinci_template_1.jsonl` (the classification flag) is read by the authors' scripts but is not released, so the extension works from output text, not from the flag.
- SuperNI control size: 745 task definitions in the 50k training file; only 9 of 71 development tasks and 75 evaluation tasks have yes/no outputs, so the control is descriptive (see PROTOCOL.md).
