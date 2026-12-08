# Paper selection

Quick depth (speed first, 1 Dec): two candidates shortlisted, the first that passed the feasibility gate was taken. No paper was named or offered by the professor.

## Candidate 1: Self-Instruct: Aligning Language Models with Self-Generated Instructions

- Venue and year: ACL 2023 (the arXiv source bundle uses acl2023.sty); arXiv 2212.10560v2, 2023-05-25.
- Authors: Yizhong Wang, Yeganeh Kordi, Swaroop Mishra, Alisa Liu, Noah A. Smith, Daniel Khashabi, Hannaneh Hajishirzi. Khashabi is 6th of 7, affiliation "Johns Hopkins University" in the arXiv source author block (verified in main.tex of the arXiv source bundle).
- Open access: https://arxiv.org/abs/2212.10560
- Code: https://github.com/yizhongw/self-instruct at commit 0b26ccaa415992100fa32df62d41b994cf928e23, LICENSE file read: Apache License 2.0.
- Data: the 52,445 generated instructions and 82,439 instances (`data/gpt3_generations/batch_221203/all_instances_82K.jsonl`) and the 175 seed tasks (`data/seed_tasks.jsonl`) ship in the same repository under its Apache 2.0 LICENSE. No separate data license file. The data was generated with the OpenAI GPT3 davinci model; the README warns that 46% of 200 sampled data points may have problems.
- Feasibility gate:
  - Authorship: pass (co-author with JHU affiliation).
  - Access: pass (arXiv PDF and LaTeX source).
  - Artifact: pass (released data and the ROUGE-L filter code, `self_instruct/bootstrap_instructions.py`, which uses the pip package `rouge-score`).
  - Data: pass (public, in the repository, 22 MB file, no account).
  - Compute fit: pass for the data-analysis result (Section 3: Table 1 statistics, Figure 4 ROUGE-L overlap with the 175 seeds, Figure 5 lengths). This needs no LLM generation and no API. Estimate: 52,445 x 175 = 9,177,875 ROUGE-L pairs; at a conservative 20,000 pairs per second on one core this is about 8 minutes, so under 15 minutes per run; a stratified subsample is the fallback if the measured rate is lower. The rate is an estimate, not measured. The headline result (finetuning GPT3 davinci through the OpenAI API, then SuperNI and human evaluation) does not fit and is not reproduced.
  - Scale: the overlap distribution and length statistics are properties of the released data, so the full set is used and the effect is unchanged.
  - Preflight probe (actual local execution, plain Python counts, 2026-12-05): 82,439 instances, 52,445 unique instructions and 35,878 empty inputs match Table 1 exactly; mean non-empty input length 12.69 words and mean output length 18.96 words against the reported 12.7 and 18.9; mean instruction length 15.69 whitespace words against the reported 15.9 (tokenization not stated in the paper).
- Substance scores:
  - Scientific value 22/30: the released set seeded a line of synthetic instruction data; the Section 3 diversity claims rest on one ROUGE-L histogram and one expert annotator for 200 items.
  - Centrality 20/25: instruction datasets and their artifacts are central to Khashabi's listed work.
  - Headroom 15/20: the paper states label imbalance as a limitation ("difficulty in producing balanced labels") but does not measure it; a scikit-learn input-only or label-prior baseline on the classification instances can test it on CPU.
  - Scale invariance 14/15: full released data, no subsampling needed for the core analysis.
  - Application and fit 8/10: CPU-only, pip-only, public data.
  - Total 79/100.

## Candidate 2: Super-NaturalInstructions: Generalization via Declarative Instructions on 1600+ NLP Tasks

- Venue and year: arXiv 2204.07705v3, 2022 (venue not checked at quick depth).
- Authors: 40 authors led by Yizhong Wang; Daniel Khashabi is the last of 40 (verified from the arXiv API author list).
- Code and data: https://github.com/allenai/natural-instructions, LICENSE file read: Apache License 2.0.
- Feasibility gate: not evaluated further. Candidate 1 passed first, and the headline result here (training Tk-Instruct T5 models up to 11B parameters) would not fit a CPU in 15 minutes.
- Substance scores: not scored, because the first passing candidate was taken.

## Chosen paper

Chosen paper: Self-Instruct (arXiv 2212.10560v2). It passed every gate item on the first look, the released data already matches Table 1 on three of three count statistics, and the reproduced result (Section 3, Table 1 and Figures 4 and 5) runs on CPU with the pip package `rouge-score` and no model calls.
