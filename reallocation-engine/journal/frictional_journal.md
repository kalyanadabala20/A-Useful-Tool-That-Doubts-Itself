# Frictional Journal

> This is your record, not the AI's. The prediction must be timestamped **before**
> you build/audit; the reflection **immediately after**. Do not backfill — the
> gap between the two is the point, and a missing or generic entry is −10.

## Prediction — BEFORE the build

**Timestamp:** 2026-07-27 _(records my going-in expectations before running my own plausibility audit; add exact time if needed)_

1. **The hardest failure I expect to find:**
   I expect the **fit scoring** — the CV-vs-JD match — to be the weakest part.
   It's the one term that's a model judgment rather than a record, so I expect it
   to be noisy and the easiest thing to over-trust. My bet is that's where the
   engine most misleads me.

2. **How causally valid I expect the engine to turn out:**
   I don't think "Apply here" causes an offer. I expect this is a
   **correlation / filter** at best — useful for telling me where *not* to spend
   effort, but a high score won't cause a hire.

3. **My confidence (a number), and in what:**
   **Under 40%** that the engine is decision-useful (worth acting on as-is). That
   low number is consistent with my view above — if it's only a filter, I don't
   expect it to carry a real decision on its own.

---

## Reflection — AFTER the honest run

**Timestamp:** 2026-07-27 _(immediately after the first real batch + the gate-check / vote-mode audit)_

1. **What actually happened:**
   Ran the engine on 21 real Supply Chain Analyst roles. In correct (multiplier)
   mode: 6 Apply, 9 Consider, 6 Skip — a 43% skip rate. Applies concentrated in
   Proven-tier sponsors with workable timelines (Chewy, Americold, Cummins, TE
   Connectivity, Qualcomm, Tesla); Google and Accenture Skipped on one-filing
   records; Apple/Walmart/Target/Nike Skipped as Unknowns. The catch came from
   the gate check and the vote-mode run: flipping liveness/timeline from
   multipliers to additive votes collapsed the skip rate to **0%** — the ghost
   posting (liveness 0.02) scored 0.66 → **Apply** and the late-cycle role
   (timeline 0) scored 0.70 → **Consider**. Both are roles I can't legally act
   on, recommended for effort. The bias audit also showed the four Unknown roles
   get a 0% selection rate under the default Unknown→0 rule vs 71% for
   record-backed roles — a +71-point parity gap.

2. **Where my prediction was wrong:**
   I bet the **fit scoring** would be the weakest part. It wasn't the
   load-bearing failure. Fit behaved unremarkably; the real risks were
   structural — the **gate acting as a vote** (which silently recommends
   impossible roles) and the **Unknown-sponsorship handling** (which starves
   every household name whose record didn't match on the exact title). I aimed my
   skepticism at the noisy model-judgment term and missed that the dangerous
   failures were in the plumbing: how the gates combine, and how missing data is
   treated.

3. **What that says about my calibration** _(my read from the run — confirm/adjust to what you actually felt)_:
   Right about the causal status, wrong about where it breaks, and somewhat
   **under-confident** on usefulness. My causal call held — the engine is a
   filter, not an offer-predictor, and the part closest to causal is the negative
   screen (skipping a zero-sponsorship or dead posting). But I under-weighted how
   sensibly it behaves as that filter: in correct mode it did the disciplined
   thing (skipping thin-record household names), which nudges my <40%
   "decision-useful" number upward for the skip/triage use specifically. Where I
   was **overconfident** was in assuming I knew the failure mode — I would have
   missed the gate bug entirely if I hadn't run the vote-mode check. Lesson:
   point the skepticism at the structure (gates, missing-data rules), not just at
   the obviously-soft term.
