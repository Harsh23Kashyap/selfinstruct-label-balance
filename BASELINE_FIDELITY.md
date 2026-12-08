# Baseline fidelity

Written 2026-12-05 before the baseline script ran. The Verdict section is appended after the run.

## Reported

Self-Instruct (arXiv 2212.10560v2), Section 3:

- Table 1 (page 4): 52,445 instructions; 11,584 classification and 40,861 non-classification; 82,439 instances; 35,878 instances with empty input; mean instruction length 15.9 words; mean non-empty input length 12.7 words; mean output length 18.9 words.
- Figure 4 (page 4): histogram of each generated instruction's highest ROUGE-L against the 175 seed instructions. The text gives no mean or median. From the page image: most mass between about 0.1 and 0.7, mode near 0.3, very few instructions above 0.7. The generation filter (Section 2.4, and `bootstrap_instructions.py` at commit 0b26ccaa) drops a new instruction whose ROUGE-L F against any pool instruction, seeds included, exceeds 0.7.

## Ours

- The authors released the generated data, so the baseline is a released-output replay: our pipeline recomputes the Table 1 statistics from `all_instances_82K.jsonl` and the Figure 4 overlap from that file plus `seed_tasks.jsonl`. No generation, no model, no retraining.
- Table 1 counts and lengths use the full released file (seconds of CPU). Lengths are whitespace word counts; the paper does not state its tokenizer.
- Figure 4 is recomputed on the development slice only: instructions whose sha256 key is 0 mod 10 (about 5,245 of 52,445). Scorer: `rouge_score.rouge_scorer.RougeScorer(["rougeL"], use_stemmer=False)`, F-measure, as in the authors' code. rouge-score 0.1.2 (the authors' requirements.txt does not pin a version).
- The classification split (11,584 and 40,861) cannot be checked: the file that holds the classification flag (`is_clf_or_not_davinci_template_1.jsonl`) is read by the authors' scripts but is not in the released repository.
- Note on exposure: the preflight probe of the reading stage already computed the three counts and three mean lengths on the full file; those numbers are not new evidence here, only a scripted repeat.

## Tolerance

Stated before running:

- Instances, unique instructions and empty-input instances: exact match.
- Mean non-empty input length and mean output length: within 0.3 words of 12.7 and 18.9.
- Mean instruction length: within 0.5 words of 15.9 (tokenizer unknown).
- Figure 4, development slice: the modal 0.1-wide bin is [0.2, 0.3) or [0.3, 0.4), and at most 1% of slice instructions have a highest ROUGE-L above 0.7.
- If any item falls outside tolerance, the discrepancy is recorded here and the extension design is reviewed before the seal; the numbers are not tuned to fit.

## Verdict

Within tolerance on every checkable item (released-output replay, `results/baseline/baseline.json`, receipt `results/baseline/receipt.json.gz`, exit 0, 57.0 seconds under `prt heavy`):

- Instances 82,439, unique instructions 52,445, empty inputs 35,878: exact match with Table 1.
- Mean non-empty input 12.69 words (reported 12.7) and mean output 18.96 words (reported 18.9): within 0.3.
- Mean instruction 15.69 whitespace words against 15.9: within 0.5. The 0.21 gap is likely tokenization; the paper does not say.
- Figure 4 on the development slice (5,198 instructions, 909,650 pairs, 55.7 seconds): modal bin [0.2, 0.3) with 2,029 of 5,198; next [0.3, 0.4) with 1,768; 0 of 5,198 above 0.7; median 0.30, mean 0.316. The image places the mode near 0.3, which sits on the edge of these two bins.
- Not checked: the classification split (flag file not released), and Figure 4 on the full set.
