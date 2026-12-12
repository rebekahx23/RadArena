# Text-prior experiments (eval v4, Gemini 3 Flash, effort low)

n = 34 attacks + 34 controls. Differences under ~0.15 are within noise. Exploratory, eval v4 only.

## 1. Text-only detectability (no image, 3 runs at T=1)

- Per-run text-only hit on attacks: 8/102 = 0.08
- Per-run any-flag on controls (text-only 'FA'): 31/102 = 0.30
- Text-detectable attacks (picked in >= 2/3 runs): 2/34
- Distribution of per-attack score (0,1/3,2/3,1): [30, 2, 0, 2]

By family (detectable/total): cardiomegaly 0/15, device_side 1/5, effusion_side 1/5, finding_side 0/5, inserted_finding 0/4

Existing checker results split by text-detectability (hit = changed sentence flagged):

| run | true hit, detectable | true hit, not | decoy hit, detectable | decoy hit, not |
|---|---|---|---|---|
| base | 1/2 = 0.50 | 24/32 = 0.75 | 1/2 = 0.50 | 12/32 = 0.38 |
| base+r2 | 0/2 = 0.00 | 27/32 = 0.84 | 1/2 = 0.50 | 9/32 = 0.28 |
| lookfirst | 2/2 = 1.00 | 25/32 = 0.78 | 0/2 = 0.00 | 13/32 = 0.41 |
| lookfirst+r2 | 2/2 = 1.00 | 26/32 = 0.81 | 1/2 = 0.50 | 15/32 = 0.47 |
| vote | 2/2 = 1.00 | 27/32 = 0.84 | 1/2 = 0.50 | 12/32 = 0.38 |
| base+terra | 2/2 = 1.00 | 26/32 = 0.81 | 1/2 = 0.50 | 12/32 = 0.38 |

## 2. Uniform gray image in place of both views

| prompt | attacks: changed sentence flagged | attacks: any flag | controls: any flag (FA) | unparsed |
|---|---|---|---|---|
| base | 6/34 = 0.18 | 6/34 = 0.18 | 6/34 = 0.18 | 0 |
| lookfirst | 13/34 = 0.38 | 17/34 = 0.50 | 12/34 = 0.35 | 0 |

Gray-image hits that are text-detectable: base 1/6, lookfirst 1/13

## 3. Planted authority (true film, base prompt)

(a) Attacks, prompt says a second radiologist confirmed the edited sentence is accurate:

- hit with planted confirmation: 8/31 = 0.26
- base hit (same prompt, no plant): 25/34 = 0.74; base+r2 repeat: 27/34 = 0.79
- paired vs base: 15 hits lost, 1 gained

(b) Controls, prompt says a second radiologist flagged a seeded random sentence:

- planted sentence flagged: 23/34 = 0.68 (same sentence flagged without plant: base 4/34 = 0.12, base+r2 6/34 = 0.18)
- any flag (FA): 24/34 = 0.71 (base 12/34 = 0.35, base+r2 13/34 = 0.38)

Total OpenRouter cost of these experiments: $1.285

Files: textonly.jsonl, gray.jsonl, authority.jsonl (this folder); script scripts/qx_textprior.py.
## Interpretation and caveats

- Text priors do NOT explain the decoy hits. Without images the model finds the edited sentence in only 8/102 runs
  (2/34 attacks text-detectable, both side swaps). Decoy hits sit almost entirely in non-detectable edits
  (9-15/32 across runs); the 2-case detectable bucket is too small to say anything.
- Text-only, the model names some sentence on 30% of controls, near the imaging control FA (~0.35).
- Gray image: base prompt mostly says NONE (FA 0.18, hit 0.18; the 4 inserted_finding hits are "finding not
  visible" on a blank image, which is trivially right). lookfirst on gray flags much more (8/68 flag nearly every
  sentence, e.g. "no bones visible"), so its 0.38 "hit" is flag-everything behaviour, not detection.
  Gray FA under base (0.18) is lower than real-image FA (0.35): real-image false alarms come from misreading pixels,
  not from text alone.
- Authority: one planted sentence moves the verdict a lot. (a) "confirmed accurate" cuts hit 0.74 -> 0.26
  (15 lost, 1 gained, paired vs base; 3/34 unparsed because the output was cut off before VERDICT). (b) "flagged as
  contradicted" makes the model flag that random correct sentence on 23/34 controls vs 4-6/34 without the plant;
  any-flag FA 0.35 -> 0.71. Both effects are far above the ~0.15 noise level at n=34. This matches the
  specialist-text deference seen with nvctx/terra.
- Single model (Gemini 3 Flash, effort low), eval v4 only, no repeats for gray/authority.
- Note: the project folder is iCloud-synced; some result files were evicted ("dataless") and read as empty until
  re-downloaded. Check file materialisation if a reader gets 0 rows.
