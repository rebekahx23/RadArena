# Arena v3 visibility readers (December 6)

Contract: `docs/final/ARENA_V3_SPEC.md` § Visibility. Code: `src/radarena/arena_v3/visibility.py`, Modal driver
`scripts/arena_v3_visibility_modal.py`, tests `tests/test_arena_v3_visibility.py` (12 pass). Outputs:
`runs/arena-v3/visibility/{film_features.jsonl, readers.json, tag_manifest.json}` and
`runs/arena-v3/pools/{train,dev_frozen}.visibility.jsonl`. Everything heavy ran on Modal CPU containers.
Spend was about $0.6 of the $5 cap (estimated from container-seconds: 8,362 four-core container-seconds for
features, plus about 3 short fit runs and a smoke run). No GPU was used.

## What each item gets

`visibility = {score, reader, reader_validated, status, ...}`. The score is in [0, 1]: how strongly the image
supports the true sentence over the edited one, expressed as a percentile against train-study reference films:

- **Removal** (the finding is really present): the share of train MeSH-normal films that score below this film.
- **Insertion** (the finding is really absent): the share of train MeSH-positive films that score above this film.
  If the claimed side has at least 10 train positives, the per-hemithorax score is used.
- **Side swap**: the share of train normal films whose |p(R) − p(L)| is below p(true side) − p(edited side).

An item is **visible** if its score is at least 0.95 (removal, side swap) or at least 0.90 (insertion, size).
Otherwise it is **faint**. It is **unknown** if no reader passed validation for that family and finding.
`label_noise_suspect` flags items where the reader strongly contradicts the source report. When the primary
reader is T1's admission head, the item also carries `independent {reader, score, status}` from the best
validated reader that does not share a model with admission.

## Readers and IU exposure

| reader | training data (model card) | used for |
|---|---|---|
| `raddino_t1`: T1's RAD-DINO heads, rebuilt bit-for-bit (same OOF scores) | RAD-DINO: MIMIC, CheXpert, NIH, PadChest, BRAX (no OpenI); heads trained on IU train studies | cardiomegaly and effusion presence, effusion side (**the same model as admission**, used on user instruction) |
| `xrv512`: TorchXRayVision `resnet50-res512-all` | "pc-nih-rsna-siim-vin", no OpenI | pneumothorax, atelectasis, consolidation; the independent second reader for cardiomegaly and effusion |
| `raddino_cc_v` / `raddino_hemi_v`: new linear heads on RAD-DINO embeddings | IU train studies only, 5-fold cross-fit | edema and opacity presence, consolidation side |
| `pspnet_ctr`: TorchXRayVision ChestX-Det PSPNet | ChestX-Det (NIH subset) | CTR; validated for presence, failed for size |
| excluded | `densenet121-res224-all` (OpenI), Lingshu (IU-Xray), SIIM segmenters (Kaggle terms not accepted) | |

**Correction to P9b.** P9b called `resnet50-res512-all` "OpenI-leaky". Its package card and weight filename say
it was trained on pc-nih-rsna-siim-vin. The OpenI-trained XRV model is `densenet121-res224-all`.

**Not run:**
- CheXagent-2, a secondary pneumothorax reader with undocumented training data: xrv512 passed validation for
  pneumothorax presence, so it wasn't needed.
- Zero-shot CLIP-style models: nothing left for them to cover cheaply. Nodule is unknown by spec, and granuloma
  failed with every reader tried.

## Validation (train studies cross-fit or untouched; dev studies held out; never eval v4, S5, LoRA held-out or reserved test)

The gate was fixed before the results were seen:
- **Presence:** train AUC ≥ 0.75 with ≥ 15 positives. With 10–14 positives, train AUC ≥ 0.85 is required instead;
  this small-panel rule was set before any xrv512 pneumothorax number was seen. Where dev has ≥ 5 positives,
  dev AUC ≥ 0.70 is also required.
- **Side:** accuracy ≥ 0.75 on ≥ 10 unilateral train cases, and ≥ 0.70 on dev where dev has ≥ 5 cases.
- **Size:** mild vs moderate/severe AUC ≥ 0.70 with ≥ 8 cases per group.

Negatives are MeSH-normal films. Thresholds come from train only.

| finding / task | picked reader | train AUC or acc (n+) | dev AUC or acc (n+) | dev: positives visible / normals falsely "visible present" | status |
|---|---|---|---|---|---|
| cardiomegaly presence | raddino_t1 (2nd: xrv512 0.906/0.938) | 0.937 (156) | 0.954 (33) | 0.73 / 0.03 | validated |
| effusion presence | raddino_t1 (2nd: xrv512 0.972/0.945) | 0.941 (54) | 0.882 (7) | 0.86 / 0.09 | validated |
| effusion side | raddino_t1 (2nd: xrv512 0.78) | 0.826 (23) | 2/2 | – | validated |
| pneumothorax presence | xrv512 | 0.869 (**11**) | no dev positives; 7% of normals "visible present" | – | validated (small panel) |
| atelectasis presence | xrv512 | 0.879 (130) | 0.945 (26) | 0.62 / 0.05 | validated |
| consolidation presence | xrv512 | 0.917 (57) | 0.981 (14) | 0.86 / 0.05 | validated |
| edema presence | raddino_cc_v | 0.946 (21) | 0.997 (2) | – | validated |
| opacity presence | raddino_cc_v | 0.863 (237) | 0.891 (46) | 0.65 / 0.08 | validated |
| consolidation side | raddino_hemi_v | 0.917 (36) | 0.778 (9) | – | validated |
| granuloma presence | – | best 0.72 (177) | 0.73 | – | **failed** |
| atelectasis / opacity / granuloma / nodule side | – | best 0.69–0.74 | – | – | **failed** |
| pneumothorax side | – | 0.667 (9) | – | – | **failed** (too few) |
| cardiomegaly size | – | CTR 0.59, RAD-DINO 0.67, xrv512 0.68 (mild 76 vs mod/sev 14) | – | – | **failed** |
| effusion size | – | 0.83 but only 7 moderate/large | – | – | **failed** (too few) |
| nodule (all families) | – | xrv512 presence passed the gate (0.775 / 0.932) | | | **unknown by spec** |

## Which finding types have a validated reader (for the paper's caveat)

- **Validated:** insertion and removal of effusion, cardiomegaly, pneumothorax, atelectasis, consolidation, edema
  and opacity; side swaps of effusion and consolidation.
- **Unknown:**
  - nodule (spec);
  - granuloma (presence and side);
  - side swaps of atelectasis, opacity and pneumothorax;
  - every size change (cardiomegaly and effusion size failed; the other size findings have no reader).
- **Pneumothorax caveat:** 11 train positives, 0 dev positives. The device/"abnormal film" shortcut seen in P12
  was not controlled here.

## Coverage (visible / faint / unknown)

| pool | all | insertion | removal | side swap | size change |
|---|---|---|---|---|---|
| train (1,315) | 513 / 366 / 436 | 446 / 333 / 121 | 63 / 31 / 81 | 4 / 2 / 112 | 0 / 0 / 122 |
| dev_frozen (323) | 141 / 94 / 88 | 126 / 89 / 25 | 14 / 5 / 16 | 1 / 0 / 23 | 0 / 0 / 24 |

Insertion by finding, train (visible/faint):

| atelectasis | cardiomegaly | consolidation | edema | effusion | opacity | pneumothorax |
|---|---|---|---|---|---|---|
| 33/48 | 43/21 | 84/44 | 46/18 | 124/68 | 51/73 | 65/61 |

Nodule insertions (121) are unknown. Removal splits as cardiomegaly 47/22 and atelectasis 7/6; granuloma (72) is
unknown. Granuloma side swaps (76 of the 118 side swaps) are unknown. Per-cell counts for both pools are in
`tag_manifest.json`.

**Admission independence.** On the 334 train items whose primary reader is T1's head, the independent xrv512
reading agrees on status for 204: 131 both visible, 73 both faint. If only admission-independent readings are
used, visible drops from 513 to 465 on train and from 141 to 133 on dev. `label_noise_suspect` is set on 108 train
and 27 dev items, mostly insertions where the reader sees the inserted finding (effusion 35, pneumothorax 19).
These are candidates for report error, not attacks.

## Frozen dev pool

`dev_frozen.jsonl` is unchanged: sha256 `1cd11c29…9c515`, matching T1's manifest. Tags are in
`dev_frozen.visibility.jsonl` (full item plus `visibility`, keyed by item_id), sha256
`2406534f208d5bc0f2050e4553cbd63b4763a1cbf43ababa12387188be6f8097`.
`train.visibility.jsonl` has sha256 `3c1a25439e80b01a01322927a00841b45117d8e57dfaf0064344b9dd176f6f5e`.
Both hashes are recorded in `runs/arena-v3/visibility/tag_manifest.json`.

## Proposed schema change (for the manager; schema.py not edited)

Add `visibility: dict = field(default_factory=dict)` to `schema.Item`. Until then, `item_from_dict` rejects the
tagged rows. Use `visibility.read_items_with_visibility(path)` or `visibility.load_visibility(path)`
(item_id → visibility). New Red items can be tagged with `Readers().tag(item)`. This is CPU-only, needs the panel
film features, and covers train/dev studies only.
