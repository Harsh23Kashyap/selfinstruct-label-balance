# Substance

## What an expert learns

In the released Self-Instruct data, output-first generation gives binary yes/no tasks both labels (0 of 477 multi-instance tasks have all-equal labels), and the pooled yes share is 0.5096 [0.5040, 0.5157] over 989 instances in 500 tasks.

## Strongest objection

Most cohort tasks hold exactly 2 yes/no instances, one of each, so a share near 0.5 is close to guaranteed by the generation design and says little about the model's label prior; within-task imbalance rests on only 6 tasks with 3 or more instances, and the exact-match labelling misses binary tasks that use other label words.

## Auditor verdict

Accept. All 10 claims in claims.json trace to the result files they cite, and the values match those files at the stated rounding. The finding is narrow and the objection above is stated beside it on the site, in FINDINGS.md and in the email draft, so the package does not overstate it. The independent validator (42 of 42 checks, 9 of 9 corruptions rejected) and the clean rerun (48 of 48 fields) back the numbers. Thin points that remain: the endpoint is close to fixed by the generation design, and Figure 4 on all 52,445 instructions is unrun.
