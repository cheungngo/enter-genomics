"""ENTER-Transcriptomics (internal experimental extension): assay/probe reliability, scale guards, and deconvolution (PLAN-021 / Section 8)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Sequence

import numpy as np

from enter_genomics.contracts.guards import ScientificInvariantError
from enter_genomics.contracts.missingness import Lifted, MissingReason


class ExpressionScale(str, Enum):
    RAW_COUNTS = "RAW_COUNTS"
    CPM = "CPM"
    CP10K = "CP10K"
    LOG1P_CP10K = "LOG1P_CP10K"
    LOG2_CPM = "LOG2_CPM"
    NORMALIZED_UNKNOWN = "NORMALIZED_UNKNOWN"


class FeatureReliabilityState(str, Enum):
    RELIABLE_OBSERVED = "RELIABLE_OBSERVED"
    ANNOTATION_DISCREPANCY_OBSERVED = "ANNOTATION_DISCREPANCY_OBSERVED"
    PROBE_MULTIMAPPING_RISK = "PROBE_MULTIMAPPING_RISK"
    ASSAY_FLOOR_DETECTED = "ASSAY_FLOOR_DETECTED"
    READ_ASSIGNMENT_MECHANISM_UNVERIFIED = "READ_ASSIGNMENT_MECHANISM_UNVERIFIED"
    CROSS_PLATFORM_DISCORDANCE = "CROSS_PLATFORM_DISCORDANCE"


class DeconvolutionScope(str, Enum):
    FULL_TRANSCRIPTOME_INPUT = "FULL_TRANSCRIPTOME_INPUT"
    MARKER_RESTRICTED_NNLS = "MARKER_RESTRICTED_NNLS"
    EMPIRICAL_REFERENCE_DECONVOLUTION = "EMPIRICAL_REFERENCE_DECONVOLUTION"
    CURATED_SIGNATURE_SCORE = "CURATED_SIGNATURE_SCORE"


@dataclass(frozen=True)
class FeatureIdentity:
    probe_id: str
    gene_symbol: str
    hgnc_id: str
    ensembl_id: str
    annotation_release: str
    mapped_gene_count: int = 1
    cross_hybridizing: bool = False


def audit_feature_reliability(
    feature: FeatureIdentity,
    values: Sequence[float],
    *,
    detection_floor: float | None = None,
) -> dict[str, Any]:
    """Audit probe specificity, multimapping, and floor clamping without overclaiming read-discard mechanisms (103E-B-001/002)."""
    arr = np.asarray(values, dtype=float)
    finite = arr[np.isfinite(arr)]
    states: list[FeatureReliabilityState] = []
    if feature.mapped_gene_count > 1 or feature.cross_hybridizing:
        states.append(FeatureReliabilityState.PROBE_MULTIMAPPING_RISK)
    if finite.size == 0:
        return {
            "feature": feature.gene_symbol,
            "states": [s.value for s in states] + [FeatureReliabilityState.ASSAY_FLOOR_DETECTED.value],
            "estimable": False,
            "estimate": Lifted.missing(
                MissingReason.GENE_NOT_MEASURED,
                source_engine="enter-genomics.extensions.transcriptomics",
                operation_id="audit_feature_reliability",
                stage="variance_check",
                detail=f"No finite observations for {feature.gene_symbol}.",
            ),
        }
    std = float(np.std(finite))
    floor_clamped = std <= 1e-12 or (detection_floor is not None and bool(np.all(finite <= detection_floor + 1e-12)))
    if floor_clamped:
        states.append(FeatureReliabilityState.ASSAY_FLOOR_DETECTED)
        return {
            "feature": feature.gene_symbol,
            "states": [s.value for s in states],
            "estimable": False,
            "estimate": Lifted.missing(
                MissingReason.BELOW_DETECTION_LIMIT,
                source_engine="enter-genomics.extensions.transcriptomics",
                operation_id="audit_feature_reliability",
                stage="floor_check",
                detail=f"Feature {feature.gene_symbol} is floor-clamped / zero-variance (std={std:.3e}).",
            ),
        }
    if not states:
        states.append(FeatureReliabilityState.RELIABLE_OBSERVED)
    return {
        "feature": feature.gene_symbol,
        "states": [s.value for s in states],
        "estimable": FeatureReliabilityState.PROBE_MULTIMAPPING_RISK not in states,
        "mean": Lifted.observed(float(np.mean(finite))),
        "std": std,
    }


def reconstruct_library_size(values: Sequence[float], *, scale: ExpressionScale) -> Lifted[float]:
    """Prohibit unsupported np.expm1 inverse transformations on pre-logged normalized matrices (Section 10.1)."""
    if scale is not ExpressionScale.RAW_COUNTS:
        return Lifted.missing(
            MissingReason.INVALID_SCALE,
            source_engine="enter-genomics.extensions.transcriptomics",
            operation_id="reconstruct_library_size",
            stage="scale_check",
            detail=f"Cannot reconstruct raw UMI library size from scale={scale.value}.",
        )
    arr = np.asarray(values, dtype=float)
    if arr.size == 0 or not np.all(np.isfinite(arr)) or np.any(arr < 0):
        return Lifted.missing(
            MissingReason.ZERO_LIBRARY_SIZE,
            source_engine="enter-genomics.extensions.transcriptomics",
            operation_id="reconstruct_library_size",
            stage="count_check",
            detail="Invalid or negative counts.",
        )
    total = float(np.sum(arr))
    if total <= 0.0:
        return Lifted.missing(
            MissingReason.ZERO_LIBRARY_SIZE,
            source_engine="enter-genomics.extensions.transcriptomics",
            operation_id="reconstruct_library_size",
            stage="sum_check",
            detail="Library size equals 0.",
        )
    return Lifted.observed(total)


def validate_nnls_deconvolution(
    *,
    signature_matrix: np.ndarray,
    bulk_vector: np.ndarray,
    n_total_transcriptome_genes: int,
    scope: DeconvolutionScope = DeconvolutionScope.MARKER_RESTRICTED_NNLS,
) -> dict[str, Any]:
    """Run marker-restricted NNLS with conditioning diagnostics; NEVER fall back to uniform 1/n_ct on failure."""
    from scipy.optimize import nnls

    S = np.asarray(signature_matrix, dtype=float)
    y = np.asarray(bulk_vector, dtype=float)
    if S.ndim != 2 or y.ndim != 1 or S.shape[0] != y.shape[0] or S.shape[0] < S.shape[1]:
        return {
            "scope": scope.value,
            "weights": Lifted.missing(
                MissingReason.MODEL_NONCONVERGENCE,
                source_engine="enter-genomics.extensions.transcriptomics",
                operation_id="validate_nnls_deconvolution",
                stage="shape_check",
                detail="Underdetermined or invalid NNLS matrix; uniform 1/n_ct fallback is forbidden.",
            ),
        }
    if not (np.all(np.isfinite(S)) and np.all(np.isfinite(y))):
        return {
            "scope": scope.value,
            "weights": Lifted.missing(
                MissingReason.INPUT_MISSING,
                source_engine="enter-genomics.extensions.transcriptomics",
                operation_id="validate_nnls_deconvolution",
                stage="finite_check",
                detail="Non-finite entries in NNLS inputs; uniform fallback is forbidden.",
            ),
        }
    coef, rnorm = nnls(S, y)
    total = float(np.sum(coef))
    if total <= 0.0:
        return {
            "scope": scope.value,
            "weights": Lifted.missing(
                MissingReason.MODEL_NONCONVERGENCE,
                source_engine="enter-genomics.extensions.transcriptomics",
                operation_id="validate_nnls_deconvolution",
                stage="nnls_fit",
                detail="NNLS converged to zero vector; uniform 1/n_ct fallback is forbidden.",
            ),
        }
    cond = float(np.linalg.cond(S))
    pred = S @ coef
    corr = float(np.corrcoef(y, pred)[0, 1]) if np.std(y) > 0 and np.std(pred) > 0 else float("nan")
    return {
        "scope": scope.value,
        "n_signature_genes_used": int(S.shape[0]),
        "n_total_transcriptome_genes": int(n_total_transcriptome_genes),
        "condition_number": cond,
        "reconstruction_r": corr,
        "normalized_coefficients": Lifted.observed((coef / total).tolist()),
        "absolute_cell_fractions_validated": False,
        "residual_norm": float(rnorm),
    }
