"""
scorer.py — The Bayesian Role Scorer (Chapter 11).

The engine reallocates one scarce resource: the job-seeker's finite application
effort and OPT-clock days, across candidate roles. It ingests factors for each
role and outputs a reallocation recommendation: Apply / Consider / Skip.

Composite (Ch. 11, matching the arithmetic the book traces in Fig. 11.2):

    votes     = w_sp * P(sponsorship) + w_fit * P(fit)
    composite = votes * liveness * timeline_factor          # gate_mode="multiplier"

Three design decisions from Chapter 11 are load-bearing and are implemented
explicitly here so they can be audited:

  1. Sponsorship carries the highest vote weight (0.35 > fit 0.30). It is the
     factor most likely to cause an *invisible* rejection for a candidate who
     needs sponsorship.

  2. Liveness and timeline are GATES, not votes. A ghost posting or an
     impossible start date collapses the composite toward zero regardless of
     how strong sponsorship and fit are. They MULTIPLY; they do not add.

  3. FIT CANNOT RESCUE A NON-SPONSOR. Only sponsorship and fit are additive
     votes; nothing else lifts the composite. So a near-zero sponsorship cannot
     be carried over the threshold by a great fit. Role quality (Ch. 9) is
     reported and can DEMOTE a weak role, but it can never inflate a
     non-sponsor into Apply. The ~0.35 of weight not spent on the two votes is
     deliberately UNMODELED — team, mission, growth, the private facts the
     Override exists for. Naming that gap is part of the objective statement.

`gate_mode="vote"` deliberately reproduces the book's named build bug (Ch. 11 /
Ch. 16): the gates are added as weighted terms instead of multiplying, so an
impossible role fails to zero out. It exists ONLY so the adversarial-robustness
component (Component 6) can demonstrate the flip. Never run a real search in it.

Every term is labeled by provenance — record / model-judgment / your-input —
per the verified-data contract (Ch. 3). A composite whose terms you cannot
trace is an opinion in a formatted box, not a finding.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


# --- Weights and thresholds (single source of truth; audit these) -----------

# The two additive votes. They do NOT sum to 1.0 — the remaining ~0.35 of
# "weight" is intentionally unmodeled (see module docstring, point 3).
W_SPONSORSHIP = 0.35          # Ch. 7 (LCA / H-1B records)
W_FIT = 0.30                  # Ch. 11 (model judgment: CV vs JD)

# Decision thresholds on the composite (~0.3 per Ch. 11).
SKIP_BELOW = 0.30            # composite <  this            -> Skip
APPLY_ABOVE = 0.40          # composite >= this + healthy   -> Apply; else Consider

# A gate is "healthy" (does not by itself demote an Apply) above this.
GATE_HEALTHY = 0.60
# A closed gate (product below this) zeros the composite.
GATE_CLOSED = 0.05
# Role quality (Ch. 9) below this floor demotes a role one notch; it never lifts.
ROLE_QUALITY_FLOOR = 0.40
# Sponsorship at/below this is treated as "effectively a non-sponsor".
SPONSORSHIP_SOFT = 0.30

PROVENANCE = {"record", "model-judgment", "your-input", "unknown"}


@dataclass
class RoleFactors:
    """One candidate role, with every factor and its provenance."""
    company: str
    p_sponsorship: Optional[float]           # None == "Unknown" (a coverage gap)
    sponsorship_tier: str = "Unknown"        # Proven / Likely / Unknown / None
    sponsorship_source: str = "unknown"      # ideally "record" (DOL LCA/H-1B)
    p_fit: float = 0.5                        # ALWAYS a model judgment (Ch. 11)
    fit_source: str = "model-judgment"
    role_quality: float = 0.5                 # Ch. 9 (BLS/ONET); demotes only
    role_quality_source: str = "record"
    liveness: float = 1.0                     # Ch. 8 gate (ATS signals)
    liveness_source: str = "record"
    timeline_factor: float = 1.0              # Ch. 10 gate (OPT clock)
    timeline_source: str = "your-input"
    notes: str = ""

    def sponsorship_value(self) -> float:
        """Numeric sponsorship term. 'Unknown' is a coverage gap, defaulted to
        the conservative 0.0 (protect the OPT clock). How you fill an Unknown is
        a FAIRNESS CHOICE, not a fact — the bias audit (Component 3) interrogates
        exactly this line. See fairness.py."""
        return 0.0 if self.p_sponsorship is None else float(self.p_sponsorship)


@dataclass
class Score:
    company: str
    composite: float
    recommendation: str                      # Apply / Consider / Skip
    votes: float
    terms: dict = field(default_factory=dict)
    gate_zeroed: bool = False
    reasons: list = field(default_factory=list)


def _decide(composite: float, role: RoleFactors, gate_zeroed: bool) -> tuple[str, list]:
    reasons: list[str] = []
    if gate_zeroed or composite < SKIP_BELOW:
        reasons.append("A gate (liveness or timeline) collapsed the composite."
                       if gate_zeroed else
                       f"Composite {composite:.2f} is below the skip threshold {SKIP_BELOW}.")
        return "Skip", reasons

    sponsorship_healthy = role.sponsorship_value() > SPONSORSHIP_SOFT
    timeline_healthy = role.timeline_factor >= GATE_HEALTHY

    rec = "Consider"
    if composite >= APPLY_ABOVE and sponsorship_healthy and timeline_healthy:
        rec = "Apply"
        reasons.append(f"Composite {composite:.2f} clears the apply threshold "
                       f"{APPLY_ABOVE}; sponsorship and timeline are both healthy.")
    else:
        if not sponsorship_healthy:
            reasons.append("Sponsorship is soft/near-zero — fit does not rescue it; Consider at most.")
        if not timeline_healthy:
            reasons.append("Timeline has little buffer — Consider, not Apply.")
        if not reasons:
            reasons.append(f"Composite {composite:.2f} sits between {SKIP_BELOW} and {APPLY_ABOVE}.")

    # Role quality (Ch. 9) can DEMOTE a notch, never promote.
    if role.role_quality < ROLE_QUALITY_FLOOR:
        if rec == "Apply":
            rec = "Consider"
        elif rec == "Consider":
            rec = "Skip"
        reasons.append(f"Role quality {role.role_quality:.2f} is below the floor "
                       f"{ROLE_QUALITY_FLOOR} — demoted one notch (quality never lifts).")
    return rec, reasons


def score_role(role: RoleFactors, gate_mode: str = "multiplier") -> Score:
    """gate_mode='multiplier' is correct (Ch. 11). gate_mode='vote' reproduces
    the Ch. 16 build bug for the adversarial demonstration only."""
    if role.sponsorship_source not in PROVENANCE:
        raise ValueError(f"{role.company}: sponsorship_source must be one of {PROVENANCE}")

    sp = role.sponsorship_value()
    votes = W_SPONSORSHIP * sp + W_FIT * role.p_fit

    terms = {
        "sponsorship":  (round(sp, 3), role.sponsorship_source, f"vote w={W_SPONSORSHIP}"),
        "fit":          (round(role.p_fit, 3), role.fit_source, f"vote w={W_FIT}"),
        "role_quality": (round(role.role_quality, 3), role.role_quality_source, "demote-only (Ch.9)"),
        "liveness":     (round(role.liveness, 3), role.liveness_source, "GATE (multiplier)"),
        "timeline":     (round(role.timeline_factor, 3), role.timeline_source, "GATE (multiplier)"),
    }

    if gate_mode == "multiplier":
        composite = votes * role.liveness * role.timeline_factor
        gate_zeroed = (role.liveness * role.timeline_factor) < GATE_CLOSED
    elif gate_mode == "vote":
        composite = votes + 0.15 * role.liveness + 0.15 * role.timeline_factor
        gate_zeroed = False
        for name in ("liveness", "timeline"):
            v, s, _ = terms[name]
            terms[name] = (v, s, "vote w=0.15  [BUG: should multiply]")
    else:
        raise ValueError("gate_mode must be 'multiplier' or 'vote'")

    recommendation, reasons = _decide(composite, role, gate_zeroed)
    return Score(company=role.company, composite=round(composite, 4),
                 recommendation=recommendation, votes=round(votes, 4),
                 terms=terms, gate_zeroed=gate_zeroed, reasons=reasons)


def gate_check(role: RoleFactors) -> dict:
    """Prove a gate behaves as a gate: with timeline=0, the composite must be ~0
    (multiplier mode) yet stays high in the buggy vote mode."""
    closed = RoleFactors(
        company=role.company + " [gate-check: timeline=0]",
        p_sponsorship=0.99, sponsorship_tier="Proven", sponsorship_source="record",
        p_fit=0.99, role_quality=0.99, liveness=role.liveness, timeline_factor=0.0,
    )
    s_mult = score_role(closed, gate_mode="multiplier")
    s_vote = score_role(closed, gate_mode="vote")
    return {
        "company": role.company,
        "multiplier_composite": s_mult.composite,
        "multiplier_recommendation": s_mult.recommendation,
        "vote_composite": s_vote.composite,
        "vote_recommendation": s_vote.recommendation,
        "gate_behaves_as_gate": s_mult.composite < GATE_CLOSED,
    }
