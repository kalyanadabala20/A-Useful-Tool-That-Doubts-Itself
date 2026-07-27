"""
fairness.py — The bias audit (Component 3), on real sponsorship tiers.

The engine's sponsorship term comes from DOL LCA disclosure records. Those
records over-represent large, frequent filers and under-represent small or new
sponsors and any employer whose name/title didn't match on the join — all of
which surface as "Unknown". The default rule (Unknown -> 0) then pushes those
roles toward Skip. Because you then don't apply, you never generate the evidence
that would correct the record: a feedback loop.

This module quantifies that. It computes the selection rate (share recommended
Apply or Consider — i.e. NOT skipped) for record-backed roles vs Unknown roles,
under two competing fairness policies:

  * Unknown-as-0   : the conservative default. Protects the OPT clock; starves
                     Unknown (small/new/name-mismatched) sponsors of attention.
  * Unknown-as-prior: fills Unknown with the base rate of P(sponsorship) among
                     record-backed roles. Fairer to Unknown employers; spends
                     scarce days on roles that may not actually sponsor.

You cannot satisfy both. The report states which was chosen and its cost in days.
"""
from __future__ import annotations

from statistics import mean

from .scorer import RoleFactors, score_role


def _selection_rate(roles, gate_mode="multiplier") -> float:
    """Share of roles NOT skipped (Apply or Consider)."""
    if not roles:
        return 0.0
    kept = sum(1 for r in roles if score_role(r, gate_mode).recommendation != "Skip")
    return kept / len(roles)


def _prior_from_records(roles) -> float:
    """Base-rate P(sponsorship) among record-backed (non-Unknown) roles."""
    vals = [r.p_sponsorship for r in roles
            if r.p_sponsorship is not None and r.sponsorship_source == "record"]
    return round(mean(vals), 3) if vals else 0.0


def audit(roles: list[RoleFactors]) -> dict:
    record_roles = [r for r in roles if r.p_sponsorship is not None]
    unknown_roles = [r for r in roles if r.p_sponsorship is None]
    prior = _prior_from_records(roles)

    # Policy A: Unknown -> 0 (default; leave as is)
    sel_record = _selection_rate(record_roles)
    sel_unknown_zero = _selection_rate(unknown_roles)

    # Policy B: Unknown -> prior (base rate among record-backed roles)
    unknown_as_prior = []
    for r in unknown_roles:
        r2 = RoleFactors(**{**r.__dict__})
        r2.p_sponsorship = prior
        r2.sponsorship_source = "model-judgment"  # it's now an imputation, label it
        unknown_as_prior.append(r2)
    sel_unknown_prior = _selection_rate(unknown_as_prior)

    return {
        "n_record": len(record_roles),
        "n_unknown": len(unknown_roles),
        "record_prior_P_sponsorship": prior,
        "selection_rate_record": round(sel_record, 3),
        "selection_rate_unknown_as_0": round(sel_unknown_zero, 3),
        "selection_rate_unknown_as_prior": round(sel_unknown_prior, 3),
        # Demographic-parity-style gap: record vs Unknown selection rates.
        "parity_gap_unknown_as_0": round(sel_record - sel_unknown_zero, 3),
        "parity_gap_unknown_as_prior": round(sel_record - sel_unknown_prior, 3),
    }


def print_audit(roles: list[RoleFactors]) -> None:
    a = audit(roles)
    print("\nBias audit — sponsorship provenance")
    print("=" * 60)
    print(f"  record-backed roles: {a['n_record']}   Unknown roles: {a['n_unknown']}")
    print(f"  base-rate P(sponsorship) among record roles: {a['record_prior_P_sponsorship']}")
    print(f"\n  selection (not-skipped) rate, record-backed:      {a['selection_rate_record']:.0%}")
    print(f"  selection rate, Unknown  (policy: Unknown->0):    {a['selection_rate_unknown_as_0']:.0%}")
    print(f"  selection rate, Unknown  (policy: Unknown->prior):{a['selection_rate_unknown_as_prior']:.0%}")
    print(f"\n  demographic-parity gap (record - Unknown):")
    print(f"    Unknown->0    : {a['parity_gap_unknown_as_0']:+.0%}  (the bias the default rule creates)")
    print(f"    Unknown->prior: {a['parity_gap_unknown_as_prior']:+.0%}  (closes the gap, at the cost of clock days)")
