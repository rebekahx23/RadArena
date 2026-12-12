# Experiment budget audit

Snapshot: 2026-12-06T05:54:25.299071+00:00. Offline only; no inference, deployment or provider account query.

- Historical project cap: $10.
- OpenRouter: $3.8178 deduplicated conservative accounting (1130 unique starts), versus $4.9056 before deduplication. Unknown/interrupted calls retain reserves; cached historical charges can overstate new spending.
- Modal completed-client-duration planning scenario: $1.8680, including the earlier MedGemma pilot.
- Modal deployment/stop-bounded planning scenario: $3.1406; this sums first-request-to-verified-stop windows separately by app ID and excludes stopped gaps.
- Remaining before Modal: $6.1822; after the two Modal scenarios: $4.3142 and $3.0416.
- **Verified spendable balance: unknown. No positive guaranteed allowance can be certified from these logs.**

Modal scenarios use dated local GPU prices plus a padded CPU/RAM allowance. They are not invoices or proven upper/lower bounds. Deployment builds, storage, pre-request startup loops, unlogged activity and other account usage remain unknown. Credits/payment fees are not inferred. The saved Modal app listing confirms all listed apps stopped with zero tasks. The earlier pilot additionally uses five verified full deployment lifetimes (1,067 seconds total), conservatively charging pre-request time as well. The unmatched old MedGemma26 request is bounded at its deployment stop (2026-12-06 05:15:06 UTC); the retry deployment is separate (05:31:45–05:42:20 UTC). App creation timestamps can precede worker allocation by hours and are not charged as GPU runtime.

Reproduce from the project root with `python3 reports/experiment_budget_audit_method_2026-12-05.py`. The JSON records source hashes, model durations, date totals and assumptions. OpenRouter copied traces are deduplicated by canonical full start-event SHA256; Modal copied attempts by attempt UUID. This preserves distinct real calls even when prompts match.
