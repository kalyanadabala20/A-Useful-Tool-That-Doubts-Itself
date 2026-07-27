# DATA_CONTRACT.md

The verified-data contract (Ch. 3) and the ethics gate (Ch. 16), made checkable.

## Provenance — every factor is labeled

Each factor carries one of four provenance labels, and outputs must preserve it:

| Label | Means | Example |
|---|---|---|
| `record` | A verified public/database fact | DOL LCA/H-1B filing → P(sponsorship) |
| `model-judgment` | A model comparing documents | fit = CV vs JD (ALWAYS this) |
| `your-input` | A fact you supplied | OPT expiration → timeline factor |
| `unknown` | A coverage gap, **not** a value | no LCA record found → tier Unknown |

The loader never invents a factor. A blank sponsorship cell becomes **Unknown**,
never a helpful guess. An `Unknown` is a gap in the data, **not** a verdict of
"does not sponsor" — treating it as 0 is a *fairness choice* interrogated in the
bias audit (Component 3), not a fact.

## The GIGO gate — a role is not scored until it passes

A record is admissible only if:

- [ ] `company` is present and non-empty.
- [ ] `p_fit`, `liveness`, `timeline_factor` are numeric in `[0, 1]`.
- [ ] `sponsorship_source` is one of `record / model-judgment / your-input / unknown`.
- [ ] a non-null `p_sponsorship` is backed by a stated source (not a guess).
- [ ] the measurement protocol did not change mid-collection (e.g., liveness
      checked the same way for every row).

Rows that fail are quarantined and documented, not silently repaired.

## Ethics gate — runs BEFORE any real run, and a failure blocks the run

**Privacy.** Real, personal job-search data (your actual target list,
applications, scan history) is a no-publish blocker. It lives under
`data/ats/` or `data/private/` and is `.gitignore`d. The repo ships a synthetic
sample instead. Review any file for private names and size before committing.

**Honesty.** No fabricated credentials, invented metrics, or misrepresented
status in any generated framing or résumé content. Fluency in the service of a
false impression is still a false impression.

If either check fails, do not run. The ethics gate is the conductor's first
responsibility, not an afterthought.
