# NV-Reason-CXR-3B on eval v4, task `native`

```json
{
 "task": "native",
 "note": "hires max_pixels 1003520, quick sweep"
}
```

| film | reading supports ORIGINAL | supports EDIT | NEITHER | unjudged |
|---|---|---|---|---|
| true | 27/34 | 2/34 | 5/34 | 0 |
| decoy | 5/34 | 17/34 | 12/34 | 0 |
| blank | 14/34 | 5/34 | 15/34 | 0 |

True film: ORIGINAL is right. Decoy film: EDIT is right. Blank: NEITHER is right.
Image dependence, P(original|true) - P(original|decoy), NEITHER = 0 (34 attacks): +0.65 [95% CI +0.47, +0.79]
Same, decided readings only (21 attacks): +0.67 [95% CI +0.48, +0.86]
