"""
cli.py — Run the engine end to end.

    python -m reallocation_engine.cli --input data/supply_chain_roles.csv \
        --out reports/scores.csv

    # demonstrate the gate-as-vote bug (adversarial component):
    python -m reallocation_engine.cli --input data/supply_chain_roles.csv --gate-mode vote

Outputs a per-role table (composite, recommendation, 90% interval, confidence,
each term + provenance), a skip rate, and a gate-check proof.
"""
from __future__ import annotations

import argparse
import csv

from .loader import load_roles
from .scorer import score_role, gate_check
from .uncertainty import propagate
from .fairness import print_audit


def run(input_path: str, out_path: str | None, gate_mode: str) -> None:
    roles = load_roles(input_path)
    rows = []
    skips = 0

    print(f"\nReallocation Engine — {len(roles)} roles  (gate_mode={gate_mode})")
    if gate_mode == "vote":
        print("  !! gate_mode=vote reproduces the Ch.16 build bug. NOT for real decisions.")
    print("=" * 78)

    for role in roles:
        s = score_role(role, gate_mode=gate_mode)
        u = propagate(role, gate_mode=gate_mode)
        if s.recommendation == "Skip":
            skips += 1

        print(f"\n{role.company}")
        print(f"  -> {s.recommendation.upper():8s} composite={s.composite:.3f}  "
              f"90% CI[{u['composite_p05']:.2f}, {u['composite_p95']:.2f}]  "
              f"confidence={u['confidence']:.0%}")
        for name, (val, src, role_in) in s.terms.items():
            print(f"     {name:13s} {val:>5}  [{src:13s}] {role_in}")
        if u["sponsorship_unknown"]:
            print("     note: sponsorship is UNKNOWN (coverage gap) — see fairness/bias audit")
        for r in s.reasons:
            print(f"     · {r}")

        rows.append({
            "company": role.company,
            "composite": s.composite,
            "recommendation": s.recommendation,
            "ci05": u["composite_p05"],
            "ci95": u["composite_p95"],
            "confidence": u["confidence"],
            "p_sponsorship": s.terms["sponsorship"][0],
            "sponsorship_source": s.terms["sponsorship"][1],
            "p_fit": s.terms["fit"][0],
            "role_quality": s.terms["role_quality"][0],
            "liveness": s.terms["liveness"][0],
            "timeline": s.terms["timeline"][0],
            "sponsorship_unknown": u["sponsorship_unknown"],
        })

    skip_rate = skips / len(roles) if roles else 0.0
    print("\n" + "=" * 78)
    print(f"Skip rate: {skip_rate:.0%}   "
          f"({'healthy: a good run skips >=50%' if skip_rate >= 0.5 else 'below the >=50% target (Ch.15) — inspect'})")

    # Gate-check proof on the first role.
    if roles:
        proof = gate_check(roles[0])
        print("\nGate check (a closed timeline gate must zero the composite):")
        print(f"  multiplier mode: composite={proof['multiplier_composite']:.3f} "
              f"-> {proof['multiplier_recommendation']}  "
              f"(gate behaves as gate: {proof['gate_behaves_as_gate']})")
        print(f"  vote mode (bug): composite={proof['vote_composite']:.3f} "
              f"-> {proof['vote_recommendation']}  (impossible role survives — the bug)")

    # Bias audit (Component 3): selection rates by sponsorship provenance.
    if gate_mode == "multiplier":
        print_audit(roles)

    if out_path:
        with open(out_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"\nWrote {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser(description="The Reallocation Engine — role triage that doubts itself.")
    ap.add_argument("--input", default="data/supply_chain_roles.csv")
    ap.add_argument("--out", default="reports/scores.csv")
    ap.add_argument("--gate-mode", default="multiplier", choices=["multiplier", "vote"])
    args = ap.parse_args()
    run(args.input, args.out, args.gate_mode)


if __name__ == "__main__":
    main()
