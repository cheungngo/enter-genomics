"""Platform version and standing scientific invariants for ENTER-Genomics."""

from __future__ import annotations

__version__ = "0.4.0"
ENTER_SIS_VERSION = "4.0"
BAR_INCREMENT: int = 0

COMPONENT_BASELINES: dict[str, dict[str, str]] = {
    "enter-core": {"module": "enter_core", "baseline_version": "2.1.0", "role": "Mathematical and computational foundation"},
    "enter-ldsc": {"module": "enter_ldsc", "baseline_version": "3.0.0", "role": "Genetic architecture engine"},
    "enter-magma": {"module": "enter_magma", "baseline_version": "3.0.0", "role": "Gene and pathway association engine"},
    "enter-twas": {"module": "enter_twas", "baseline_version": "3.1.0", "role": "Molecular association and TWAS reconciliation engine"},
    "enter-coloc": {"module": "enter_coloc", "baseline_version": "3.1.0", "role": "Shared genetic signal engine"},
    "enter-mr": {"module": "enter_mr", "baseline_version": "1.0.0", "role": "Causal identification and weak-IV engine"},
    "cgr-enter": {"module": "cgr_enter", "baseline_version": "8.1.0", "role": "Biological context and evidence adjudication engine"},
    "enter-fmap": {"module": "enter_fmap", "baseline_version": "0.1.0", "role": "Fine-mapping uncertainty, partial identification, and evidence reliability engine"},
    "enter-prs": {"module": "enter_prs", "baseline_version": "0.1.0", "role": "Experimental polygenic prediction contracts and distributional transfer assessment engine"},
    "enter-cell": {"module": "enter_cell", "baseline_version": "0.1.0", "role": "Single-cell and pseudobulk donor-aware genomics engine (CR2, gene-universe certificates)"},
    "enter-spatial": {"module": "enter_spatial", "baseline_version": "0.1.0", "role": "Spatial transcriptomics coverage, null-model validation, and neuropathology bridge engine"},
}
