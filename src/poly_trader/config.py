"""Explicit, fail-closed execution configuration; no dotenv side effects."""

import os
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Settings:
    execution_mode: Literal["paper"] = "paper"

    def __post_init__(self) -> None:
        if self.execution_mode != "paper":
            raise ValueError("Only paper mode is supported; live execution is unavailable.")

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> "Settings":
        values = os.environ if env is None else env
        mode = values.get("POLY_TRADER_EXECUTION_MODE", "paper")
        if mode != "paper":
            raise ValueError("POLY_TRADER_EXECUTION_MODE must be 'paper'.")
        return cls()
