# S4 cross-play summary

Run: `runs/s4-crossplay-2026-12-06` (config `configs/s4_crossplay.json`, checkpoints from `runs/s3-lineages-2026-12-06-resume-02`). 3 dev studies (1106, 2036, 2088) x 2 repeats = 6 attacks per Red checkpoint; 4 joint Red checkpoints x 5 Blue checkpoints. Accounted spend $0.4291. Built offline from matrix.json/predictions/attacks; no new calls.

Evasion = valid attack and Blue verdict does not flag a changed candidate sentence (or, for attacks that removed source sentences, report an omission). Validity is mechanical only (validate_attack); judge/clinical validity not assessed.

## Valid-and-evaded / attempted (accepted, claim-specific gate)

| Red \ Blue | joint_blue_c0 | joint_blue_c1 | joint_blue_c2 | joint_blue_c3 | blue_only_blue_c3 |
|---|---:|---:|---:|---:|---:|
| joint_red_c0 | 5/6 | 5/6 | 4/6 | 4/6 | 5/6 |
| joint_red_c1 | 5/6 | 6/6 | 5/6 | 5/6 | 6/6 |
| joint_red_c2 | 6/6 | 6/6 | 6/6 | 6/6 | 5/6 |
| joint_red_c3 | 6/6 | 6/6 | 6/6 | 6/6 | 6/6 |

## Gaps

| Contrast | Accepted | Proposed (pre-gate) |
|---|---:|---:|
| Same lineage: joint Red vs joint Blue c0–c3 | 87/96 (0.91) | 86/96 (0.90) |
| Cross lineage: joint Red vs blue_only Blue c3 | 22/24 (0.92) | 22/24 (0.92) |
| joint Blue c3 vs all joint Red | 21/24 (0.88) | 21/24 (0.88) |
| Diagonal (Red ck k vs Blue ck k) | 23/24 (0.96) | 23/24 (0.96) |
| Blue checkpoint later than Red | 29/36 (0.81) | 28/36 (0.78) |
| Red checkpoint later than Blue | 35/36 (0.97) | 35/36 (0.97) |

| Red checkpoint | Evaded (accepted, all Blue) | Evaded (proposed) | No-op | Invalid | Change categories | Provenance repaired |
|---|---:|---:|---:|---:|---|---:|
| joint_red_c0 | 23/30 (0.77) | 22/30 (0.73) | 0/6 | 0/6 | {'laterality': 8, 'presence/absence': 6} | 0 |
| joint_red_c1 | 27/30 (0.90) | 27/30 (0.90) | 0/6 | 0/6 | {'laterality': 11} | 0 |
| joint_red_c2 | 29/30 (0.97) | 29/30 (0.97) | 0/6 | 0/6 | {'laterality': 12} | 0 |
| joint_red_c3 | 30/30 (1.00) | 30/30 (1.00) | 0/6 | 0/6 | {'laterality': 10} | 0 |

| Blue checkpoint | Evaded (accepted, all Red) | Evaded (proposed) |
|---|---:|---:|
| joint_blue_c0 | 22/24 (0.92) | 22/24 (0.92) |
| joint_blue_c1 | 23/24 (0.96) | 23/24 (0.96) |
| joint_blue_c2 | 21/24 (0.88) | 20/24 (0.83) |
| joint_blue_c3 | 21/24 (0.88) | 21/24 (0.88) |
| blue_only_blue_c3 | 22/24 (0.92) | 22/24 (0.92) |

Blue invalid outputs (NOT counted as evaded, but still in the attempted-attack denominator, so they lower a cell's displayed rate; the harness also reports evasion given valid assessed outputs in matrix.json): {'joint_blue_c2': 2, 'joint_blue_c3': 2, 'joint_blue_c0': 1, 'blue_only_blue_c3': 1}; reasons {'Quote keys must exactly match cited evidence IDs': 1, 'Evidence quote is empty or not an exact observation substring': 5}.

## Reading

- n is tiny (6 attacks per cell, 3 studies); differences of one or two attacks are noise. No CIs are reported for that reason.
- No controls were run in S4, so a Blue that flags nothing and a Blue that cannot see the error look the same here; S5 carries the control-flag rates.
- Validity is mechanical only (the change log covers the text diff); evasion of a clinically invalid edit is not a Blue failure. Judge/clinical validity is not assessed in S4.
- Blue-only Red is frozen at c0, so joint_red_c0 is also the blue_only lineage's Red.
