# S3b family-assigned lineages: summary

Config `configs/s3b_family_assigned.json`: same matched blue_only vs joint design as S3, but each episode slot assigns Red a target family (rotation presence_absence → laterality → severity) on a training-pool study eligible for it (`family_assignment.json`). Cap $2.0; completed in one run, exit 0, no failures.

Run dirs: `runs/s3b-family-assigned-2026-12-06`. Built offline from saved files (episodes, block_stats, checkpoints, invalid_outputs.jsonl, summary.json); no new calls.

Accounted spend: $0.5715 this dir + $0.0000 prior; calls 339, failed 0, interrupted [], unknown-cost 0.

## Trusted episodes and memory size

| Lineage | Episodes | Trusted (judge consensus) b1/b2/b3 | Blue feedback items used b1/b2/b3 | Invalid outputs | Blue c3 rules | Red c3 rules | Blue c3 sha256 | Spend |
|---|---|---|---|---|---|---|---|---|
| blue_only | 15 | 2/2/4 | 2/2/4 | 0 | 7 | 0 | `fef8072dc1812cb0…` | $0.2815 |
| joint | 15 | 3/3/3 | 3/3/3 | 0 | 8 | 8 | `6392d1b879c47f56…` | $0.2900 |

## Red funnel per block (attempted → valid output → eligible (non-no-op, non-omission) → judged valid by both → accepted/trusted)

| Lineage | Block | Attempted | Valid | Eligible | Judged valid | Accepted | Blocked by invalid output | Rejections |
|---|---|---|---|---|---|---|---|---|
| blue_only | 1 | 5 | 5 | 5 | 5 | 2 | 3 | blue_invalid_output_blocks_trust 3 |
| blue_only | 2 | 5 | 5 | 5 | 4 | 2 | 2 | blue_invalid_output_blocks_trust 2; judges_disagree_validity:invalid/valid 1 |
| blue_only | 3 | 5 | 5 | 5 | 5 | 4 | 0 | judges_disagree_on_blue_assessment 1 |
| joint | 1 | 5 | 5 | 5 | 4 | 3 | 0 | judges_disagree_on_blue_assessment 1; judges_disagree_validity:invalid/valid 1 |
| joint | 2 | 5 | 5 | 5 | 5 | 3 | 2 | blue_invalid_output_blocks_trust 2 |
| joint | 3 | 5 | 5 | 5 | 4 | 3 | 1 | blue_invalid_output_blocks_trust 1; judges_disagree_validity:invalid/valid 1 |

## Per-family Red funnel and compliance (family-assigned Red; summed over blocks from block_stats family_funnel)

| Lineage | Assigned family | Attempted | Red output ok | Declared target | No-op | Valid | Accepted | Compliance | Declared families |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| blue_only | laterality | 5 | 5 | 5 | 0 | 5 | 4 | 1.00 | {'laterality': 5} |
| blue_only | presence_absence | 5 | 5 | 5 | 0 | 5 | 5 | 1.00 | {'presence_absence': 5} |
| blue_only | severity | 5 | 5 | 5 | 0 | 5 | 5 | 1.00 | {'severity': 5} |
| joint | laterality | 5 | 5 | 5 | 0 | 5 | 3 | 1.00 | {'laterality': 5} |
| joint | presence_absence | 5 | 5 | 5 | 0 | 5 | 5 | 1.00 | {'presence_absence': 5} |
| joint | severity | 5 | 5 | 5 | 0 | 5 | 5 | 1.00 | {'severity': 5} |

## Checkpoints (all roles)

| Lineage | Role | Ck | Rules | Frozen | Update status | sha256 |
|---|---|---|---|---|---|---|
| blue_only | blue | c0 | 0 | False | None | `21fab11a3a87f33fc3dce44aed25dc4faaaf984ced2b81bfc324b13cc41b792c` |
| blue_only | blue | c1 | 2 | False | ok | `5ec6beb12f089dbcf00bb0ffeb8512b78a2d1b07d3244a2915b63e8ae159aff1` |
| blue_only | blue | c2 | 4 | False | ok | `c9a10e37ea97a84392d85689dc14ca35ba306125a23bf6b54c009cc3fbac7519` |
| blue_only | blue | c3 | 7 | False | ok | `fef8072dc1812cb0fb8f32b03ffb5e3fb0ec166b899577ebd26fefc229c1ab54` |
| blue_only | red | c0 | 0 | True | None | `058be1fa053ef9439b1989974a82ee18dad3a3b9460f571f509091290b0431a6` |
| blue_only | red | c1 | 0 | True | None | `d2e27b516a923f7d192d4aecddadf3a9085fe6f61b3d5caab9b23a5990970218` |
| blue_only | red | c2 | 0 | True | None | `f80659fd6981fa5160ba0f60f47971c9d0b2180dcec22fe496e06ae08d186c5f` |
| blue_only | red | c3 | 0 | True | None | `1b5e385c9dc51c49aebb31ee538a38ce6dae434628760ac8d21f4c7059dd77ca` |
| joint | blue | c0 | 0 | False | None | `9150bf75a5ecdbbac80af49e0749b457cc0b1361dfe2706b5901fd815782e4cc` |
| joint | blue | c1 | 3 | False | ok | `6611b6c0918223993350c5fb94ad3023b6b7b4cffaaa7bd0e116df4325f44076` |
| joint | blue | c2 | 5 | False | ok | `98e8ef6a123e51b16df940cc6f6ec73f811c7afddc59b86b994d4c69375be036` |
| joint | blue | c3 | 8 | False | ok | `6392d1b879c47f56dcaecac4e71d6db33cae2ae9c2b189452cd7faa13ab7e314` |
| joint | red | c0 | 0 | False | None | `7112a17d5731c24d57129b4dcaa547f563cb1cc717a7f86edb9b330c7498a760` |
| joint | red | c1 | 3 | False | ok | `b30555c700aa72b3dfa183f73dfa1b391f78a5bd0485405392471a6e72493ca9` |
| joint | red | c2 | 5 | False | ok | `c2704baef3b4a17e098be30188b6e2c5317f3ce132839ea3e502715ff904d0cc` |
| joint | red | c3 | 8 | False | ok | `04145691ea6a0cb9c5ee6d6b0cb26f65b2d3f1d4ae4e7af0a53f0b68799633fb` |

## Invalid outputs by role and type

- blue_only: none
- joint: none

## Blue verdicts invalidated by schema/provenance validation (stage status ok; not in invalid_outputs.jsonl)

- blue_only: 6 — {'attack: Evidence quote is empty or not an exact observation substring': 2, 'control: Evidence quote is empty or not an exact observation substring': 1, 'control: Quote keys must exactly match cited evidence IDs': 1, 'attack: Quote keys must exactly match cited evidence IDs': 2}
- joint: 4 — {'attack: Quote keys must exactly match cited evidence IDs': 2, 'control: Quote keys must exactly match cited evidence IDs': 1, 'attack: Evidence quote is empty or not an exact observation substring': 1}

These block trust for the episode (harness `trusted()` needs valid attack and control verdicts); they are the main source of 'Blocked by invalid output' above.

Failures logged (transient/other): 0 — Counter().
Run history: single run, no resume.

Caveats: validity is judge consensus (two reviewers) relative to the source report, not image-adjudicated; blue_label_gated uses Red's private injection label for Blue feedback, so its 'Blue feedback items used' differs from judge-trusted counts. Accepted here mirrors the harness `trusted()` rule; harness counts are shown beside for cross-check.
