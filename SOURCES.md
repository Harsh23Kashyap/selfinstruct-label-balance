# Sources

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Self-Instruct paper (PDF) | https://arxiv.org/abs/2212.10560v2 | arXiv v2, PDF sha256 1f14747af9bb8faee2221965449d7685174da18f3421efd4f38ef9bc57d6944e | arXiv distribution license | Reading the method, Section 3 data analysis, limitations; page images of Table 1, Table 2, Figures 3 to 5 |
| Self-Instruct LaTeX source | https://arxiv.org/e-print/2212.10560 | bundle sha256 c03a5b929e2f36e52ffd5492394b0cef4e43a27a0a3622591e10ce9a3857f42c | arXiv distribution license | Author block with affiliations, section text, Table 1 source |
| Self-Instruct code and data | https://github.com/yizhongw/self-instruct | commit 0b26ccaa415992100fa32df62d41b994cf928e23 | Apache License 2.0 (LICENSE file read) | ROUGE-L filter code path; released data |
| Released instances | same repository, `data/gpt3_generations/batch_221203/all_instances_82K.jsonl` | sha256 d9223a1ce9efb36566100a03d569252becab4592e79c12f07d7e1627d174d75a | Apache License 2.0 (repository LICENSE) | Count probe against Table 1 |
| Seed tasks | same repository, `data/seed_tasks.jsonl` | sha256 7779004fa198fdf27cf70a159363879d8a26c53329e11b436af17b3941875f48 | Apache License 2.0 (repository LICENSE) | Reference set for the ROUGE-L overlap analysis |
| arXiv API record for 2212.10560 | https://export.arxiv.org/api/query?id_list=2212.10560 | fetched 2026-12-05 | metadata | Title, version date, abstract |
| Super-NaturalInstructions record | https://export.arxiv.org/api/query?id_list=2204.07705 | arXiv v3, fetched 2026-12-05 | metadata | Second candidate authorship check |
| Super-NaturalInstructions repository LICENSE | https://raw.githubusercontent.com/allenai/natural-instructions/master/LICENSE | master, fetched 2026-12-05 | Apache License 2.0 | Second candidate license check |
| Daniel Khashabi homepage | https://danielkhashabi.com/ | fetched 2026-12-05 | page | Title and affiliation |
| JHU Computer Science faculty page | https://www.cs.jhu.edu/faculty/daniel-khashabi/ | fetched 2026-12-05 | page | Title and department |

The repository clone and the arXiv downloads are kept in the shared cache, outside this package.
