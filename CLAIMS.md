# Claims

Every sentence and number intended for the site or the email, with its evidence label and source. Values match claims.json.

## C1

In the 500 evaluation tasks with at least one yes/no output, 989 instances have a yes or no label, and their yes share is 0.5096, with a 95% task-cluster bootstrap interval of [0.5040, 0.5157].

- Label: actual local execution
- Evidence: results/extension/extension.json#/primary/tasks, results/extension/extension.json#/primary/instances, results/extension/extension.json#/primary/yes_share, results/extension/extension.json#/primary/ci95
- Display values: 500, 989, 0.5096, 95%, 0.5040, 0.5157

## C2

The interval lies inside the sealed margin of 0.45 to 0.55 and its half-width of 0.0058 is under the 0.025 precision floor, so the registered outcome is balanced within margin.

- Label: actual local execution
- Evidence: results/extension/extension.json#/primary_outcome, results/extension/extension.json#/primary/half_width, PROTOCOL.md
- Display values: 0.45, 0.55, 0.0058, 0.025

## C3

Of the 477 cohort tasks with 2 or more yes/no instances, 0 have all-equal labels, against 0.496 expected if labels were independent draws at the pooled rate.

- Label: actual local execution
- Evidence: results/extension/extension.json#/primary/concordance, results/extension/extension.json#/mechanism_check
- Display values: 477, 2, 0, 0.496

## C4

Most tasks hold exactly 2 yes/no instances, one of each, so a pooled share near 0.5 follows almost directly from output-first generation; only 6 tasks have 3 or more yes/no instances.

- Label: actual local execution
- Evidence: results/extension/extension.json#/primary/instances, results/extension/extension.json#/primary/within_task_imbalance/tasks
- Display values: 2, 0.5, 6, 3

## C5

The SuperNI control, descriptive only, has 75 evaluation tasks and 4,456 yes/no instances with a yes share of 0.4989, interval [0.4701, 0.5281].

- Label: actual local execution
- Evidence: results/extension/extension.json#/control_superni
- Display values: 75, 4,456, 0.4989, 0.4701, 0.5281

## C6

True/false outputs in 500 evaluation tasks give 977 instances with a true share of 0.5220, interval [0.5152, 0.5294].

- Label: actual local execution
- Evidence: results/extension/extension.json#/secondary_true_false
- Display values: 500, 977, 0.5220, 0.5152, 0.5294

## C7

Table 1 counts from the released file match exactly: 82,439 instances, 52,445 unique instructions and 35,878 empty inputs.

- Label: released-output replay
- Evidence: results/baseline/baseline.json#/table1, BASELINE_FIDELITY.md
- Display values: 1, 82,439, 52,445, 35,878

## C8

An independent validator passed 42 of 42 checks and rejected 9 of 9 corrupted results, and a clean rerun matched 48 of 48 fields exactly or to 1e-12.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/rerun.json#/matched
- Display values: 42, 9, 48, 1e-12

## C9

The protocol text says sha256 mod 10, but its stated counts fit only the first 8 hex digits mod 10, which the run used; under the full-digest reading the result is 988 instances, yes share 0.5091, interval [0.5030, 0.5156], also balanced within margin.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/protocol_wording_note, results/extension-validation.json#/sensitivity_full_digest_rule
- Display values: 256, 10, 8, 988, 0.5091, 0.5030, 0.5156

## C10

Figure 4 on all 52,445 instructions and a Self-Instruct minus SuperNI difference test are unrun.

- Label: unrun
- Evidence: FINDINGS.md
- Display values: 4, 52,445
