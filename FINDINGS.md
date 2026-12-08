# Findings: binary label balance in released Self-Instruct data

Paper: Self-Instruct (arXiv 2212.10560v2). Data and code: github.com/yizhongw/self-instruct at commit 0b26ccaa, Apache License 2.0. Section 8 of the paper lists "difficulty in producing balanced labels" as a limitation but gives no number. This study measures it on the released data.

## Primary result

In the 500 evaluation tasks with at least one yes/no output, 989 instances have a yes or no label. Their yes share is 0.5096, with a 95% task-cluster bootstrap interval of [0.5040, 0.5157] (half-width 0.0058; 10,000 resamples). The interval lies inside the sealed margin of 0.45 to 0.55 and the half-width is under the 0.025 precision floor, so the registered outcome is "balanced within margin" (Prediction A). Label: actual local execution.

Mechanism check: of the 477 cohort tasks with 2 or more yes/no instances, 0 have all-equal labels. If each label were an independent draw at the pooled rate, 0.496 of those tasks would be expected to have all-equal labels. The gap of 0.496 clears the sealed threshold of 0.2, so the check passes. In this data, output-first generation put both labels into every multi-instance binary task in the cohort.

One caveat limits this result. The 989 instances over 500 tasks mean most tasks hold exactly 2 yes/no instances, one of each. A pooled share near 0.5 then follows almost directly from the generation design, which makes this a check of the design's effect on the released file rather than evidence about the model's label prior. Within-task imbalance can only be measured on the 6 tasks with 3 or more yes/no instances (mean |2 x yes share - 1| of 0.239 against 0.396 expected under fair coin labels). Six tasks are too few to support a conclusion.

## Control

Human-written SuperNI training data from the same repository, with the same labelling and bootstrap, is descriptive only. Its 75 evaluation tasks hold 4,456 yes/no instances with a yes share of 0.4989, interval [0.4701, 0.5281] (half-width 0.0290, above the 0.025 floor). Before the seal, the development slice showed that 75 tasks could not resolve a 0.05 margin, so no Self-Instruct minus SuperNI difference was tested. 3 of the 72 SuperNI multi-instance tasks (0.042) have all-equal labels, against 0.007 expected by chance.

## Secondary measure

True/false outputs in the first 500 evaluation tasks with any such output: 977 instances, true share 0.5220, interval [0.5152, 0.5294], also inside 0.45 to 0.55.

## Baseline replay

Before the extension, the pipeline replayed Table 1 from the released file (released-output replay). Instances 82,439, unique instructions 52,445 and empty inputs 35,878 match exactly. Mean lengths are 15.69, 12.69 and 18.96 whitespace words against the reported 15.9, 12.7 and 18.9, all within the stated tolerance. Figure 4 was recomputed on a development slice of 5,198 instructions: the modal ROUGE-L bin is [0.2, 0.3) and 0 of 5,198 score above 0.7.

## Validation and rerun

An independent validator that does not import the runner's code passed 42 of 42 checks and rejected 9 of 9 corrupted copies of the result (separately implemented local validation). A clean rerun in the locked environment matched 48 of 48 fields exactly or to 1e-12 (clean rerun).

## What failed or needed correction

The protocol text says the development split uses "sha256 is 0 mod 10". Its own stated task counts (219 development and 2,008 available Self-Instruct tasks; 9 and 75 SuperNI tasks) fit only the first 8 hex digits mod 10, and that is the rule the run used. The full-digest reading gives 224, 2,003, 5 and 79. Under the full-digest reading the primary result is 500 tasks, 988 instances, yes share 0.5091, interval [0.5030, 0.5156], also "balanced within margin". The first validator run used the full-digest reading and failed; both runs are kept in results/dev/.

## Limits

- The labelling is exact-match on "yes" or "no" after light normalization, so binary tasks with other label words (for example "positive" or "negative") are not counted.
- The released file has no classification flag (the flag file read by the authors' scripts is not in the repository), so the study cannot restrict to the paper's classification tasks or check the 11,584 and 40,861 split.
- Figure 4 was checked on a development slice only, not on all 52,445 instructions.
- The study reads released outputs; no model was run, so it says nothing about other models or prompts.

## Unrun

- Figure 4 on the full set of 52,445 instructions against the 175 seeds.
- A Self-Instruct minus SuperNI difference test, which would need more SuperNI binary tasks than the 75 available.
- Any label balance measure for label words beyond yes/no and true/false.
