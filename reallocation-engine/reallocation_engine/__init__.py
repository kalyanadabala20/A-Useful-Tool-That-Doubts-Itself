"""The Reallocation Engine — a job-role triage tool that doubts itself.

Anchored to Nik Bear Brown, *The Reallocation Engine*, Ch. 11 (the Bayesian
Role Scorer), Ch. 3 (the verified-data contract), and Ch. 16 (the honest run).
"""
from .scorer import (
    RoleFactors,
    Score,
    score_role,
    gate_check,
    W_SPONSORSHIP,
    W_FIT,
    SKIP_BELOW,
    APPLY_ABOVE,
)
from .uncertainty import propagate
from .loader import load_roles
from .fairness import audit as bias_audit

__all__ = [
    "RoleFactors", "Score", "score_role", "gate_check", "propagate", "load_roles",
    "bias_audit",
    "W_SPONSORSHIP", "W_FIT", "SKIP_BELOW", "APPLY_ABOVE",
]
