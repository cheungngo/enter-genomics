"""ENTER-Data: Unified empirical dataset registry, content-addressed cache, and integrity verification (PLAN-013..015)."""

from __future__ import annotations

from enter_genomics.contracts.lineage import (
    DatasetLineage,
    OverlapClassification,
    ReplicationAccounting,
    ReplicationAxis,
    account_independent_replications,
)
from enter_genomics.data.cache import ContentAddressedCacheKey, compute_cache_key, validate_cache_entry
from enter_genomics.data.integrity import (
    HONEST_USER_AGENT,
    GwasIntegrityCertificate,
    verify_gzip_completeness,
    verify_gwas_chromosomes,
)
from enter_genomics.data.registry import DatasetDescriptor, RunOutcome, classify_run_outcome

__all__ = [
    "ContentAddressedCacheKey",
    "DatasetDescriptor",
    "DatasetLineage",
    "GwasIntegrityCertificate",
    "HONEST_USER_AGENT",
    "OverlapClassification",
    "ReplicationAccounting",
    "ReplicationAxis",
    "RunOutcome",
    "account_independent_replications",
    "classify_run_outcome",
    "compute_cache_key",
    "validate_cache_entry",
    "verify_gwas_chromosomes",
    "verify_gzip_completeness",
]
