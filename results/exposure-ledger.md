# Exposure ledger

What was looked at before the seal, so the reader can judge how much the design was shaped by the data.

| When | What was read | Slice | Purpose |
|---|---|---|---|
| 2026-12-05, reading stage | Counts and mean lengths over the full released instances file | full file | preflight probe against Table 1 |
| 2026-12-05, this stage | Yes share, true/false share and within-task concordance for Self-Instruct and SuperNI | development slice (task key sha256 mod 10 == 0) | design probe and discriminating-power check (results/dev/power.json) |
| 2026-12-05, this stage | Number of evaluation-cohort tasks with any yes/no output (2,008 Self-Instruct, 75 SuperNI); no label shares | evaluation cohort, counts only | cohort size for the power projection |
| 2026-12-05, this stage | Figure 4 overlap and Table 1 statistics | Figure 4 on the development slice; Table 1 on the full file | baseline replay (results/baseline/) |

Development slice results seen before the seal: Self-Instruct yes share 0.508 (218 yes of 429 instances, 219 tasks), interval 0.501 to 0.517; single-label share 0 of 209 multi-instance tasks against 0.499 expected under independence. SuperNI yes share 0.477 over 449 instances in 9 tasks.
