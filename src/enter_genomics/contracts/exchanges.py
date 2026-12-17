"""ENTER-SIS 3.0 (EG-019) cross-engine typed exchange contracts."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from enter_genomics.contracts.missingness import Lifted
from enter_genomics.contracts.results import freeze_value
from enter_genomics.contracts.variants import VariantUniverse


class ExchangeContractError(TypeError):
    """Raised when an invalid or incompatible scientific artifact crosses an engine boundary."""


@dataclass(frozen=True)
class PredictionWeightSet:
    """TWAS molecular prediction weights — NOT interchangeable with MarginalQTLStatistics or InstrumentSet."""

    model_id: str
    gene_id: str
    universe: VariantUniverse
    weights: tuple[float, ...]
    cv_r2: Lifted[float]


@dataclass(frozen=True)
class MarginalQTLStatistics:
    """Marginal cis/trans QTL summary statistics."""

    dataset_id: str
    gene_id: str
    universe: VariantUniverse
    betas: tuple[float, ...]
    ses: tuple[float, ...]


@dataclass(frozen=True)
class InstrumentSet:
    """Registered MR instrument set — explicitly separated from dense coloc regions and TWAS weights."""

    exposure_id: str
    universe: VariantUniverse
    betas: tuple[float, ...]
    ses: tuple[float, ...]
    selection_p_threshold: float
    is_thinned: bool = True


@dataclass(frozen=True)
class SampleOverlapEvidence:
    dataset_a: str
    dataset_b: str
    overlap_status: str  # "KNOWN_INDEPENDENT" | "KNOWN_OVERLAP" | "UNKNOWN"
    ldsc_intercept: Lifted[float]
    rg: Lifted[float]
    note: str = ""


@dataclass(frozen=True)
class SignalSharingEvidence:
    region_id: str
    universe: VariantUniverse
    pp_h0: float
    pp_h1: float
    pp_h2: float
    pp_h3: float
    pp_h4: float
    coverage_fraction: float
    min_joint_threshold: float = 0.50

    @property
    def pp34(self) -> float:
        return self.pp_h3 + self.pp_h4

    @property
    def conditional_h4_given_h34(self) -> Lifted[float]:
        if self.pp34 < self.min_joint_threshold:
            from enter_genomics.contracts.missingness import MissingReason
            return Lifted.missing(
                MissingReason.INSUFFICIENT_INFORMATION,
                source_engine="enter-coloc",
                operation_id="conditional_h4_given_h34",
                stage="coloc_guard",
                detail=f"Joint posterior PP3+PP4={self.pp34:.4f} < {self.min_joint_threshold}",
            )
        return Lifted.observed(self.pp_h4 / self.pp34)


@dataclass(frozen=True)
class DomainEvidenceEnvelope:
    engine: str
    entity_id: str
    source_datasets: tuple[str, ...]
    payload: Any
    experimental: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "source_datasets", tuple(self.source_datasets))
        object.__setattr__(self, "payload", freeze_value(self.payload))


def validate_mr_molecular_input(obj: Any) -> MarginalQTLStatistics | InstrumentSet:
    """EG-MT-015: Reject TWAS PredictionWeightSet supplied as MR marginal QTL / instrument input."""
    if isinstance(obj, PredictionWeightSet):
        raise ExchangeContractError(
            "PredictionWeightSet cannot be passed as MarginalQTLStatistics or InstrumentSet to ENTER-MR."
        )
    if not isinstance(obj, (MarginalQTLStatistics, InstrumentSet)):
        raise ExchangeContractError(
            f"Expected MarginalQTLStatistics or InstrumentSet, got {type(obj).__name__}."
        )
    return obj


def validate_dense_coloc_universe(universe: VariantUniverse, *, min_variants: int = 10, coverage_fraction: float = 1.0) -> None:
    """EG-MT-016: Reject a thinned MR instrument set supplied as a complete dense colocalization locus."""
    if universe.role == "mr_thinned_instruments" or "clumping" in universe.selection_history or "mr_thinning" in universe.selection_history:
        raise ExchangeContractError(
            "Thinned MR instrument universe cannot satisfy dense regional colocalization coverage requirements."
        )
    if universe.variant_count < min_variants or coverage_fraction < 0.80:
        raise ExchangeContractError(
            f"Insufficient dense-locus coverage (variants={universe.variant_count}, coverage={coverage_fraction:.2f})."
        )
