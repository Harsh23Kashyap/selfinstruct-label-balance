# Protocol: binary label balance in released Self-Instruct data

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal`. The extension has not been run on the evaluation cohort. Only the development slice and the evaluation cohort's task counts were read (results/exposure-ledger.md).

## Question

Self-Instruct (arXiv 2212.10560v2, Section 8) names "difficulty in producing balanced labels" as a limitation but gives no number. In the released data, are binary yes/no labels balanced, and do tasks carry both labels as the output-first generation design (Section 2.3) should make them?

## Hypothesis

Output-first generation has the model write the label set before any input, so binary tasks carry both labels and the pooled yes share stays near 0.5 despite a model prior. Prediction A: the 95% interval of the yes share lies inside 0.45 to 0.55 and the mechanism check passes. Prediction B: the interval lies wholly outside 0.45 to 0.55.

## Data

`all_instances_82K.jsonl` (82,439 instances, 52,445 instructions) and, for the control, `superni_training_set_50k.jsonl` (50,000 instances, 745 task definitions), both from github.com/yizhongw/self-instruct at commit 0b26ccaa, Apache License 2.0; sha256 values in FEASIBILITY.md. An instance is labelled when its output, lowercased and stripped of whitespace, quotes, periods, exclamation marks and the end-of-text marker, is exactly "yes" (1) or "no" (0). A task is one instruction (Self-Instruct) or one task definition, the prompt text before the first "Input:" block (SuperNI).

## Evaluation cohort

Rule fixed now: tasks whose key's sha256 is 0 mod 10 form the development slice, used before the seal. The evaluation cohort is the other tasks with at least one yes/no output, ordered by the sha256 of the key, first 500 for Self-Instruct (of 2,008 available) and all 75 for SuperNI. 500 is the smallest round cohort that clears the precision floor with room: the development slice (219 tasks) gave a half-width of 0.0077, which projects to 0.0051 at 500 tasks against a floor of 0.025, and 500 tasks keep at least 200 multi-instance tasks for the mechanism check if the development ratio (209 of 219) holds.

## Methods

`scripts/run_extension.py` reads the inputs, labels outputs (`src/labels.py`), selects the cohort and computes the pooled yes share, a task-cluster bootstrap interval (10,000 resamples of tasks, seed 20261205, 2.5 and 97.5 percentiles), the concordance statistics and the within-task imbalance. It checks the seal first and refuses to overwrite `results/extension/extension.json`.

Mechanism check: among cohort tasks with 2 or more yes/no instances, the observed share whose labels are all equal, against the share expected if each label were an independent draw at the pooled rate (mean of p^n + (1-p)^n). The mechanism passes when expected minus observed is at least 0.2.

## Control

The same labelling, clustering and bootstrap on human-written SuperNI training data (75 evaluation tasks). It is descriptive only: the development slice projects a half-width of about 0.048 at 75 tasks, too wide to resolve a 0.05 margin, so no Self-Instruct minus SuperNI difference is tested (see Analysis plan, design change).

## Primary endpoint

Pooled yes share among yes/no outputs in the Self-Instruct evaluation cohort, with its 95% task-cluster bootstrap interval. Numerical target for Prediction A: interval inside (0.45, 0.55).

## Analysis plan

- Independent unit: the task; instances are clustered within tasks and resampled as whole tasks.
- Equivalence margin: 0.05 around 0.5. Balanced within margin if the interval lies inside (0.45, 0.55); imbalanced beyond margin if it lies wholly below 0.45 or above 0.55; otherwise inconclusive.
- Precision floor: half-width at most 0.025, else the outcome is "inconclusive (precision floor missed)".
- Minimum detectable effect: at the projected half-width of 0.0051, a yes share of 0.556 or more (or 0.444 or less) would be classed as imbalanced.
- Discordant-pair floor: not applicable (no paired comparison of two methods). The mechanism check requires at least 50 multi-instance tasks; with fewer it is reported as not evaluable.
- Design change before the seal: the first design compared imbalance between Self-Instruct and SuperNI as the primary endpoint. The discriminating-power check on the development slice (results/dev/power.json) showed SuperNI has only 9 development and 75 evaluation tasks with yes/no outputs, giving a projected half-width of 0.048 on its own share, so the difference could not resolve the margin. The primary endpoint became the Self-Instruct share against the fixed margin, and SuperNI became descriptive.
- Paper ordering: the paper reports no label figure, so there is no reported ordering to recover; the design instead must separate Predictions A and B, which the projected half-width (0.0051) does at a 0.05 margin.

## Secondary measures

- The same endpoint for true/false outputs (first 500 evaluation tasks with any true/false output).
- Within-task imbalance for tasks with 3 or more yes/no instances: mean of |2 x yes share - 1|, against its expectation under fair coin labels.
- SuperNI yes share, interval and concordance.

## Costs

CPU only, under a minute, no network, no model, no paid service.

## Rerun tolerance

The computation is deterministic given the seed: a clean rerun must match every count exactly and every share and interval bound to 1e-12.

## Failure handling

A crash or a failed seal check is kept with its log and receipt; a fix goes into AMENDMENT-1.md and a new run directory. Results are never overwritten or tuned. An inconclusive outcome is reported as inconclusive.

## Validation scope

A separate validator will recompute the yes share, counts and concordance from the raw inputs and the cohort rule in this file, without importing `src/labels.py` or the runner. The validation covers only binary yes/no and true/false labels; it says nothing about multi-class tasks, about the correctness of labels, or about the classification split, whose flag file is not released.

## Unrun

- The extension itself (`environment/.venv/bin/python scripts/run_extension.py`, through `prt heavy`).
- The independent validator and the clean rerun.
- Figure 4 on the full 52,445 instructions (about 8 minutes): `environment/.venv/bin/python scripts/baseline.py` modified to drop the slice filter; not planned.
- Novelty search of later work on Self-Instruct label balance (quick depth).
