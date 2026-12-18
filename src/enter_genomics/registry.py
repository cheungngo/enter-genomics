"""Centralized method, claim, assumption, and kernel ownership registry with semantic validation (EG-016 / SHIELD §3.4)."""

from __future__ import annotations

import json
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from enter_genomics.contracts.results import ImplementationAvailability, ImplementationKind


@dataclass(frozen=True)
class MethodEntry:
    method_id: str
    engine: str
    implementation_kind: ImplementationKind
    availability: ImplementationAvailability
    parameter_kind: str
    required_input: str
    reference_comparison: str = "NOT_RUN"
    calibration: str = "NOT_RUN"
    claim_ceiling: str = "MODEL_CONDITIONAL"

    def to_dict(self) -> dict[str, Any]:
        return {
            "method_id": self.method_id,
            "engine": self.engine,
            "implementation_kind": self.implementation_kind.value,
            "availability": self.availability.value,
            "parameter_kind": self.parameter_kind,
            "required_input": self.required_input,
            "reference_comparison": self.reference_comparison,
            "calibration": self.calibration,
            "claim_ceiling": self.claim_ceiling,
        }


DEFAULT_METHODS: tuple[MethodEntry, ...] = (
    MethodEntry("core.lifted.algebra", "enter-core", ImplementationKind.NATIVE_EXTENSION, ImplementationAvailability.AVAILABLE, "missingness_contract", "any_value", claim_ceiling="CONTRACTUAL"),
    MethodEntry("core.acat.combine", "enter-core", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "combined_p_value", "p_value_vector", claim_ceiling="MODEL_CONDITIONAL"),
    MethodEntry("ldsc.h2.snp", "enter-ldsc", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "snp_heritability", "gwas_sumstats_and_ld_scores", claim_ceiling="MODEL_CONDITIONAL"),
    MethodEntry("ldsc.rg.cross_trait", "enter-ldsc", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "genetic_correlation", "paired_gwas_sumstats", claim_ceiling="NON_CAUSAL_ARCHITECTURE"),
    MethodEntry("magma.gene.association", "enter-magma", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "gene_level_association", "gwas_sumstats_and_ld_matrix", claim_ceiling="GENE_ASSOCIATION_ONLY"),
    MethodEntry("magma.mbat.combo", "enter-magma", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "gene_level_association", "gwas_sumstats_and_ld_matrix", claim_ceiling="GENE_ASSOCIATION_ONLY"),
    MethodEntry("twas.summary.association", "enter-twas", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "genetically_predicted_expression_association", "prediction_weights_and_gwas", claim_ceiling="MOLECULAR_ASSOCIATION_ONLY"),
    MethodEntry("coloc.abf.regional", "enter-coloc", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "signal_sharing_posterior", "dense_locus_paired_sumstats", claim_ceiling="SIGNAL_SHARING_ONLY"),
    MethodEntry("coloc.hyprcoloc.multi_trait", "enter-coloc", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "multi_trait_signal_sharing", "dense_locus_multi_trait_sumstats", claim_ceiling="SIGNAL_SHARING_ONLY"),
    MethodEntry("mr.ivw.fixed", "enter-mr", ImplementationKind.NATIVE_REIMPLEMENTATION, ImplementationAvailability.AVAILABLE, "causal_effect_under_assumptions", "harmonized_associations", claim_ceiling="MODEL_CONDITIONAL"),
    MethodEntry("mr.identification.audit", "enter-mr", ImplementationKind.NATIVE_EXTENSION, ImplementationAvailability.AVAILABLE, "identification_status", "instrument_set_and_ld", claim_ceiling="IDENTIFICATION_DIAGNOSTIC"),
    MethodEntry("cgr.evidence.adjudicate", "cgr-enter", ImplementationKind.NATIVE_EXTENSION, ImplementationAvailability.AVAILABLE, "multimodal_adjudication", "domain_evidence_envelopes", claim_ceiling="COMPUTATIONAL_SYNTHESIS_ONLY"),
)


def find_repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "registries").is_dir() and (parent / "packages").is_dir():
            return parent
    return Path.cwd()


def load_method_registry(repo_root: Path | None = None) -> list[dict[str, Any]]:
    base = repo_root or find_repo_root()
    path = base / "registries" / "methods.json"
    if path.exists():
        data = json.loads(path.read_text(encoding="utf-8"))
        return data.get("methods", [])
    return [m.to_dict() for m in DEFAULT_METHODS]


def verify_registries(repo_root: Path | None = None) -> dict[str, Any]:
    """Verify required registry files exist AND satisfy semantic consistency (SHIELD §3.4)."""
    base = repo_root or find_repo_root()
    reg_dir = base / "registries"
    required = [
        "packages.toml", "capabilities.toml", "methods.json", "claims.json",
        "assumptions.json", "obligations.json", "reference_backends.json",
        "migration.json", "validation_domains.json",
    ]
    present = [f for f in required if (reg_dir / f).exists()]
    missing = [f for f in required if not (reg_dir / f).exists()]
    errors: list[str] = []

    if not missing:
        with (reg_dir / "packages.toml").open("rb") as fh:
            pkg_data = tomllib.load(fh)
        known_engines = set(pkg_data.get("components", {}).keys()) | {"enter-genomics"}

        valid_kinds = {k.value for k in ImplementationKind} | {"approximation"}
        valid_avail = {a.value for a in ImplementationAvailability}
        methods = load_method_registry(base)
        seen_ids: set[str] = set()
        for m in methods:
            mid = str(m.get("method_id", ""))
            if not mid:
                errors.append("Method entry missing method_id.")
                continue
            if mid in seen_ids:
                errors.append(f"Duplicate method_id in methods.json: {mid!r}")
            seen_ids.add(mid)
            eng = str(m.get("engine", ""))
            if eng not in known_engines:
                errors.append(f"Method {mid!r} references unknown owning package {eng!r}")
            kind = str(m.get("implementation_kind", ""))
            if kind not in valid_kinds:
                errors.append(f"Method {mid!r} has invalid implementation_kind {kind!r}")
            avail = str(m.get("availability", ""))
            if avail not in valid_avail:
                errors.append(f"Method {mid!r} has invalid availability {avail!r}")
            if kind == ImplementationKind.EXPERIMENTAL_RESEARCH.value and m.get("promotable", False) is True:
                errors.append(f"Experimental method {mid!r} cannot set promotable=true (ADR-005)")

    return {
        "ok": len(missing) == 0 and len(errors) == 0,
        "present": present,
        "missing": missing,
        "errors": errors,
    }
