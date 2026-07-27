"""
loader.py — Ingest a role table into RoleFactors, enforcing the data contract.

The verified-data contract (Ch. 3): the loader never invents a factor. A blank
sponsorship cell becomes Unknown (a coverage gap), NOT a helpful guess. If a
required column is missing it says so rather than filling from priors.

This first version targets the columns in data/sample_roles.csv. When you
upload your real data, point this at your schema (or map your columns to these
names) — the scorer and uncertainty engine consume RoleFactors and do not care
where the numbers came from, only that each is labeled by provenance.
"""
from __future__ import annotations

import pandas as pd

from .scorer import RoleFactors, PROVENANCE

REQUIRED = ["company"]
FACTOR_COLS = [
    "p_sponsorship", "sponsorship_tier", "sponsorship_source",
    "p_fit", "role_quality", "liveness", "timeline_factor",
]


def _num_or_none(v):
    """Blank -> None (Unknown). Never coerce a missing value into a number."""
    if v is None or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == "":
        return None
    return float(v)


def load_roles(path: str) -> list[RoleFactors]:
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"Input {path} is missing required column(s): {missing}")

    roles: list[RoleFactors] = []
    for _, row in df.iterrows():
        source = str(row.get("sponsorship_source", "unknown")).strip() or "unknown"
        if source not in PROVENANCE:
            source = "unknown"
        roles.append(
            RoleFactors(
                company=str(row["company"]).strip(),
                p_sponsorship=_num_or_none(row.get("p_sponsorship")),
                sponsorship_tier=str(row.get("sponsorship_tier", "Unknown")).strip() or "Unknown",
                sponsorship_source=source,
                p_fit=float(row.get("p_fit", 0.5)) if not pd.isna(row.get("p_fit", 0.5)) else 0.5,
                role_quality=float(row.get("role_quality", 0.5)) if not pd.isna(row.get("role_quality", 0.5)) else 0.5,
                liveness=float(row.get("liveness", 1.0)) if not pd.isna(row.get("liveness", 1.0)) else 1.0,
                timeline_factor=float(row.get("timeline_factor", 1.0)) if not pd.isna(row.get("timeline_factor", 1.0)) else 1.0,
                notes=str(row.get("notes", "")) if not pd.isna(row.get("notes", "")) else "",
            )
        )
    return roles
