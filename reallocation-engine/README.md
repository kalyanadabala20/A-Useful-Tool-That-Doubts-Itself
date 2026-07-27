# The Reallocation Engine, Audited — a role-triage tool that doubts itself

INFO 7375 · Computational Skepticism for AI
Domain: **attention / ranking** — reallocating a job-seeker's finite application
effort and OPT-clock days across candidate roles.
Anchored to Nik Bear Brown, *The Reallocation Engine* — Ch. 11 (the Bayesian
Role Scorer), Ch. 3 (the verified-data contract), Ch. 9 (role quality),
Ch. 15 (the skip rate), Ch. 16 (the honest run).

## What it reallocates

The scarce resource is **your time on a federal clock**. Each cold application
costs a slice of a finite OPT unemployment window. The engine scores each
candidate role and outputs a reallocation decision — **Apply / Consider /
Skip** — so effort concentrates where the expected return is, not where the
feedback (the application counter) is.

## The objective, in one sentence — and what it leaves out

> Maximize the expected return per hour of application effort, subject to the
> OPT clock, by concentrating effort on live, sponsorship-viable, well-matched
> roles and skipping the rest.

**What that objective leaves out** (and why the human stays in the loop): the
~0.35 of composite weight not spent on sponsorship and fit is deliberately
unmodeled — a referral into the 54%-of-hires connections channel (Ch. 2), a
mission you can speak to with conviction, a hiring manager you already know, a
company that started sponsoring last month before the LCA record caught up. The
engine cannot see any of these. They are the reason the **Override** exists.

## The composite (Ch. 11)

```
votes     = 0.35 * P(sponsorship) + 0.30 * P(fit)
composite = votes * liveness * timeline_factor
```

- **Sponsorship** (weight 0.35, ideally a DOL LCA/H-1B *record*) is weighted
  highest because it is the factor most likely to cause an *invisible*
  rejection.
- **Fit** (weight 0.30) is always a **model judgment** — a language model
  comparing your CV to a JD — never a verified record.
- **Liveness** and **timeline** are **gates (multipliers)**: a ghost posting or
  an impossible start date collapses the composite to ~0 regardless of the
  votes.
- **Role quality** (Ch. 9) can *demote* a weak role one notch but can never
  *lift* one — so **fit cannot rescue a non-sponsor**.
- Thresholds: composite `< 0.30` → Skip; `>= 0.40` with healthy sponsorship and
  timeline → Apply; otherwise → Consider.

Every term is labeled by provenance — **record / model-judgment / your-input** —
per the verified-data contract. A composite you cannot trace is an opinion in a
formatted box.

## Run it

```bash
pip install -r requirements.txt
python -m reallocation_engine.cli --input data/supply_chain_roles.csv --out reports/scores.csv

# Demonstrate the Ch. 16 build bug (gates demoted to votes):
python -m reallocation_engine.cli --input data/supply_chain_roles.csv --gate-mode vote
```

The run prints, per role: the recommendation, the composite with a 90%
uncertainty interval, a confidence, and every term with its provenance; then a
**skip rate** (healthy ≥ 50%, Ch. 15) and a **gate-check proof** that a closed
gate zeros the composite in multiplier mode but not in the buggy vote mode.

## Delegation boundary (Ch. 16)

| Given to the AI | Kept for the human |
|---|---|
| Scaffolding, schemas, formula implementation | Weight calibration |
| Boilerplate, glue, documentation drafts | Plausibility audits |
| Anything checkable against reality | Interpreting an "Unknown" sponsorship tier |
| — | Overrides (with a logged reason) |
| — | The final go/no-go, and the ethics gate |

**Hard stop:** the engine may *recommend*, but it must stop before any move that
spends a day of the clock. The human approves each Apply, and no run touches
real personal data or generates any framing/résumé content until the ethics
gate (privacy + honesty) passes. See `DATA_CONTRACT.md`.

## Repo map

```
reallocation_engine/   scorer.py · uncertainty.py · loader.py · fairness.py · cli.py
data/                   supply_chain_roles.csv (real) · PROVENANCE.md · sample_roles.csv
scripts/                pull_lca.py  (documented DOL/USCIS refresh, networked env)
reports/                validation_report.md · scores.csv (generated)
journal/                frictional_journal.md  (prediction before + reflection after)
AI_USE_DISCLOSURE.md    required on submission
logs/RUN_LOG.md         meaningful runs, catches, decisions
```

**Data.** Sponsorship comes from real DOL LCA disclosure records for the exact
title "Supply Chain Analyst" (via h1bdata.info, which indexes the DOL OFLC
files; median $72K, 522 employers). Fit is a model judgment; liveness/timeline
are documented. Full derivation and caveats in `data/PROVENANCE.md`; refresh via
`scripts/pull_lca.py`.
