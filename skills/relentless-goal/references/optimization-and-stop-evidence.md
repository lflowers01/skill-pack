# Optimization and stop evidence

Keep the job worth doing. On a deep request, do not stop at the first acceptable output or repeat a failed method harder. Optimize the actual outcome while keeping the user's constraints fixed.

1. **Set the comparison.** Name the metric and units (or a rubric with examples), direction, baseline conditions, decision threshold, guardrails, and authorized budget. If the baseline cannot be verified, label comparative claims unverified. Use matched inputs, repeated observations or uncertainty where relevant. Do not buy proof, increase access, contact others, or schedule more work without authorization.
2. **Hunt leverage.** Find the bottleneck; estimate an honest upper bound where possible. Consider removing work, changing the mechanism, and tuning the remaining steps. On a substantial task compare at least one credible structural alternative when applicable. Order candidates by plausible impact, evidence and cost of a decisive test. Test the best next candidate; never invent a quota.
3. **Keep a verified best.** Record expected gain and rollback before a reversible experiment. Retain a change only if evidence clears the threshold and the guardrails still pass. Check end-to-end outcomes and account for displaced cost. For example, speeding up a step that takes 1% of runtime by 100× makes the entire job only about 1% faster if all other work is unchanged. Never report a projected or isolated speedup as a measured overall gain.
4. **Challenge the result.** Use a fresh case, negative control, regression check, counterexample, or second source not used during tuning. Check that the metric hasn't been gamed. Reopen a plausible material opportunity revealed by the check. Meaningful work must change either the result or the next decision; more pages, retries and narration do not count.

## Two required decisions

- **Delivery:** All required criteria are verified. An explicit 100× hard target stays unmet until verified or changed by the user. A good partial result is still useful but does not pass.
- **Stopping:** If deep optimization was requested, the best result, strongest alternatives, skeptical check and remaining work must be accounted for. Show which opportunities were tested, which were ruled out by evidence or incompatible constraints, and which remain open. A credible unresolved in-scope gain prevents a plateau claim. Run its decisive test if feasible; otherwise name the verified gate. No finite search proves a global optimum without a valid bound matching the task.

Report one outcome: **target verified** when the explicit endpoint alone was requested; **bounded plateau** when both gates pass; **optimal under stated assumptions** only when a matching bound and achieved result prove it; or **incomplete/interrupted** when a deadline, permission, tool limit, or user stop prevents required further work. When interrupted, still deliver the best usable result. Do not spend past the budget or continue after a stop. Lack of access does not prove an option is unavailable.

## Compact stop record

Scope and constraints | baseline → verified best | guardrail evidence | strongest alternatives and dispositions | skeptical check | stop reason | next decisive test or reopening condition.

A performance audit preserves feature/visual parity and separates projections from measured results. A read-only proof review checks the actual statement, independent witnesses and reproducibility, and marks unavailable validation as unverified. A deadline-sensitive process handoff can give the usable draft first and separately state which authoritative source could still change the recommendation.
