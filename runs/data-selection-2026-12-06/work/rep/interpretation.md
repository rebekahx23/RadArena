## Interpretation (final, 24 runs; supersedes the 18-run interpretation)

1. **Visible beats random, and it replicates (unchanged).** With 5 vs 5 seeds, eval v5 image dependence is +1.15 nats higher for visible (seed × study CI [0.42, 1.88]; seed-level Welch p = 0.016). The gain is in cardiomegaly and inserted findings. Both arms get the true film right about equally often (0.68 vs 0.70); visible holds a larger true margin that disappears on the decoy.
2. **Composition vs the visibility filter: now inconclusive; the 18-run claim is withdrawn.**
   - The 18-run version said composition explained most of the gap: visible − matched +0.19, matched − random +0.96, with 3 matched seeds.
   - The two added matched seeds came out at 4.00 and 2.00. matched is now 4.27 ± 1.37 over 5 seeds, the most variable arm.
   - visible − matched is +1.03 (seed × study CI [−0.03, 2.41], Welch p = 0.18). matched − random is +0.12 (CI [−1.14, 1.11]).
   - The new seeds came from a re-implemented sampler, but their reader-visibility mix matches the old seeds' (75–77% of A/B items visible, 8–9% suspects), so the sampler does not explain the drop.
   - Conclusion: the point estimate now favours visibility filtering over composition alone, but neither claim is supported at 5 seeds.
3. **Teacher selection collapses about as badly as adversary selection (3 seeds each).**
   - Teacher image dependence is 0.27 ± 0.24, adversary 0.02 ± 0.05. teacher − adversary is +0.24 (seed × study CI [0.02, 0.50], Welch p = 0.22). visible − teacher is +5.04 (CI [3.78, 6.38]).
   - Teacher is better on eval v4 catch (0.40 vs 0.10).
   - It is worse on abstention: it never answers "neither" on a blank film (0.00 on both eval v5 and eval v4, vs adversary 0.81 / 0.91), and it has blind false alarms of 0.37.
   - For hypothesis A: teacher beats adversary only marginally on image dependence. Both failure-driven selections are far worse than random or visible, and also worse than no LoRA (base 3.45).
4. **Abstention items restore blank "neither" and do not cost image dependence (3 seeds).**
   - Blank "neither" is 1.00 on every seed, on both eval v5 and eval v4.
   - Image dependence is 6.51 ± 0.94, and abstain − visible is +1.21 (seed × study CI [0.21, 2.38]; Welch p = 0.14). Abstain is at least as good as visible here, possibly better.
   - The cost is consistent across seeds, so it now looks real: eval v4 catch 0.67 ± 0.02 vs 0.75 ± 0.04, and eval v5 true-film both-orders accuracy 0.64 vs 0.68. Decoy drop is unchanged (0.48).
5. **Every fine-tuned arm loses side swaps (unchanged).** finding_side image dependence is about 0 in every arm, against base 0.99. device_side (held out) is about 0 everywhere. Eval v5 has no effusion_side attacks.
6. **Without abstention items, blank "neither" is unstable across seeds (unchanged):** 0.57–0.99 (random), 0.74–0.99 (matched), 0.80–0.99 (visible).

**Caveats:**
- The adversary and teacher seeds each reuse one fixed item set; only the training order changes. Teacher seed 0 was trained on an A100 in Part 3; every other run used an H100.
- Base is a single deterministic run.
- Eval v5 has 56 attacks over about 30 studies.
- Seed-level Welch tests with 3–5 seeds per arm have little power. The seed × study bootstrap CIs are the numbers to cite.
