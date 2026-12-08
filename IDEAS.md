# Ideas

## Candidates

1. Binary label balance. Among released instances whose output is exactly "yes" or "no" after normalization, measure the yes share with a task-clustered bootstrap, and check whether multi-instance tasks carry both labels (the expected effect of output-first generation). CPU, seconds.
2. Threshold boundary of the ROUGE-L filter. The paper says new instructions must score "less than 0.7"; the code drops only scores above 0.7. Count released instructions whose highest seed ROUGE-L is exactly 0.7. Small, but a pool-wide check needs about 1.4 billion pairs, so only the seed comparison fits.
3. Classifier recovery of the missing classification flag. Train a scikit-learn model on the 175 seeds' `is_classification` field and predict the split for the 52,445 instructions, then compare with Table 1's 11,584. The training set is 25 positive tasks, so the estimate would be weak.
4. Seed copy depth. For each seed, count generated instructions within ROUGE-L 0.5 of it, to see whether a few seeds dominate the pool.
5. Output length pile-up. Figure 5 clips at 60 words; measure the share of outputs above 60 words that the clipped bar hides.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Self-Instruct itself (arXiv 2212.10560v2), whose Section 8 names the label balance problem without measuring it; the second closest is Super-NaturalInstructions (arXiv 2204.07705v3), whose training set we use as a human-written control.

## Chosen hypothesis

Candidate 1. Mechanism: output-first generation makes the model write the label set before any input, so each binary task should carry both labels and the pooled yes share should sit near 0.5 even if the model has a prior toward one label.

- Prediction A (mechanism works): the 95% task-clustered interval of the yes share lies inside 0.45 to 0.55, and the share of multi-instance yes/no tasks with a single label is at least 0.2 below what independent labels at the pooled rate would give.
- Prediction B (stated limitation visible): the interval lies wholly outside 0.45 to 0.55.
- Anything else is inconclusive. A and B cannot both hold, so the outcomes can be told apart. The development slice (10% of tasks) already leans toward A; that is recorded in results/exposure-ledger.md.
