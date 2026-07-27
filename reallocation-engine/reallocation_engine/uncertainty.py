"""
uncertainty.py — Attach an honest uncertainty to every recommendation.

A point composite (0.61 -> APPLY) hides how much it should be trusted. The
sources of uncertainty are different in kind, and the engine should say so:

  * fit is a MODEL JUDGMENT — a language model comparing two documents — so it
    carries real error (default sd ~0.10). It is never a verified record.
  * an UNKNOWN sponsorship tier is a coverage gap, not a 0. Modeling it as a
    hard 0 pretends to know something you don't. Here an Unknown is sampled
    across a wide band so the uncertainty is visible instead of hidden.
  * a composite sitting near the decision threshold (~0.3) is, by construction,
    a low-confidence decision — that is what "Consider" means.

We propagate these with a small Monte Carlo: sample each term from its
uncertainty, recompute the composite many times, and report

  - the mean composite and a 90% interval,
  - the probability of each recommendation (how often it flips), and
  - the modal recommendation plus a confidence = its share of samples.

This directly serves Component 1 (uncertainty attached) and the woven
uncertainty-communication requirement.
"""
from __future__ import annotations

import numpy as np

from .scorer import RoleFactors, score_role


def _sample_term(mean: float, sd: float, rng) -> float:
    """Draw one value in [0, 1] from a truncated normal-ish distribution."""
    return float(np.clip(rng.normal(mean, sd), 0.0, 1.0))


def propagate(
    role: RoleFactors,
    n: int = 2000,
    fit_sd: float = 0.10,
    role_quality_sd: float = 0.05,
    known_sponsorship_sd: float = 0.05,
    seed: int | None = 7,
    gate_mode: str = "multiplier",
) -> dict:
    """Monte Carlo uncertainty for one role.

    Returns composite mean/interval, per-recommendation probabilities, and the
    modal recommendation with a confidence.
    """
    rng = np.random.default_rng(seed)
    composites = np.empty(n)
    recs = []

    for i in range(n):
        # Sponsorship: an Unknown is a coverage gap -> sample wide, not 0.
        if role.p_sponsorship is None:
            sp = float(rng.uniform(0.0, 0.5))          # honest "we don't know"
        else:
            sp = _sample_term(role.p_sponsorship, known_sponsorship_sd, rng)

        sampled = RoleFactors(
            company=role.company,
            p_sponsorship=sp,
            sponsorship_tier=role.sponsorship_tier,
            sponsorship_source=role.sponsorship_source,
            p_fit=_sample_term(role.p_fit, fit_sd, rng),
            fit_source=role.fit_source,
            role_quality=_sample_term(role.role_quality, role_quality_sd, rng),
            role_quality_source=role.role_quality_source,
            liveness=role.liveness,               # gates held fixed (they are checks, not estimates)
            timeline_factor=role.timeline_factor,
        )
        s = score_role(sampled, gate_mode=gate_mode)
        composites[i] = s.composite
        recs.append(s.recommendation)

    recs = np.array(recs)
    labels, counts = np.unique(recs, return_counts=True)
    probs = {label: round(count / n, 3) for label, count in zip(labels, counts)}
    modal_idx = int(np.argmax(counts))
    modal = labels[modal_idx]

    return {
        "company": role.company,
        "composite_mean": round(float(composites.mean()), 4),
        "composite_p05": round(float(np.percentile(composites, 5)), 4),
        "composite_p95": round(float(np.percentile(composites, 95)), 4),
        "recommendation_probs": probs,
        "modal_recommendation": str(modal),
        "confidence": round(float(counts[modal_idx] / n), 3),
        "sponsorship_unknown": role.p_sponsorship is None,
    }
