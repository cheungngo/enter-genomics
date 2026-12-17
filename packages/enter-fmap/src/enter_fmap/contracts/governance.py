"""Governance decision contract enforcing BAR_INCREMENT = 0 and experimental quarantine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from enter_fmap.exceptions import ExperimentalPromotionError, ScientificInvariantError
from enter_fmap.version import BAR_INCREMENT


@dataclass(frozen=True)
class GovernanceDecision:
    """Explicit promotion and restriction record."""

    experimental: bool = True
    promotable: bool = False
    bar_increment: int = BAR_INCREMENT
    causal_promotion: bool = False
    clinical_promotion: bool = False
    restrictions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.bar_increment != 0:
            raise ScientificInvariantError(
                f"Standing invariant FMAP-INV-001 violated: bar_increment must be 0, got {self.bar_increment!r}."
            )
        if self.experimental and self.promotable:
            raise ExperimentalPromotionError(
                "Standing invariant FMAP-INV-018 violated: experimental outputs are non-promotable."
            )
        if self.causal_promotion:
            raise ScientificInvariantError(
                "Standing invariant FMAP-INV-006 violated: automatic causal promotion is prohibited."
            )
        if self.clinical_promotion:
            raise ScientificInvariantError(
                "Standing invariant FMAP-INV-007 violated: automatic clinical promotion is prohibited."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "experimental": self.experimental,
            "promotable": self.promotable,
            "bar_increment": self.bar_increment,
            "causal_promotion": self.causal_promotion,
            "clinical_promotion": self.clinical_promotion,
            "restrictions": list(self.restrictions),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "GovernanceDecision":
        return cls(
            experimental=bool(data.get("experimental", True)),
            promotable=bool(data.get("promotable", False)),
            bar_increment=int(data.get("bar_increment", 0)),
            causal_promotion=bool(data.get("causal_promotion", False)),
            clinical_promotion=bool(data.get("clinical_promotion", False)),
            restrictions=tuple(data.get("restrictions", ())),
        )
