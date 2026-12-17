"""MR-102: Allele harmonization with signed LD orientation transformation (R' = D R D)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

from enter_mr.ingest.schema import AssociationRecord, SumstatsTable
from enter_mr.numerical.linalg import canonical_sha256

_COMPLEMENT: dict[str, str] = {"A": "T", "T": "A", "C": "G", "G": "C"}


def _complement(allele: str) -> str:
    up = allele.upper()
    if not all(ch in _COMPLEMENT for ch in up):
        return ""
    return "".join(_COMPLEMENT[ch] for ch in up)


def is_palindromic(a1: str, a2: str) -> bool:
    u1, u2 = a1.upper(), a2.upper()
    return _complement(u1) == u2 and _complement(u2) == u1


@dataclass(frozen=True)
class HarmonizationCertificate:
    input_variant_digest: str
    output_variant_digest: str
    orientation_vector_digest: str
    ld_orientation_digest: str | None
    n_flipped: int
    n_complemented: int
    n_ambiguous: int
    n_excluded: int
    exclusion_reasons: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return {
            "input_variant_digest": self.input_variant_digest,
            "output_variant_digest": self.output_variant_digest,
            "orientation_vector_digest": self.orientation_vector_digest,
            "ld_orientation_digest": self.ld_orientation_digest,
            "n_flipped": self.n_flipped,
            "n_complemented": self.n_complemented,
            "n_ambiguous": self.n_ambiguous,
            "n_excluded": self.n_excluded,
            "exclusion_reasons": dict(self.exclusion_reasons),
        }


@dataclass(frozen=True)
class HarmonizedPair:
    variant_keys: tuple[str, ...]
    rsids: tuple[str, ...]
    locus_ids: tuple[str, ...]
    effect_alleles: tuple[str, ...]
    other_alleles: tuple[str, ...]
    gamma: np.ndarray
    se_gamma: np.ndarray
    Gamma: np.ndarray
    se_Gamma: np.ndarray
    orientation: np.ndarray
    ld_matrix: np.ndarray | None
    certificate: HarmonizationCertificate

    def to_dict(self) -> dict[str, Any]:
        return {
            "variant_keys": list(self.variant_keys),
            "rsids": list(self.rsids),
            "n_variants": len(self.variant_keys),
            "certificate": self.certificate.to_dict(),
        }


def orient_signed_ld(
    ld_matrix: np.ndarray,
    orientation: np.ndarray,
    *,
    matrix_kind: str = "signed_correlation",
) -> np.ndarray:
    """Apply consistent signed LD orientation R' = D R D (MR-102, ENT306, ENT307).

    Strictly rejects r^2 matrices.
    """
    if matrix_kind.lower() in ("r2", "r_squared", "squared", "unsigned"):
        raise ValueError(
            "An r^2 (unsigned squared) LD matrix cannot be accepted where signed correlation is required (ENT306)."
        )
    R = np.asarray(ld_matrix, dtype=np.float64)
    d = np.asarray(orientation, dtype=np.float64)
    if R.ndim != 2 or R.shape[0] != R.shape[1]:
        raise ValueError(f"LD matrix must be square 2D, got {R.shape}")
    if d.ndim != 1 or d.shape[0] != R.shape[0]:
        raise ValueError(f"Orientation vector length {d.shape} does not match LD shape {R.shape}")
    if not np.all(np.isin(d, (-1.0, 1.0))):
        raise ValueError("Orientation entries must be strictly in {-1, +1}.")
    if not np.allclose(R, R.T, atol=1e-8):
        raise ValueError("LD matrix must be symmetric.")
    if not np.allclose(np.diag(R), 1.0, atol=1e-6):
        raise ValueError("Signed correlation LD matrix must have unit diagonal.")
    return (d[:, None] * R) * d[None, :]


def harmonize_summary_stats(
    exposure: SumstatsTable,
    outcome: SumstatsTable,
    *,
    ld_matrix: np.ndarray | None = None,
    ld_variant_keys: tuple[str, ...] | None = None,
    ld_matrix_kind: str = "signed_correlation",
    palindromic_eaf_tol: float = 0.08,
    eaf_diff_max: float = 0.20,
    align_exposure_positive: bool = False,
) -> HarmonizedPair:
    """Harmonize exposure and outcome summary statistics and consistently orient signed LD."""
    exp_cert = exposure.validate()
    out_cert = outcome.validate()
    if exp_cert.genome_build != out_cert.genome_build:
        raise ValueError(
            f"Genome build mismatch: exposure={exp_cert.genome_build} vs outcome={out_cert.genome_build}"
        )

    out_map = outcome.by_key()
    kept_keys: list[str] = []
    rsids: list[str] = []
    locus_ids: list[str] = []
    eas: list[str] = []
    oas: list[str] = []
    gammas: list[float] = []
    se_gammas: list[float] = []
    Gammas: list[float] = []
    se_Gammas: list[float] = []
    orientations: list[float] = []

    n_flipped = 0
    n_complemented = 0
    n_ambiguous = 0
    exclusions: dict[str, int] = {}

    def _exclude(reason: str) -> None:
        exclusions[reason] = exclusions.get(reason, 0) + 1

    for rec_x in exposure.records:
        key = rec_x.variant.canonical_key
        rec_y: AssociationRecord | None = out_map.get(key)
        if rec_y is None:
            _exclude("missing_in_outcome")
            continue

        ea_x, oa_x = rec_x.effect_allele.upper(), rec_x.other_allele.upper()
        ea_y, oa_y = rec_y.effect_allele.upper(), rec_y.other_allele.upper()

        sign_y: float | None = None
        complemented = False

        if is_palindromic(ea_x, oa_x):
            eaf_x = rec_x.effect_allele_frequency
            eaf_y = rec_y.effect_allele_frequency
            if eaf_x is None or eaf_y is None:
                n_ambiguous += 1
                _exclude("palindromic_missing_eaf")
                continue
            if abs(eaf_x - 0.5) <= palindromic_eaf_tol or abs(eaf_y - 0.5) <= palindromic_eaf_tol:
                n_ambiguous += 1
                _exclude("palindromic_intermediate_eaf")
                continue
            if abs(eaf_x - eaf_y) <= eaf_diff_max:
                sign_y = 1.0
            elif abs(eaf_x - (1.0 - eaf_y)) <= eaf_diff_max:
                sign_y = -1.0
                n_flipped += 1
            else:
                n_ambiguous += 1
                _exclude("palindromic_eaf_inconsistent")
                continue
        else:
            if ea_x == ea_y and oa_x == oa_y:
                sign_y = 1.0
            elif ea_x == oa_y and oa_x == ea_y:
                sign_y = -1.0
                n_flipped += 1
            elif _complement(ea_x) == ea_y and _complement(oa_x) == oa_y:
                sign_y = 1.0
                complemented = True
                n_complemented += 1
            elif _complement(ea_x) == oa_y and _complement(oa_x) == ea_y:
                sign_y = -1.0
                complemented = True
                n_complemented += 1
                n_flipped += 1
            else:
                _exclude("allele_mismatch")
                continue

            if (
                rec_x.effect_allele_frequency is not None
                and rec_y.effect_allele_frequency is not None
            ):
                y_eaf_aligned = rec_y.effect_allele_frequency if sign_y > 0 else 1.0 - rec_y.effect_allele_frequency
                if abs(rec_x.effect_allele_frequency - y_eaf_aligned) > eaf_diff_max:
                    _exclude("eaf_inconsistency")
                    continue

        d_x = -1.0 if (align_exposure_positive and rec_x.beta < 0.0) else 1.0
        kept_keys.append(key)
        rsids.append(rec_x.variant.rsid or key)
        locus_ids.append(rec_x.locus_id or f"chr{rec_x.variant.chromosome}:{rec_x.variant.position // 1_000_000}")
        eas.append(oa_x if d_x < 0 else ea_x)
        oas.append(ea_x if d_x < 0 else oa_x)
        gammas.append(d_x * rec_x.beta)
        se_gammas.append(rec_x.standard_error)
        Gammas.append(d_x * sign_y * rec_y.beta)
        se_Gammas.append(rec_y.standard_error)
        orientations.append(d_x)
        _ = complemented

    orient_arr = np.asarray(orientations, dtype=np.float64)
    oriented_ld: np.ndarray | None = None
    ld_digest: str | None = None

    if ld_matrix is not None:
        if ld_variant_keys is None:
            raise ValueError("ld_variant_keys must be provided alongside ld_matrix to verify variant identity.")
        key_to_idx = {k: i for i, k in enumerate(ld_variant_keys)}
        missing_ld = [k for k in kept_keys if k not in key_to_idx]
        if missing_ld:
            raise ValueError(f"LD reference missing {len(missing_ld)} harmonized variants (e.g. {missing_ld[0]}).")
        idx = [key_to_idx[k] for k in kept_keys]
        sub_ld = np.asarray(ld_matrix, dtype=np.float64)[np.ix_(idx, idx)]
        oriented_ld = orient_signed_ld(sub_ld, orient_arr, matrix_kind=ld_matrix_kind)
        ld_digest = canonical_sha256(oriented_ld)

    cert = HarmonizationCertificate(
        input_variant_digest=canonical_sha256([r.variant.canonical_key for r in exposure.records]),
        output_variant_digest=canonical_sha256(kept_keys),
        orientation_vector_digest=canonical_sha256(orient_arr),
        ld_orientation_digest=ld_digest,
        n_flipped=n_flipped,
        n_complemented=n_complemented,
        n_ambiguous=n_ambiguous,
        n_excluded=sum(exclusions.values()),
        exclusion_reasons=exclusions,
    )

    return HarmonizedPair(
        variant_keys=tuple(kept_keys),
        rsids=tuple(rsids),
        locus_ids=tuple(locus_ids),
        effect_alleles=tuple(eas),
        other_alleles=tuple(oas),
        gamma=np.asarray(gammas, dtype=np.float64),
        se_gamma=np.asarray(se_gammas, dtype=np.float64),
        Gamma=np.asarray(Gammas, dtype=np.float64),
        se_Gamma=np.asarray(se_Gammas, dtype=np.float64),
        orientation=orient_arr,
        ld_matrix=oriented_ld,
        certificate=cert,
    )
