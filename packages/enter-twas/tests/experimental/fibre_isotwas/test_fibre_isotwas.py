"""Abstract tests for quarantined Fibre-isoTWAS (RESOLVE-R1) contracts."""

from __future__ import annotations

import pytest

from enter_twas.experimental.fibre_isotwas import (
    BAR_INCREMENT,
    EXECUTABLE_ESTIMATOR,
    FibreIsoTWASAssessment,
    IsoformEquivalenceRecord,
    IsoformResolutionStatus,
    MultiplicityAssessment,
    PROMOTABLE,
    SupportEquivalenceKind,
)


def test_fibre_isotwas_guards() -> None:
    assert BAR_INCREMENT == 0
    assert EXECUTABLE_ESTIMATOR is False
    assert PROMOTABLE is False

    rec = IsoformEquivalenceRecord(
        record_id="EQ-1",
        gene_id="GENE_A",
        original_isoform_ids=("ISO_1", "ISO_2"),
        equivalence_kind=SupportEquivalenceKind.IDENTICAL_SUPPORT,
    )
    assm = FibreIsoTWASAssessment(
        gene_id="GENE_A",
        coarse_observation_id="GENE_A_SUM",
        fine_isoform_ids=("ISO_1", "ISO_2"),
        resolution_status=IsoformResolutionStatus.AGGREGATION_INFORMATION_LOSS,
        predictor_representation_kind="prediction_weight_set",
        equivalence_records=(rec,),
        multiplicity=MultiplicityAssessment(
            selected_family="screened_genes",
            selection_event="stage1_fdr_0.05",
            error_criterion="within_gene_fwer",
            within_family_only=True,
        ),
    )
    assert assm.to_dict()["promotable"] is False

    with pytest.raises(ValueError):
        IsoformEquivalenceRecord(
            record_id="EQ-BAD",
            gene_id="GENE_A",
            original_isoform_ids=("ISO_1", "ISO_2"),
            equivalence_kind=SupportEquivalenceKind.APPROXIMATE_SIMILARITY,
            transitivity_assumed=True,
        )

    with pytest.raises(ValueError):
        MultiplicityAssessment(
            selected_family="screened_genes",
            selection_event="stage1",
            error_criterion="within_gene",
            within_family_only=True,
            global_simultaneous_guarantee_claimed=True,
        )
