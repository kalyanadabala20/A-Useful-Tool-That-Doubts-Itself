# data/supply_chain_roles.csv — provenance

**Domain:** Supply Chain Analyst roles (matching the operator's target search).
**Sponsorship source:** DOL LCA disclosure data, as indexed by h1bdata.info for
the exact job title "SUPPLY CHAIN ANALYST" (878 records, median $72,000, 522
employers; latest fiscal-year aggregate). h1bdata.info indexes the Department of
Labor OFLC disclosure files. Fetched July 2026. The authoritative primary source
is the DOL OFLC performance data page (see `scripts/pull_lca.py`).

## How each factor was derived (and its provenance label)

| Factor | Source label | Derivation |
|---|---|---|
| `p_sponsorship` / tier | `record` | From real LCA filing counts for the exact title. Mapping: ≥5 filings → Proven (~0.84–0.90); 2–4 → Likely (~0.50–0.70); 1 → Likely-thin (~0.40); no exact-title match → **Unknown** (`None`). |
| `p_fit` | `model-judgment` | Estimated for a procurement / supply-chain-analytics profile (SQL, Power BI, Tableau, Python). NOT a record. |
| `role_quality` | `record` (proxy) | Banded from the offered/median salary relative to the $72K role median. BLS/O\*NET anchor: SOC 13-1081 (Logisticians) / 13-1111 (Management Analysts) — refine with BLS OEWS. |
| `liveness` | `record`/synthetic | Not present in LCA data. Real rows default to 1.0; the "ghost posting" row is a **synthetic** scenario (liveness ≈ 0) to exercise the gate. |
| `timeline_factor` | `your-input` | Depends on the operator's OPT clock; placeholder values here. The "late-cycle" row is a **synthetic** scenario (timeline = 0). |

## Caveats that feed the skeptical checks

- **Unknown ≠ 0.** Apple, Walmart, Target, Nike show **no exact-title** LCA in
  the indexed data. All four sponsor heavily under *other* titles. Their Unknown
  is a **title/entity coverage gap**, not a verdict of non-sponsorship. Treating
  it as 0 (the default) is the bias the audit quantifies.
- **Title-match fragility.** "Supply Chain Analyst" misses "Supply Chain Data
  Analyst," "Sr. Supply Chain Analyst," "Operations Analyst," etc. A different
  title string yields a different employer set — a documented GIGO exposure.
- **Entity resolution.** Whole Foods (an Amazon subsidiary) files under its own
  name; a naive join treats it as unrelated to Amazon.
- **Rear-view lag.** LCA data is published quarterly on a 1–3 month lag; a
  company that started sponsoring last month still reads Unknown today.
- **Two synthetic rows** (ghost posting, late-cycle) are labeled in `notes` and
  exist only to exercise the liveness and timeline gates.
