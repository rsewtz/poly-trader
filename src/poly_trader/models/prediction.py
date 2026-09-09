"""Outcome probability contract, independent of strategy and execution."""

from dataclasses import dataclass
from datetime import datetime
from math import isfinite


@dataclass(frozen=True)
class Prediction:
    """Probability of one outcome as known at an aware prediction timestamp.

    Identity normalization and multi-outcome consistency belong to later pipelines.
    The timestamp alone cannot prove that upstream features were leakage-free.
    """

    market_id: str
    outcome_id: str
    probability: float
    predicted_at: datetime
    model_version: str

    def __post_init__(self) -> None:
        if not all((self.market_id.strip(), self.outcome_id.strip(), self.model_version.strip())):
            raise ValueError("Market, outcome, and model version must be nonempty.")
        if not isfinite(self.probability) or not 0.0 <= self.probability <= 1.0:
            raise ValueError("Probability must be finite and between zero and one.")
        if self.predicted_at.utcoffset() is None:
            raise ValueError("Prediction timestamp must be timezone-aware.")
