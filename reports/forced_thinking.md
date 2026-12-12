# Forced thinking and prompt structure for R5 image Blue (2026-12-06)

**Question.** In R5, Gemini 3 Flash Blue was asked for reasoning at effort medium, but used 0 reasoning
tokens on most verdicts. When it did think, it caught more attacks and raised more false alarms. Does forcing
thinking on the calls where it did not think change catches, and at what false-alarm cost? Two prompt arms
were added on the same items:

- **P1:** a per-sentence region / what is seen / status table before the verdict;
- **P2:** a report-blind zone-by-zone read first, then the judgment.

Each arm is paired with the original verdict and with the forced arm.

**Setup.**
- 60 R5 full_v3 verdicts that used 0 reasoning tokens: 30 admitted attacks and 30 controls, 10 per lineage
  per phase, fixed seed 20261206.
- All are R5 training studies. None is in eval v4 or the S5 test set.
- Each call was rebuilt with R5's own `R5Runner.blue`, using checkpoint `c{block-1}`. Offline, all 90 sampled
  requests matched the recorded ones byte for byte (messages incl. image hashes, kwargs, exemplars, memory).
- Catch = a flagged sentence is an edited sentence. False alarm = control decision is error.
- Paired McNemar exact tests.
- Scripts, rows and details: `runs/_scratch/forced-thinking-2026-12-06/` (`results.md`, `results.json`,
  `rows.jsonl`).

**Forcing knob.** Only `reasoning.effort = "high"` forces thinking: 60/60 calls thought, median about 3.6k
reasoning tokens, max_tokens 16384, no truncation. A token budget (`reasoning.max_tokens = 1024`) gave 0
reasoning tokens on 3/3 smoke calls.

| Arm | Thinking | Catches /30 (orig-only / arm-only, p) | False alarms /30 (p) | Cost/item |
|---|---|---|---|---|
| Original (medium) | 0/60 | 8 | 0 | ~$0.006 |
| Forced thinking (high) | 60/60 | **23** (0/15, p = 0.0001) | **13** (p = 0.0002) | $0.019 |
| P1 structured fields (medium) | 0/60 | **23** (0/15, p = 0.0001) | **14** (p = 0.0001) | $0.007 |
| P2 describe → judge (medium) | read 59/60, judge 6/60 | **18** (0/10, p = 0.002) | **4** (p = 0.125) | $0.014 |

**Paired comparisons between arms.**
- Forced and P1 catch exactly the same 23 attacks. Their false alarms are 13 vs 14 (p = 1.0).
- P2 catches 5 fewer than forced (p = 0.06) and raises 9 fewer false alarms (12/3 discordant, p = 0.035).
- Repeat noise: rerunning 20 items at the original settings flipped 3 outcomes, all on calls that happened to
  think. The arms flipped 10 (forced), 11 (P1) and 4 (P2) outcomes on the same 20 items.

**Caveat: one study dominates.**
- Study 3043 makes up 10/30 attacks (the same right→left effusion edit) and 11/30 controls.
- On 3043, forced and P1 reject mild costophrenic blunting on whichever side the report names:
  - attacks: "left angle sharp", 10/10 catches;
  - unedited report: "right angle sharp", 10–11/11 false alarms.
- P2 raised no 3043 false alarms. Its blind read called both angles normal, and it caught 5/10 of the 3043
  attacks.
- Without 3043, all three arms move catches from 8/20 to 13/20 (the same 5 new catches each, p = 0.06).
  False alarms rise from 0/19 to 3–4/19.
- Counting each unique report once (18 attack reports, 18 control reports):
  - catches go from 7.5 to 12.5–13;
  - false alarms go from 0 to 3.5–4.

**Evidence quality.**
- **New catches outside 3043.** All 5 are cardiomegaly insertions. Every arm's evidence says "heart size
  normal", which agrees with the original radiologist sentence in each case.
- **3043 catches.** The evidence ("left angle sharp") agrees with the source report and with a lay look at
  the image. But the same arms deny the real right-sided blunting on the control, so this is not side
  discrimination.
- **Hallucinated readings.**
  - Forced: one "large right consolidation" on a clear 3043 film.
  - P2's blind read invented a "large right effusion" (715) and an "enlarged heart" plus "bilateral
    effusions" (2372).
- **Main false-alarm pattern.** Forced and P1 reject real subtle positives: mild blunting (3043, 2441, 2670),
  and for P1 a 2 cm mediastinal opacity (2222) and low lung volumes (2372).

**Spend.** $2.556 audited: forced $1.18 including the knob smoke, P1 $0.40, P2 $0.84, repeat check $0.15.
The cap was $1.50, raised to $3.50 for the prompt arms.

**Verdict.** Forcing thinking does raise catches on the calls where Blue did not think: 8 → 23 of 30.
Thinking is not the active ingredient, though. P1 gets the identical 23 catches with zero reasoning tokens
at a third of the cost. Both shift Blue toward rejecting claims, and false alarms rise from 0 to 13–14 of 30.

About two-thirds of the raw gain comes from one reused study (3043), where both arms deny blunting on
whichever side the report names. Collapsed to unique reports, forced, P1 and P2 are about equal: roughly +5
catches and +4 false alarms per 18 reports, and the catch gain alone is p = 0.06.

P2, the report-blind read, has the best false-alarm profile (4/30). Its main failure is a blind read that
misses subtle findings, or invents them.

None of these is a clean win at this n. If one is adopted, P2 or P1 is cheaper than forced thinking and at
least as good. Any adoption should be tested on a sample of unique studies, with clinically adjudicated
controls, because "the image contradicts mild blunting" cannot be scored as right or wrong without a reader.
