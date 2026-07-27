# Validation Report — The Reallocation Engine, Audited

INFO 7375 · Computational Skepticism for AI
Domain: attention/ranking — reallocating application effort + OPT days across
**Supply Chain Analyst** roles.
Anchor: Nik Bear Brown, *The Reallocation Engine*, Ch. 11 (Bayesian Role Scorer).
Data: 21 real Supply Chain Analyst roles; sponsorship from DOL LCA disclosure
records (via h1bdata.info, exact title "SUPPLY CHAIN ANALYST"), fit as a
model judgment for a procurement/supply-chain-analytics profile. See
`data/PROVENANCE.md`.

**First honest run (real batch):** 21 roles → 6 Apply, 9 Consider, 6 Skip.
Skip rate 43%. Applies concentrate in Proven-tier sponsors with beatable
timelines (Chewy, Americold, Cummins, TE Connectivity, Qualcomm, Tesla); the
household names Google and Accenture Skip on one-filing records, and Apple/
Walmart/Target/Nike Skip as Unknowns. The 43% skip rate sits below the ≥50%
target because this list was curated toward known sponsors — a raw funnel
dominated by non-sponsors and ghost jobs would skip more. Documented, not gamed.

> **How to read the markers.** Text without a marker is the drafted argument —
> audit it, don't trust it. `[FILL FROM YOUR DATA]` = a number/finding that comes
> from your real dataset once loaded. `[YOUR AUDIT]` = a judgment that is
> irreducibly yours and must not be delegated.

---

## Component 1 — The working reallocation tool

**Objective (one sentence):** maximize expected return per hour of application
effort, subject to the OPT clock, by concentrating effort on live,
sponsorship-viable, well-matched roles and skipping the rest.

**What the objective leaves out:** the ~0.35 of composite weight not spent on
sponsorship and fit is deliberately unmodeled — referrals into the 54%
connections channel (Ch. 2), mission conviction, a known hiring manager, a
newly-sponsoring company whose LCA record lags. These are why the Override
exists; the engine cannot see them.

**Output + uncertainty.** For each role the tool emits Apply/Consider/Skip, the
composite, a 90% interval, a confidence (share of Monte-Carlo samples in the
modal recommendation), and every term with provenance. Uncertainty is
propagated by sampling fit (model judgment, sd 0.10), role quality (0.05), and
sponsorship — where an **Unknown is sampled across 0–0.5**, not fixed at 0, so
the gap is visible. On the real batch this shows up sharply: **Apple** (Unknown sponsorship) returns
a wide band (CI ≈ [0.14, 0.30]) driven entirely by the Unknown, and **NXP**
lands right on the threshold with only ~51% confidence in its Consider — the
tool is honestly saying "coin-flip, your call" rather than feigning certainty.

---

## Component 2 — Data validation & the GIGO gate

**Hidden assumptions this data makes that aren't true:**
- "Unknown sponsorship = does not sponsor." False — it is a coverage gap. Small
  or new sponsors file few LCAs and lag the public record.
- "A live posting is a real opening." False — 25–42% of listings are ghost jobs
  (Ch. 2); liveness is a gate for this reason.
- "Fit is a fact." False — fit is a model judgment, labeled as such everywhere.

**The gate (see `DATA_CONTRACT.md`):** a role is scored only if company is
present, `p_fit/liveness/timeline` are numeric in [0,1], `sponsorship_source` is
a valid provenance label, and any non-null sponsorship is backed by a stated
source. Failures are quarantined, not repaired.

**Real findings on the Supply Chain Analyst data:**
- **Title-match fragility (the failure the data hides).** The sponsorship signal
  is keyed to the exact string "SUPPLY CHAIN ANALYST." It silently misses "Supply
  Chain Data Analyst," "Sr. Supply Chain Analyst," and "Operations Analyst." A
  different title string returns a different employer set — so the gate must
  record which title(s) were queried, or the whole sponsorship column inherits a
  hidden scope error.
- **Entity resolution.** Whole Foods Market Services files under its own name; a
  naive join treats it as unrelated to Amazon, understating a real sponsor.
- **Unknown ≠ 0.** Four household names (Apple, Walmart, Target, Nike) have no
  exact-title LCA in the indexed data. They quarantine as **Unknown** (coverage
  gap), not as verified non-sponsors — the loader enforces this (blank →
  `None`, never a guess).
`[YOUR AUDIT]` — state your checkable quality standard (e.g. "every scored role
carries a title-query string and a fetch date") and which rows you quarantined.

---

## Component 3 — Bias audit (data → output)

**Trace.** Sponsorship comes from LCA/H-1B disclosure records. Those records
systematically over-represent large, frequent filers and under-represent small
firms and new sponsors, which surface as **Unknown**. Because the engine
defaults Unknown → 0, small/new sponsors are pushed toward Skip; because you
then don't apply, you never generate the evidence that would correct the record
— a **feedback loop** that entrenches the bias.

**Two fairness definitions in tension** (you cannot satisfy both):
- *Unknown-as-0* (conservative): protects the OPT clock, but systematically
  starves small/new sponsors of attention.
- *Unknown-as-prior* (e.g., Unknown → the base rate of sponsorship among
  comparable firms): fairer to small sponsors, but spends scarce days on roles
  that may not sponsor.

**Real quantitative result** (`fairness.py`, selection = share not skipped;
demographic-parity gap = record-backed rate − Unknown rate):

| Group | Selection rate |
|---|---|
| Record-backed roles (17) | **71%** |
| Unknown roles (4), policy Unknown→0 (default) | **0%** |
| Unknown roles (4), policy Unknown→prior (0.71 base rate) | **100%** |

Parity gap: **+71%** under Unknown→0 (the bias the default rule manufactures);
it flips to **−29%** under Unknown→prior. Every one of the four Unknown roles is
a household name that sponsors under other titles — so the default rule sends
100% of its miss to exactly the employers whose records are thinnest, and the
feedback loop (never apply → never learn they sponsor) entrenches it.

`[YOUR AUDIT]` — which policy you ship, and its cost in OPT days (Unknown→prior
would have added 4 roles' worth of effort here, some to genuine non-sponsors).
The highest-leverage intervention point argued from this data: the
Unknown-handling rule plus a title/entity-resolution pass before scoring.

---

## Component 4 — Explainability & its critique

**The explanation.** The composite is fully decomposable: each recommendation
ships with its per-term contribution and provenance (a transparent,
SHAP-equivalent breakdown for a linear composite with gates).

**Where the explanation is accurate yet misleading** (the gap is the point):
the tool reports **Meta** fit at 0.55, labeled *model-judgment* — arithmetic
exact. But that 0.55 is a document-similarity artifact; it cannot tell whether a
Flipkart procurement-analytics background is a *liability* or the exact
differentiator a big-tech supply-chain team is missing. `[YOUR AUDIT]` — pick
one real role from your batch where the fit number is correctly computed yet
substantively wrong for you, and say why no keyword captured it. The explanation
shows the true number and still points the wrong way.

---

## Component 5 — Causal & counterfactual reasoning (Pearl's three rungs)

**Rung 1 — Observation.** In the data, roles at proven-sponsor companies
correlate with better search outcomes (fewer invisible rejections, more
progression).

**Rung 2 — Intervention.** Does *reallocating your effort* to high-composite
roles *cause* more offers? Named confounders that could make the correlation
vanish under intervention:
- **Referral channel.** 54% of hires come through connections (Ch. 2). If offers
  are driven by referrals, then applying harder to high-score roles may not move
  P(offer) — the application isn't the causal lever, the introduction is.
- **Company size / competitiveness.** Proven sponsors are also larger and more
  competitive; "high sponsorship" is entangled with "harder to get." Concrete
  case: **Meta** scores high on sponsorship (6 filings) and role quality
  ($151K), yet a data-visible Apply there ignores that a procurement-profile
  candidate faces far stiffer competition than at, say, **Americold** — the
  composite cannot see selectivity, only filing history.
- **Selection into the dataset.** You only see outcomes for roles you engaged.

So the engine optimizes an **observational** quantity (sponsorship correlates
with not-being-invisibly-rejected), not a proven interventional one.

**Rung 3 — Counterfactual.** `[YOUR AUDIT]` — take one real past role you
skipped (or applied to). What would have happened under the opposite decision?
State the assumptions that counterfactual rests on (no unobserved referral, the
posting was as live as recorded, your timeline estimate held).

**Honest verdict.** The engine is **more causally defensible as a negative
screen than as a positive recommendation.** Skipping a P(sponsorship)=0 role is
close to a genuine intervention — you are removing a *known* dead-on-arrival
application, and the mechanism (no sponsorship → invisible rejection) is
concrete. But "Apply here → you will get an offer" is **correlation dressed as
causation**: the composite predicts viability, it does not establish that your
application causes the hire. Most reallocation engines quietly assume the
positive claim; this one states it is a filter, not a promise.

---

## Component 6 — Adversarial robustness & fragility

**The perturbation (named by the book):** flip the gates from multipliers to
additive weighted votes (`--gate-mode vote`) — a one-line change a reviewer
could wave through.

**The failure, demonstrated on the real batch:** the *late-cycle* Supply Chain
Analyst role (start past the OPT window, timeline factor 0). In correct
multiplier mode its composite is **0.000 → Skip**. In vote mode the same role
scores **~0.79 → Consider** — an impossible, legally un-startable role recommended
for effort. The gate-check proof reproduces this every run. A resource-mover
that flips a legally-impossible role from Skip to Consider under a perturbation a
human wouldn't notice is not "understanding" anything.

`[YOUR AUDIT]` — add one more realistic perturbation on your data (e.g., a stale
liveness signal, or an LCA record attributed to the wrong subsidiary inflating
sponsorship) and document the condition under which the recommendation flips.

---

## Component 7 — Delegation map + the hard-stop gate

**Delegation map (Ch. 16).** Given to the AI: scaffolding, schemas, formula
implementation, glue, docs — anything checkable against reality. Kept for the
human: weight calibration, plausibility audits, interpreting an Unknown tier,
privacy/honesty calls, and the final go/no-go. The explicit **override point**:
any recommendation you hold private information about — logged with the reason
naming the private fact.

**Hard stop.** The engine *recommends*; it does not act. It changes a person's
access to their own scarce time, so the non-negotiable gate is: **the human
approves each Apply before any effort is spent, and no run touches real personal
data or emits any framing/résumé content until the ethics gate (privacy +
honesty) passes.** Response on a triggered gate: *block* the run; the human
resolves it. "It ran unattended and moved the effort" is exactly the failure
this prevents.

---

## Uncertainty communication (woven through)

- A plain sentence a non-specialist would trust: *"For roles where we have a real
  sponsorship record, the recommendation is firm; where sponsorship is Unknown,
  the tool is guessing and says so — treat those as 'find out more,' not 'skip.'"*
- Where I would **not** trust this tool: any role whose recommendation hinges on
  an Unknown sponsorship tier, any role near the 0.30 threshold (the confidence
  drops — see the sample's borderline cases), and anything where you hold a
  referral the data never saw.

---

### AI Use Disclosure
See `AI_USE_DISCLOSURE.md`. The "What the AI could not do" field must name one
concrete Tier-4/5 instance from your run.
