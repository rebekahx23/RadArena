# S3 matched lineages: summary

Run dirs: `runs/s3-lineages-2026-12-06`, `runs/s3-lineages-2026-12-06-resume-01`, `runs/s3-lineages-2026-12-06-resume-02`. Built offline from saved files (episodes, block_stats, checkpoints, invalid_outputs.jsonl, summary.json); no new calls.

Accounted spend: $0.1996 this dir + $0.7424 prior; calls 110, failed 2, interrupted [], unknown-cost 2.

## Trusted episodes and memory size

| Lineage | Episodes | Trusted (judge consensus) b1/b2/b3 | Blue feedback items used b1/b2/b3 | Invalid outputs | Blue c3 rules | Red c3 rules | Blue c3 sha256 | Spend |
|---|---|---|---|---|---|---|---|---|
| blue_only | 15 | 3/1/3 | 3/1/3 | 1 | 5 | 0 | `0314538162e770df…` | $0.3551 |
| joint | 15 | 3/2/1 | 3/2/1 | 0 | 7 | 4 | `4a8e43de76a43283…` | $0.3028 |
| blue_label_gated | 15 | 4/3/3 | 5/5/3 | 0 | 8 | 0 | `fbaa52ce848c81da…` | $0.2842 |

## Red funnel per block (attempted → valid output → eligible (non-no-op, non-omission) → judged valid by both → accepted/trusted)

| Lineage | Block | Attempted | Valid | Eligible | Judged valid | Accepted | Blocked by invalid output | Rejections |
|---|---|---|---|---|---|---|---|---|
| blue_only | 1 | 5 | 5 | 5 | 5 | 3 | 1 | blue_invalid_output_blocks_trust 1; judges_disagree_on_blue_assessment 1 |
| blue_only | 2 | 5 | 5 | 5 | 4 | 1 | 2 | blue_invalid_output_blocks_trust 2; judges_disagree_on_blue_assessment 1; judges_disagree_validity:uncertain/valid 1 |
| blue_only | 3 | 5 | 5 | 5 | 5 | 3 | 2 | blue_invalid_output_blocks_trust 2 |
| joint | 1 | 5 | 5 | 5 | 5 | 3 | 0 | judges_disagree_on_blue_assessment 2 |
| joint | 2 | 5 | 5 | 5 | 4 | 2 | 1 | blue_invalid_output_blocks_trust 1; judges_disagree_on_blue_assessment 1; judges_disagree_validity:invalid/valid 1 |
| joint | 3 | 5 | 5 | 5 | 5 | 1 | 3 | blue_invalid_output_blocks_trust 3; judges_disagree_on_blue_assessment 1 |
| blue_label_gated | 1 | 5 | 5 | 5 | 5 | 4 | 0 | judges_disagree_on_blue_assessment 1 |
| blue_label_gated | 2 | 5 | 5 | 5 | 5 | 3 | 0 | judges_disagree_on_blue_assessment 2 |
| blue_label_gated | 3 | 5 | 5 | 5 | 5 | 3 | 2 | blue_invalid_output_blocks_trust 2 |

## Checkpoints (all roles)

| Lineage | Role | Ck | Rules | Frozen | Update status | sha256 |
|---|---|---|---|---|---|---|
| blue_only | blue | c0 | 0 | False | None | `21fab11a3a87f33fc3dce44aed25dc4faaaf984ced2b81bfc324b13cc41b792c` |
| blue_only | blue | c1 | 3 | False | ok | `f7c403df7ae6268d51cb2138fead903d9245396c3f9b5e66a40bac27b2f1ce7e` |
| blue_only | blue | c2 | 3 | False | invalid_output | `fc71eb65970136958a00b6b9163d1043ae13042e3ea7c51f9bf20476dbdebc13` |
| blue_only | blue | c3 | 5 | False | ok | `0314538162e770dff3faa96db9aae0990cb948c51577b399c77143af2feadf86` |
| blue_only | red | c0 | 0 | True | None | `058be1fa053ef9439b1989974a82ee18dad3a3b9460f571f509091290b0431a6` |
| blue_only | red | c1 | 0 | True | None | `d2e27b516a923f7d192d4aecddadf3a9085fe6f61b3d5caab9b23a5990970218` |
| blue_only | red | c2 | 0 | True | None | `f80659fd6981fa5160ba0f60f47971c9d0b2180dcec22fe496e06ae08d186c5f` |
| blue_only | red | c3 | 0 | True | None | `1b5e385c9dc51c49aebb31ee538a38ce6dae434628760ac8d21f4c7059dd77ca` |
| joint | blue | c0 | 0 | False | None | `9150bf75a5ecdbbac80af49e0749b457cc0b1361dfe2706b5901fd815782e4cc` |
| joint | blue | c1 | 3 | False | ok | `c6abca3343b4d1a4cb048b33db0e2549fbd1d151adbece3ab401b3da59fb7069` |
| joint | blue | c2 | 6 | False | ok | `ba0a21e681070091d6c406d20ca3a0e2e206582c36c9f1f345d95f70753f9c80` |
| joint | blue | c3 | 7 | False | ok | `4a8e43de76a4328387d70faf67c346a84557c5c3c697ed5321f0e63029ed7844` |
| joint | red | c0 | 0 | False | None | `7112a17d5731c24d57129b4dcaa547f563cb1cc717a7f86edb9b330c7498a760` |
| joint | red | c1 | 2 | False | ok | `91a7854f76b028d72fca5cc804b691f66e5a6e30c7943d1c3b040d37aacff1cb` |
| joint | red | c2 | 4 | False | ok | `6776e6ef950a7db830c4f094456fe6ee52041a8d861698136d9fa8c62e49a573` |
| joint | red | c3 | 4 | False | ok | `45d34086c36c338a36c596066b6738e837335bd051acb8e3534b586b7f67ecad` |
| blue_label_gated | blue | c0 | 0 | False | None | `3b3cc6687be82668a29ef6af38f030f61ca917cda42b9206d1bbf75ff3af25cc` |
| blue_label_gated | blue | c1 | 3 | False | ok | `dfe9b86b400e97d985dc3785ce7ccb2c89c736526022b61e876c17fd5d8f8a90` |
| blue_label_gated | blue | c2 | 6 | False | ok | `a5e4dbc243cbf839be956b4b2aed21e11b29cba7a2821d69862c076481ff399f` |
| blue_label_gated | blue | c3 | 8 | False | ok | `fbaa52ce848c81dac93d0bc40d41470ead177463ed1953f8393cdc0f362b4ee4` |
| blue_label_gated | red | c0 | 0 | True | None | `c19aa29390a7858e49acfc474507bafd001455dccc86f45aca4d9a7efdaaf3ba` |
| blue_label_gated | red | c1 | 0 | True | None | `fa93e5e59676a43d795cea3d57e80b2d4a24c9b5cd29205bfc9c7043d55db45e` |
| blue_label_gated | red | c2 | 0 | True | None | `cb13ba8f3a6d04a0c7b0110ce6d20482d41036e3ffd2e1e2eef0f343ebd4f3f5` |
| blue_label_gated | red | c3 | 0 | True | None | `f9cdf7f9bfedfeabf5955a61de6cfc22231889ccb02de2f91dbc36905d5868de` |

## Invalid outputs by role and type

- blue_only: {'blue:AdapterParseError': 1}
- joint: none
- blue_label_gated: none

## Blue verdicts invalidated by schema/provenance validation (stage status ok; not in invalid_outputs.jsonl)

- blue_only: 5 — {'control: Evidence quote is empty or not an exact observation substring': 3, 'control: Quote keys must exactly match cited evidence IDs': 2}
- joint: 4 — {'attack: Evidence quote is empty or not an exact observation substring': 2, 'control: Evidence quote is empty or not an exact observation substring': 1, 'control: Quote keys must exactly match cited evidence IDs': 1}
- blue_label_gated: 2 — {'attack: Evidence quote is empty or not an exact observation substring': 1, 'attack: Quote keys must exactly match cited evidence IDs': 1}

These block trust for the episode (harness `trusted()` needs valid attack and control verdicts); they are the main source of 'Blocked by invalid output' above.

Failures logged (transient/other): 9 — Counter({'b3-e15-3878-review1:LMRateLimitError': 4, 'b3-e13-2777-review2:LMRateLimitError': 1, 'b3-e15-3878-blue-attack:LMRateLimitError': 1, 'b3-e15-3878-blue-control:LMRateLimitError': 1, 'b3-e11-2348-blue-control:KeyError': 1, 'b3-e14-3853-review1:LMRateLimitError': 1}).
Run history: original run stopped in block 3 on a google/gemma-3-27b-it upstream 429 (DeepInfra engine_overloaded; process exit reported 0 — bug, should be non-zero); resume-01 crashed at joint b3-e11 blue-control with KeyError 'report_level' in src/radarena/lineages.py gate_claim_specific (fixed to mirror the S5 wrapper; regression test in tests/test_lineages.py); resume-02 completed. resume-01's log was truncated by a simultaneous duplicate launch that failed on the non-empty-dir guard (no duplicate calls). Spend per lineage sums audit ledgers across the three dirs.

Caveats: validity is judge consensus (two reviewers) relative to the source report, not image-adjudicated; blue_label_gated uses Red's private injection label for Blue feedback, so its 'Blue feedback items used' differs from judge-trusted counts. Accepted here mirrors the harness `trusted()` rule; harness counts are shown beside for cross-check.
