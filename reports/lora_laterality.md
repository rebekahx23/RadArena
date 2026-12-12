# LoRA laterality fix: flip-and-swap augmentation, with and without a vision-merger LoRA

Date: December 6, 2026 (15:15–17:45 PT). Run folder and commands: `runs/lora-laterality-2026-12-06/MANIFEST.md`.
Numbers: `reports/lora_laterality.json` (= `runs/lora-laterality-2026-12-06/summary.json`).
STATUS: complete (both arms trained and scored; one seed each).

## Answer

**Laterality improved a little, and the evidence is mostly the mirror test. On real decoy films the side check is
still weak.** Cardiomegaly and inserted-finding gains are kept.

- **Mirror test (side families: picks the edited sentence on the flipped film; 0.5 = no side reading).**
  - base 0.49 / 0.50 / 0.50 (dev / eval v4 / eval v5); W3 m2 0.45 / 0.57 / 0.37;
  - arm a 0.55 / 0.70 / 0.71; **arm b 0.71 (CI 0.59–0.82) / 0.63 / 0.74 (0.58–0.87)**.
  - Paired against m2, mirror dependence (true − mirror margin) rises on eval v5: a +0.51 nats (0.24–0.80, sign
    p = 0.03), b +0.57 (0.15–0.96, p = 0.06). Dev: b +0.34 (−0.01–0.70); a +0.08 (ns).
  - Caveat: the arms trained on flipped films, so the mirror test is now in-distribution for them. It can be passed
    by learning "heart on the right ⇒ sides are swapped" without reading the finding's side.
- **Side image dependence on real decoys (true − matching-decoy margin, the cleaner test).**
  - Eval v4 vs m2: a +0.38 nats (0.17–0.61, sign p = 0.035), b +0.32 (0.10–0.56, p = 0.013). Eval v5 vs m2:
    a +0.26 (−0.07–0.62), b +0.42 (−0.08–0.91), ns. Dev vs m2: a −0.08, b +0.04, ns.
  - Against base the eval v5 gain disappears (base already had +0.66 nats on eval v5 finding side, which m2 had lost).
  - Absolute size stays small: 0.25–0.61 nats, against about 6 nats for cardiomegaly.
- **Side both-orders accuracy (original picked in both orders on the true film) does not move against m2.** Dev
  0.31 → 0.33 / 0.41; eval v4 8/15 → 8/15 / 9/15; eval v5 8/19 → 8/19 / 9/19. All McNemar p ≥ 0.34.
- **The vision LoRA (b vs a) adds little.** Mirror on dev +0.25 nats (0.01–0.51); otherwise no reliable difference.
  Device side (held out of training) shows no reliable gain in either arm (n = 4–6).
- **Kept gains.** Cardiomegaly both-orders 0.91 → 0.89 / 0.86 (dev), 13/15 in every adapter (eval v4), 32/35 →
  33/35 / 32/35 (eval v5). Inserted-finding both-orders unchanged (25/28 dev, 4/4, 2/2). Cardiomegaly image dependence
  drops a little against m2 (dev −0.35 / −0.70 nats; eval v5 −0.36 / −0.82) but stays at 6.0–6.7 nats (base 4.5–4.7).
  W3's selection constraint holds on dev_select for arm a (decoy drop 0.570 vs base 0.279; A/B balanced 0.727 vs m2 0.721).
- **Blank images.** Arm a says "neither" more often on gray films for side items (0.69–0.74 vs m2 1.00 on side
  families; all-family 0.47 vs 0.42 on dev). Arm b matches m2.

Verdict: **partial.** The flip augmentation made the adapter respond to a horizontal flip, and on eval v4 it shifted
side margins in the right direction on real decoys. It did not make side errors catchable: both-orders side accuracy
is unchanged, and adding the vision merger/last blocks did not change that. Mirror-flip data alone, with or without
vision LoRA, does not supply real-film side supervision. Real side-contrastive pairs (left vs right findings on
different patients) or a higher-resolution / localisation signal are the next things to try.

## Setup

- **Hypothesis.** W3's adapter learned no laterality because (i) the vision tower was frozen and (ii) the training
  data had few side-contrastive pairs.
- **Arms** (one seed each; W3 m2 hyperparameters: r 16, α 32, lr 3e-4, 1 epoch, micro-batch 4 × accumulation 4,
  263 optimizer steps, seed 0):
  - **(a) flip-and-swap.** Every side-family training item (finding_side, effusion_side and their R5 versions, all
    image conditions; blind effusion/opacity questions with a left/right answer) gets a mirrored copy: the images
    flipped horizontally, left↔right swapped in both sentences and in the gold side. The same A/B text is then
    asked on the original and the flipped film with opposite answers, a pure side contrast. 725 mirrors; the union
    was shuffled and cut to W3's 4,210 items so the step count matches W3 (618 mirrors kept, about 15% of W3's
    originals dropped at random).
  - **(b) = (a) + vision LoRA** on the vision merger (main + 3 deepstack mergers, fc1/fc2) and the last four vision
    blocks (23–26: attn qkv/proj, MLP fc1/fc2): 24 modules, 2.29M parameters at r 16 / α 32 (a lower vision rank of 8
    was intended, but the rank-pattern key did not match at launch; recorded in the config).
- **Caveat on the flip.** A flipped chest film has the heart on the right (looks like situs inversus). The mirrored
  copies teach "read the side from the image", but they are not anatomically realistic films.
- **Selection.** W3 picked lr 3e-4 / epoch 1 out of three candidates on dev_select. With a $10 cap there is no new
  sweep: both arms reuse that setting, and arm a's dev_select rows are only used to check W3's constraint (decoy drop
  not below base). Nothing was tuned on eval v4, eval v5 or S5 test studies.
- **Evaluation.** dev_report (200 held-out dev studies), then once eval v4 (34 attacks) and eval v5 (56 attacks): graded
  A/B margins (logp original − logp edited, mean of both orders) on true images, matching decoys, gray images and
  mirrored images. Primary metric: the side families (finding_side, effusion_side, device_side; device side is
  held out of training).
  - image dependence = true margin − decoy margin (> 0 means the image moves the choice);
  - mirror test: on the flipped true image a side swap becomes the matching sentence, so a side-reading model should
    pick the edited sentence (mirror_pick_edited ≫ 0.5) and its margin should drop (mirror dependence ≫ 0);
  - both orders = original picked in both orders on the true image.
- Baselines: base and W3 m2 rows from W3 and the eval v5 scoring run (re-used, not re-run). Eval v5 mirror rows for
  base and m2 were added in arm b's container.

## Results (graded A/B; pairs, both orders averaged; study-cluster bootstrap 95% CIs)

Side families pooled (finding + effusion + device side):

| set (pairs) | model | image dep. (nats) | both orders | mirror picks edited | mirror dep. (nats) |
|---|---|---|---|---|---|
| dev (39) | base | −0.27 (−0.74, 0.23) | 0.05 | 0.49 | −0.20 |
| | W3 m2 | 0.47 (0.15, 0.79) | 0.31 | 0.45 | 0.22 |
| | arm a | 0.40 (0.07, 0.74) | 0.33 | 0.55 (0.43, 0.68) | 0.31 (0.01, 0.61) |
| | arm b | 0.51 (0.10, 0.95) | 0.41 | **0.71 (0.59, 0.82)** | 0.56 (0.11, 1.03) |
| eval v4 (15) | base | −0.19 (−1.15, 0.62) | 1/15 | 0.50 | 0.19 |
| | W3 m2 | −0.07 (−0.46, 0.35) | 8/15 | 0.57 | 0.68 |
| | arm a | 0.31 (0.01, 0.61) | 8/15 | 0.70 (0.53, 0.87) | 0.81 (0.20, 1.48) |
| | arm b | 0.25 (−0.20, 0.74) | 9/15 | 0.63 (0.40, 0.83) | 1.10 (0.05, 2.10) |
| eval v5 (19) | base | 0.66 (−0.07, 1.38) | 4/19 | 0.50 | 0.80 |
| | W3 m2 | 0.19 (−0.24, 0.61) | 8/19 | 0.37 | 0.22 |
| | arm a | 0.45 (0.14, 0.79) | 8/19 | 0.71 (0.55, 0.87) | 0.73 (0.31, 1.13) |
| | arm b | 0.61 (0.08, 1.13) | 9/19 | 0.74 (0.58, 0.87) | 0.78 (0.11, 1.45) |

Per side family (image dependence; both orders): finding side eval v4 m2 0.35, 3/5 → a 0.60, 4/5 / b 0.80, 3/5;
eval v5 m2 0.02, 5/15 → a 0.36, 5/15 / b 0.48, 6/15. Effusion side eval v4 m2 −0.61, 2/5 → a 0.20, 3/5 / b −0.28, 4/5
(dev n = 5: a −0.90, b −0.34). Device side (held out) eval v4 m2 0.05 → 0.14 / 0.23; eval v5 0.83 → 0.80 / 1.09 (n = 4).

Other families:

| set | family | metric | base | W3 m2 | arm a | arm b |
|---|---|---|---|---|---|---|
| dev | cardiomegaly (44) | image dep. / both | 4.53 / 0.55 | 7.07 / 0.91 | 6.72 / 0.89 | 6.37 / 0.86 |
| dev | inserted (28) | image dep. / both | 4.92 / 0.75 | 3.67 / 0.89 | 4.55 / 0.89 | 4.99 / 0.93 |
| eval v4 | cardiomegaly (15) | image dep. / both | 4.37 / 9 | 5.08 / 13 | 4.97 / 13 | 5.41 / 13 |
| eval v4 | all (34) | both orders | 12/34 | 25/34 | 25/34 | 26/34 |
| eval v5 | cardiomegaly (35) | image dep. / both | 4.71 / 27 | 6.85 / 32 | 6.49 / 33 | 6.03 / 32 |
| eval v5 | all (56) | image dep. / both | 3.45 / 33 | 4.53 / 42 | 4.42 / 43 | 4.16 / 43 |

(Both orders here uses the A-vs-B readout, pred2. W3's report used the 3-way readout, which gives 12 → 23/34 on
eval v4.)

Paired tests against m2 (per-pair difference; bootstrap CI; exact sign test or McNemar) are in
`reports/lora_laterality.json` (`paired`).

## Caveats

- One seed per arm, no lr sweep. Side families are small (39 dev pairs, 15 eval v4, 19 eval v5), so CIs are wide.
- The mirror test is no longer a clean probe for these arms, because they trained on flipped films.
- About 15% of W3's original training items were dropped at random to keep 263 steps.
- Arm b's vision LoRA ran at r16/α32, not the intended r8 (rank-pattern key mismatch). Arm b's evals skip the text
  condition and dev_select. Arm a's gray-image behaviour on side items differs from m2's.
- The eval v5 mirror rows for base and m2 were scored in this run, with the same code and adapter as W3.
