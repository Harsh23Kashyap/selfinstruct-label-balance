# Gap

## Demonstrated

Self-Instruct (arXiv 2212.10560v2) generates 52,445 instructions and 82,439 instances with GPT3 davinci from 175 human-written seed tasks. Section 3 describes the released set: Table 1 counts and mean lengths, a verb and noun breakdown of 26,559 parsed instructions (Figure 3), the highest ROUGE-L of each generated instruction against the seeds (Figure 4), and length histograms (Figure 5). Quality rests on 200 sampled instructions judged by one expert annotator (Table 2: 92% valid tasks, 54% with all fields valid). Classification tasks get their instances output first (labels before inputs) because input-first generation gave inputs biased toward one label (Section 2.3).

## Reproducible here

The Section 3 statistics are properties of the released file, so they can be recomputed on a CPU with no model calls: Table 1 counts and lengths on the full file, Figure 4 on a 10% development slice (about 0.9 million ROUGE-L pairs at a measured 18,900 pairs per second). The classification split (11,584 of 52,445) cannot be recomputed, because the classification flag file is not in the released repository. The finetuning and human evaluation results need the retired GPT3 davinci finetuning API and are not reproduced.

## Weakness

Section 8 says "one observed challenge in this process is the algorithm's difficulty in producing balanced labels, which reflected models' prior biases." The paper gives no number for this, and it does not say whether the output-first design of Section 2.3 removes the problem in the released data. Readers of the released set have no measurement of label balance.

## Prior work

The paper itself reports no label distribution. The repository README warns that 46% of 200 sampled data points may have problems, which concerns correctness, not balance. No search of later work was done (quick depth), so a later paper may already report this; that is an open risk, not a claim of novelty.

## Outcomes

- Useful: a task-clustered estimate of the yes share among binary yes/no outputs, tight enough to decide between "balanced within 0.05 of 0.5" and "imbalanced beyond 0.05", plus a mechanism check that tells whether the balance comes from tasks carrying both labels.
- Tie: the interval sits inside 0.45 to 0.55. This says the stated limitation does not show in binary yes/no labels; it says nothing about multi-class tasks.
- Failure: the interval straddles a margin edge, or the precision floor (half-width 0.025) is missed.
