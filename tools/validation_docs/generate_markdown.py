"""Deterministically generate validation dashboard, 20 study pages, and 10 engine cards."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import (
    CATALOG_DIR,
    REG_DIR,
    VAL_DOCS_DIR,
    load_json,
)

ENGINE_DETAILS: dict[str, dict[str, Any]] = {
    "ENTER-Core": {
        "doc_id": "DOC-VAL-ENG-001",
        "slug": "enter-core",
        "scope": [
            "Statistical kernels, probability calculations, and multiple-testing adjustment (BH-FDR)",
            "ACAT Cauchy combination, matrix diagnostics, and numerical precision",
            "Typed missingness propagation (`MISS != 0.0`), mathematical contracts, and execution invariance under `python -O`",
        ],
        "boundary": "Correct numerical kernels do not automatically validate the downstream scientific procedure or biological interpretation that invokes those kernels.",
    },
    "ENTER-LDSC": {
        "doc_id": "DOC-VAL-ENG-002",
        "slug": "enter-ldsc",
        "scope": [
            "Heritability estimation, genetic covariance, genetic correlation, and LD-score computation",
            "Reference-panel requirements, local versus genome-wide estimation, sample overlap, and population compatibility",
            "Jackknife uncertainty and nonpositive heritability handling",
        ],
        "boundary": "A genetic correlation computed over selected candidate loci is not automatically a genome-wide genetic correlation (see Study 083DvB motivating case in `docs/validation/crosswalks/study-083-lessons.md`).",
    },
    "ENTER-MAGMA": {
        "doc_id": "DOC-VAL-ENG-003",
        "slug": "enter-magma",
        "scope": [
            "SNP-to-gene assignment, gene-level association, competitive pathway analysis, and self-contained gene-set testing",
            "LD dependence, gene-size sensitivity, background-universe selection, and multiple-testing control",
            "Distinction among Official MAGMA analysis, ENTER-MAGMA estimator, ACAT-based gene aggregation, custom competitive enrichment, and curated biological program scoring",
        ],
        "boundary": "Each gene-aggregation and pathway-scoring estimator requires its own method identity and evidence record; custom enrichment is not equivalent to an official MAGMA binary run.",
    },
    "ENTER-TWAS": {
        "doc_id": "DOC-VAL-ENG-004",
        "slug": "enter-twas",
        "scope": [
            "Transcript prediction, prediction-weight identity, S-PrediXcan reconstruction, and genotype covariance",
            "LD conditioning, model coverage, single-SNP versus multi-SNP predictors, and prediction-equivalent models",
            "Molecular ambiguity and reconciliation obligations (e.g., NMNAT2 in Study 083DvA)",
        ],
        "boundary": "Prediction weights are not equal to marginal QTL coefficients (`Prediction weights != Marginal QTL coefficients`). TWAS association does not establish causal mediation.",
    },
    "ENTER-COLOC": {
        "doc_id": "DOC-VAL-ENG-005",
        "slug": "enter-coloc",
        "scope": [
            "Wakefield approximate Bayes factors, H0-H4 posterior interpretation, and prior sensitivity",
            "Locus density, shared variant coverage, multiple causal variants, and distinct LD-correlated signals",
            "Cross-population comparisons, molecular evidence resolution, and reference implementation parity",
        ],
        "boundary": "`PP.H4 ≈ 1` does not imply causal mediation and does not imply a unique causal gene (illustrated by competing aortic CCDC71L and PRKAR2B signals in Study 083DvA).",
    },
    "ENTER-MR": {
        "doc_id": "DOC-VAL-ENG-006",
        "slug": "enter-mr",
        "scope": [
            "Wald ratios, Fieller confidence sets, IVW, GLS-IVW, PCA-IVW, PC-GMM, and multivariable MR",
            "Conditional instrument strength, mediation, pleiotropy sensitivity, instrument dependence, weak-instrument inference, and estimand compatibility",
            "Worked interpretation example (Study 083DvC motivating case, not an executed ENTER-VALIDATE result): FG-based direct proxy conditional F = 38.86, BMI conditional F = 4.78, fasting insulin conditional F = 1.79 -> numerical estimate available, conditional identification failed, mediation proportion withheld, residual mechanism unresolved, clinical implication not established",
        ],
        "boundary": "Numerical MR and MVMR estimates remain diagnostic only when conditional instrument strength fails; mediation proportions and mechanistic labels must be withheld.",
    },
    "CGR-Enter": {
        "doc_id": "DOC-VAL-ENG-007",
        "slug": "cgr-enter",
        "scope": [
            "Evidence aggregation, independence accounting (`N_analysis_methods != N_independent_datasets`), and source-specific claim ceilings",
            "Experimental quarantine (`ADR-005`), cross-study handoffs, contradiction management, and biological-context restrictions",
            "Spatial evidence interpretation, missing-data abstention, and blocking unsupported causal or clinical escalation (principal governance cross-reference: `EV-404`)",
        ],
        "boundary": "Aggregation across multiple analytical methods or cohorts with unverified overlap cannot manufacture independent replication or clinical validity.",
    },
    "ENTER-FMAP": {
        "doc_id": "DOC-VAL-ENG-008",
        "slug": "enter-fmap",
        "scope": [
            "Fine-mapping contracts, matrix representation, numerical rank, and credible-set semantics",
            "Observational equivalence, variant distinguishability, population resolution, molecular resolution, and partial identification",
            "Strict separation among software implementation, mathematical reference agreement, empirical validation, scientific identification, and experimental promotion",
        ],
        "boundary": "ENTER-FMAP is experimental and quarantined under `ADR-005`. A successful mathematical reference calculation never automatically removes `ADR-005` quarantine (`BAR_INCREMENT = 0`).",
    },
    "ENTER-PRS": {
        "doc_id": "DOC-VAL-ENG-009",
        "slug": "enter-prs",
        "scope": [
            "Score construction, variant matching, allele harmonization, prediction performance, and population shift",
            "Directional transfer, distributional sensitivity, ensemble geometry, component attribution, calibration, and independent evaluation",
            "Four-level performance audit separation: Level A (published retrieved), Level B (published checked), Level C (independently reproduced), Level D (externally evaluated)",
        ],
        "boundary": "ENTER-PRS is experimental (`ADR-005`). The historical `PGS005000` pilot belongs to Level A (`LEVEL_A_PUBLISHED_RETRIEVED`) and does not establish independent reproduction, ancestry transfer, or clinical utility.",
    },
}


def render_dashboard(snap: dict[str, Any], engines_cat: dict[str, Any]) -> str:
    t = snap["target"]
    v = snap["validator"]
    p = snap["protocol"]
    target_commit = t["commit"] if t.get("commit") else "TARGET_REVISION_UNVERIFIED"
    reviewed = snap.get("snapshot_reviewed_utc") or "PENDING"

    rows = []
    for eng in engines_cat["engines"]:
        slug = eng["validation_card_path"].split("/")[-1]
        dims = eng["dimensions"]
        rows.append(
            f"| [{eng['name']}](engines/{slug}) | `{dims['V1']}` | `{dims['V2']}` | `{dims['V3']}` | `{dims['V4']}` | `{dims['V5']}` | {eng['scientific_status']} |"
        )
    orch = engines_cat["orchestration"]
    odims = orch["dimensions"]
    rows.append(
        f"| [{orch['name']}](engines/enter-genomics.md) | `{odims['V1']}` | `{odims['V2']}` | `{odims['V3']}` | `{odims['V4']}` | `{odims['V5']}` | {orch['scientific_status']} |"
    )

    unreg_rows = []
    for u in engines_cat.get("workspace_unregistered_packages", []):
        unreg_rows.append(f"| `{u['name']}` (`{u['id']}`) | `{u['status']}` | {u['note']} |")

    return (
        f"---\n"
        f"document_id: DOC-VAL-003\n"
        f"title: Scientific Validation Status Dashboard\n"
        f"document_type: validation-dashboard\n"
        f"component: ENTER-Genomics\n"
        f"scope: repository\n"
        f"status: active\n"
        f"documentation_version: \"1.0\"\n"
        f"source_revision: \"{v['commit']}\"\n"
        f"keywords:\n"
        f"  - validation\n"
        f"  - dashboard\n"
        f"  - enter-validate\n"
        f"  - status\n"
        f"related_documents:\n"
        f"  - docs/validation/index.md\n"
        f"  - docs/validation/reports/index.md\n"
        f"  - registries/external_validation/snapshots.lock.json\n"
        f"---\n"
        f"# Scientific Validation Status Dashboard\n\n"
        f"> **Auto-generated from `registries/external_validation/snapshots.lock.json`.** Do not edit by hand; regenerate via `python tools/validation_docs/generate_markdown.py`.\n\n"
        f"```text\n"
        f"ENTER-GENOMICS SCIENTIFIC VALIDATION DASHBOARD\n\n"
        f"Target repository:       {t['repository']}\n"
        f"Target release:          {t['version']}\n"
        f"Target Git commit:       {target_commit}\n\n"
        f"Validation repository:   {v['repository']}\n"
        f"Validator release:       {v['version']}\n"
        f"Validator Git commit:    {v['commit']}\n\n"
        f"Protocol digest:         {p['digest']}\n"
        f"Threshold digest:        {p['threshold_digest']}\n"
        f"Evidence snapshot:       {snap['snapshot_id']}\n"
        f"Snapshot status:         {snap['snapshot_status']}\n"
        f"Evidence generated:      {snap['snapshot_generated_utc']}\n"
        f"Evidence reviewed:       {reviewed}\n\n"
        f"Scientific promotion:    DISABLED\n"
        f"BAR_INCREMENT:           {snap['bar_increment']}\n"
        f"```\n\n"
        f"## Engine-by-dimension validation matrix\n\n"
        f"`NE` means **no qualifying version-bound evidence imported into this dashboard**. It is not a claim that no tests or validation work have occurred. Dimensions `V1`-`V5` are never collapsed into an aggregate validation score (`VALDOC-INV-007`).\n\n"
        f"| Engine | V1 | V2 | V3 | V4 | V5 | Scientific status |\n"
        f"|---|---|---|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n\n### Workspace packages not yet registered in ENTER-VALIDATE 2.0\n\n"
        f"| Package | Registration status | Note |\n"
        f"|---|---|---|\n"
        + "\n".join(unreg_rows)
        + "\n\n## Three separated report families\n\n"
        f"Following ENTER-VALIDATE 2.0, infrastructure readiness, scientific validation, and independent reproduction are strictly separated. A green infrastructure report never makes scientific validation green automatically.\n\n"
        f"| Report family | Current status | Detail |\n"
        f"|---|---|---|\n"
        f"| [Infrastructure readiness](reports/infrastructure-readiness.md) | `PINNED_METADATA_VERIFIED` | Source registries, 20 study manifests, 36 governance challenge definitions, and SHA-256 digests verified against `enter-validate@{v['commit'][:10]}`. |\n"
        f"| [Scientific validation](reports/scientific-validation.md) | `NOT_VERIFIED` (`TARGET_REVISION_UNVERIFIED`) | No version-bound empirical execution against `enter-genomics {t['version']}` has been imported; empirical runner remains `BLOCKED_CAPABILITY` (preflight only). |\n"
        f"| [Independent reproduction](reports/independent-reproduction.md) | `NOT_STARTED` | Independent third-party reproduction has not been demonstrated (`VAL-16 = NOT_STARTED`). |\n\n"
        f"## Historical pilot and open negative findings\n\n"
        f"- [Historical ENTER-VALIDATE 0.1.0 pilot report](reports/historical-pilot.md) — preserved separately as `HISTORICAL_ONLY` (`18/18` initial governance challenges `GOV-001`-`GOV-018`, `PGS005000` `LEVEL_A_PUBLISHED_RETRIEVED`, `5 PASSED / 10 BLOCKED_DATA / 1 NOT_STARTED` gates).\n"
        f"- [Negative and contradictory findings](reports/negative-findings.md) — `{len(snap['negative_and_unresolved_findings'])}` open/historical findings retained (`VALDOC-INV-011`).\n"
        f"- [Unresolved validation obligations](reports/unresolved-obligations.md) — explicit blockers required before any version-bound scientific pass.\n"
    )


def render_study_page(study: dict[str, Any], snap: dict[str, Any], idx: int, engines_for_study: list[str]) -> str:
    sid = study["study_id"]
    doc_id = f"DOC-VAL-STUDY-{idx:03d}"
    v_commit = snap["validator"]["commit"]
    ds_str = ", ".join(f"`{d}`" for d in study["datasets"]) if study["datasets"] else "Declared in study manifest"
    eng_str = ", ".join(f"`{e}`" for e in engines_for_study) if engines_for_study else "Platform-level"
    thr_json = json.dumps(study.get("thresholds", {}), indent=2) if study.get("thresholds") else "{}"

    return (
        f"---\n"
        f"document_id: {doc_id}\n"
        f"title: \"{sid} — {study['title']}\"\n"
        f"document_type: validation-study\n"
        f"component: ENTER-VALIDATE\n"
        f"scope: validation-study\n"
        f"status: active\n"
        f"documentation_version: \"1.0\"\n"
        f"source_revision: \"{v_commit}\"\n"
        f"keywords:\n"
        f"  - validation\n"
        f"  - \"{sid}\"\n"
        f"  - enter-validate\n"
        f"related_documents:\n"
        f"  - docs/validation/studies/index.md\n"
        f"  - docs/validation/validation-status.md\n"
        f"---\n"
        f"# {sid} — {study['title']}\n\n"
        f"```yaml\n"
        f"registration_status: PREREGISTERED\n"
        f"execution_status: NOT_VERIFIED\n"
        f"empirical_completion: false\n"
        f"target_revision_verified: false\n"
        f"independent_reproduction: NOT_VERIFIED\n"
        f"scientific_claim_status: NOT_EVALUATED\n"
        f"bar_increment: 0\n"
        f"```\n\n"
        f"## 1. Identity\n\n"
        f"- **Study ID:** `{sid}`\n"
        f"- **Protocol version:** ENTER-VALIDATE `{snap['validator']['version']}`\n"
        f"- **Registration status:** `PREREGISTERED`\n"
        f"- **Target capability:** `{study['target_capability']}`\n"
        f"- **Target engine(s):** {eng_str}\n"
        f"- **Priority:** `{study['priority']}`\n"
        f"- **Source repository:** `https://github.com/cheungngo/enter-validate` (`{study['source_path']}`)\n"
        f"- **Frozen source revision:** `{v_commit}`\n\n"
        f"## 2. Scientific question\n\n"
        f"Evaluate whether ENTER-Genomics capability `{study['target_capability']}` behaves reliably and honestly under `{study['title']}`, distinguishing conclusions justified by eligible genomic observations from numerically plausible but unsupported claims.\n\n"
        f"## 3. Failure mode under investigation\n\n"
        f"Silent over-claiming, unacknowledged numerical or statistical nonidentifiability, hidden fallback substitution, or invalid transfer within `{study['target_capability']}` (`{sid}`).\n\n"
        f"## 4. Hypotheses\n\n"
        f"### Primary hypothesis\n\n"
        f"Under the preregistered protocol in `enter-validate@{v_commit[:10]}`, the target capability satisfies its declared acceptance criteria within scope while preserving typed missingness (`MISS != 0.0`) and `BAR_INCREMENT = 0`.\n\n"
        f"### Alternative explanations\n\n"
        f"Observed agreement or discrepancy may reflect reference-panel mismatch, finite-sample variance, unmodeled LD structure, cohort overlap, or comparator implementation differences rather than biological truth.\n\n"
        f"### Explicit falsification conditions\n\n"
        f"Any silent coercion of missing data to zero, undocumented fallback, breach of preregistered numerical or decision thresholds, or unsupported causal/clinical escalation falsifies the capability within `{sid}`.\n\n"
        f"## 5. Target algorithms and method identities\n\n"
        f"Target interface: `{study['target_interface']}` (`mode={study['mode']}`, deterministic seed `{study['seed']}`). Authoritative method identities are pinned in `enter-validate/registries/validation/method_identities.toml`.\n\n"
        f"## 6. Eligible public datasets\n\n"
        f"Genome build: `{study['genome_build']}`. Registered public datasets: {ds_str}. No controlled-access or synthetic genomic substitution is permitted (`VAL-01`, `VAL-03`).\n\n"
        f"## 7. Reference comparators\n\n"
        f"Registered comparators are pinned in `enter-validate/registries/validation/comparators.toml` (see [Methods to Comparators Crosswalk](../crosswalks/methods-to-comparators.md)). Reference comparators are not treated as causal ground truth.\n\n"
        f"## 8. Primary endpoints\n\n"
        f"Defined in `enter-validate/registries/validation/endpoints.toml` and `studies/enter_validate/{study['slug']}/endpoints.toml` at commit `{v_commit[:10]}`.\n\n"
        f"## 9. Secondary endpoints\n\n"
        f"Diagnostic sensitivity, abstention behavior, coverage, selective risk, and provenance completeness metrics as declared in the pinned protocol.\n\n"
        f"## 10. Acceptance thresholds\n\n"
        f"Pinned threshold block from `enter-validate/registries/validation/thresholds.toml`:\n\n"
        f"```json\n{thr_json}\n```\n\n"
        f"## 11. Uncertainty estimation\n\n"
        f"Uncertainty intervals and zero-error-bound rules follow `enter-validate/registries/validation/thresholds.toml` (`confidence_level = 0.95`). Zero denominators remain explicitly missing (`MISSING_ZERO_DENOMINATOR`), never coerced to `0.0`.\n\n"
        f"## 12. Multiplicity policy\n\n"
        f"Confirmatory and exploratory multiplicity adjustments follow `enter-validate/registries/validation/multiplicity.toml` at commit `{v_commit[:10]}`.\n\n"
        f"## 13. Exclusion criteria\n\n"
        f"Declared in `enter-validate/registries/validation/exclusions.toml`; all exclusions must be logged in the execution witness and never silently dropped.\n\n"
        f"## 14. Negative controls\n\n"
        f"Mandatory negative controls (`VAL-10`) verify that null, mismatched, or unidentifiable inputs trigger abstention or rejection rather than false scientific acceptance.\n\n"
        f"## 15. Dataset independence\n\n"
        f"Evaluated under ENTER-VALIDATE's six-class dependence taxonomy (`VERIFIED_INDEPENDENT`, `KNOWN_OVERLAP`, `POSSIBLE_OVERLAP`, `UNKNOWN_DEPENDENCE`, `IDENTICAL_SOURCE`, `DERIVED_SOURCE`).\n\n"
        f"## 16. Execution profiles\n\n"
        f"Applicable profiles: `unit`, `contract`, `governance`, `smoke`, `reference`, `empirical`, `locked`, `reproduction`. Only `empirical`, `locked`, and `reproduction` count as empirical evidence (`VALDOC-INV-003`).\n\n"
        f"## 17. Validation results\n\n"
        f"**Not yet verified for `enter-genomics {snap['target']['version']}`.** No version-bound empirical execution bundle has been imported into this repository (`TARGET_REVISION_UNVERIFIED`).\n\n"
        f"## 18. V1–V5 outcomes\n\n"
        f"| Dimension | Outcome | Note |\n"
        f"|---|---|---|\n"
        f"| V1 (Computational correctness) | `NOT_STARTED` | Awaiting version-bound evidence import |\n"
        f"| V2 (Empirical reliability) | `NOT_STARTED` | Empirical runner preflight only (`BLOCKED_CAPABILITY`) |\n"
        f"| V3 (Statistical identification) | `NOT_STARTED` | Awaiting version-bound evidence import |\n"
        f"| V4 (External reproducibility) | `NOT_STARTED` | Independent reproduction not yet executed |\n"
        f"| V5 (Scientific governance) | `NOT_STARTED` | Awaiting version-bound target enforcement bundle |\n\n"
        f"## 19. Scientific claim verdicts\n\n"
        f"Current verdict: `NOT_EVALUATED` (or `EXPERIMENTAL_NON_PROMOTABLE` where targeting `ADR-005` quarantined experimental capabilities).\n\n"
        f"## 20. Negative and contradictory findings\n\n"
        f"No study-specific empirical failures have been executed yet; programme-level blockers (`NF-001`-`NF-004`) are tracked in [Negative Findings](../reports/negative-findings.md).\n\n"
        f"## 21. Limitations\n\n"
        f"Registration of `{sid}` establishes protocol intent only—not execution, empirical completion, causal identification, or clinical validity.\n\n"
        f"## 22. Reproduction instructions\n\n"
        f"Follow [Reproducibility Workflow B and C](../reproducibility.md) using pinned validator commit `{v_commit}` and an explicitly checked-out target commit of `cheungngo/enter-genomics`.\n\n"
        f"## 23. Evidence artifact references\n\n"
        f"- Pinned study manifest: `enter-validate@{v_commit[:10]}:{study['source_path']}`\n"
        f"- Snapshot lock: `registries/external_validation/snapshots.lock.json` (`{snap['snapshot_id']}`)\n\n"
        f"## 24. Outstanding obligations\n\n"
        f"1. Capture distinct, independently verified `target_commit` and `validator_commit` SHAs (`NF-001`).\n"
        f"2. Complete empirical execution beyond preflight artifacts (`NF-002`).\n"
        f"3. Verify public dataset checksums, execute registered comparators, and submit for independent reproduction (`VAL-16`).\n"
    )


def render_studies_index(snap: dict[str, Any]) -> str:
    rows = [
        f"| [{s['study_id']}]({s['study_id']}.md) | {s['title']} | `{s['target_capability']}` | `{s['priority']}` | `PREREGISTERED` | `NOT_VERIFIED` |"
        for s in snap["studies"]
    ]
    return (
        f"---\n"
        f"document_id: DOC-VAL-STUDY-000\n"
        f"title: Preregistered Validation Studies Catalogue\n"
        f"document_type: validation-index\n"
        f"component: ENTER-VALIDATE\n"
        f"scope: validation-studies\n"
        f"status: active\n"
        f"documentation_version: \"1.0\"\n"
        f"source_revision: \"{snap['validator']['commit']}\"\n"
        f"keywords:\n"
        f"  - validation\n"
        f"  - studies\n"
        f"  - EV-101\n"
        f"  - EV-404\n"
        f"related_documents:\n"
        f"  - docs/validation/index.md\n"
        f"  - docs/validation/studies/planned-studies.md\n"
        f"  - docs/validation/studies/meta-validation.md\n"
        f"---\n"
        f"# Preregistered Validation Studies Catalogue\n\n"
        f"> **Auto-generated from `registries/external_validation/snapshots.lock.json`.** Registration is distinct from execution and scientific acceptance (`VALDOC-INV-008`).\n\n"
        f"## Principal registered studies (20)\n\n"
        f"| Study ID | Title | Target capability | Priority | Registration | Execution status |\n"
        f"|---|---|---|---|---|---|\n"
        + "\n".join(rows)
        + "\n\n## Separate study programmes (never counted as principal studies)\n\n"
        f"- **Planned engine-specific expansion studies (`EV-501`-`EV-510`):** See [Planned Studies](planned-studies.md).\n"
        f"- **Meta-validation programme (`EV-700`, `EV-701`-`EV-708`):** See [Meta-Validation Studies](meta-validation.md). Meta-validation fixtures evaluate the validator itself and are never counted as empirical genomic datasets.\n"
    )


def render_engine_card(eng: dict[str, Any], snap: dict[str, Any]) -> str:
    name = eng["name"]
    info = ENGINE_DETAILS[name]
    active_links = ", ".join(f"[{s}](../studies/{s}.md)" for s in eng["active_registered_studies"]) or "None"
    planned_str = ", ".join(f"`{s}`" for s in eng["planned_studies"]) if eng["planned_studies"] else "None"
    scope_bullets = "\n".join(f"- {item}" for item in info["scope"])
    exp_notice = (
        "\n> **Experimental quarantine (`ADR-005`):** This engine is experimental and non-promotable. Mathematical reference agreement never removes quarantine automatically (`BAR_INCREMENT = 0`).\n"
        if eng["experimental"]
        else ""
    )
    return (
        f"---\n"
        f"document_id: {info['doc_id']}\n"
        f"title: \"{name} — Scientific Validation Card\"\n"
        f"document_type: validation-engine-card\n"
        f"component: \"{name}\"\n"
        f"scope: engine-validation\n"
        f"status: active\n"
        f"documentation_version: \"1.0\"\n"
        f"source_revision: \"{snap['validator']['commit']}\"\n"
        f"keywords:\n"
        f"  - validation\n"
        f"  - engine-card\n"
        f"  - \"{info['slug']}\"\n"
        f"related_documents:\n"
        f"  - docs/validation/engines/index.md\n"
        f"  - docs/validation/validation-status.md\n"
        f"---\n"
        f"# {name} — Scientific Validation Card\n\n"
        f"> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** Registered study coverage is not a pass matrix; blanket engine-level passes are prohibited (`VALDOC-INV-006`).\n"
        f"{exp_notice}\n"
        f"## Registration summary\n\n"
        f"| Property | Value |\n"
        f"|---|---|\n"
        f"| Engine ID | `{eng['engine_id']}` |\n"
        f"| Core engine | `{eng['core_engine']}` |\n"
        f"| Experimental (`ADR-005`) | `{eng['experimental']}` |\n"
        f"| Active registered studies | {active_links} |\n"
        f"| Planned studies | {planned_str} |\n"
        f"| Current status | {eng['scientific_status']} |\n"
        f"| Target revision verified | `false` (`TARGET_REVISION_UNVERIFIED`) |\n"
        f"| `BAR_INCREMENT` | `0` |\n\n"
        f"## Dimension vector (V1–V5)\n\n"
        f"| V1 | V2 | V3 | V4 | V5 |\n"
        f"|---|---|---|---|---|\n"
        f"| `NE` | `NE` | `NE` | `NE` | `NE` |\n\n"
        f"`NE` denotes no qualifying version-bound evidence imported for `enter-genomics {snap['target']['version']}`.\n\n"
        f"## Validation scope\n\n"
        f"{scope_bullets}\n\n"
        f"## Key interpretation boundary\n\n"
        f"> {info['boundary']}\n"
    )


def render_orchestration_card(snap: dict[str, Any]) -> str:
    return (
        f"---\n"
        f"document_id: DOC-VAL-ENG-010\n"
        f"title: \"ENTER-Genomics Orchestration — Scientific Validation Card\"\n"
        f"document_type: validation-engine-card\n"
        f"component: ENTER-Genomics\n"
        f"scope: orchestration-validation\n"
        f"status: active\n"
        f"documentation_version: \"1.0\"\n"
        f"source_revision: \"{snap['validator']['commit']}\"\n"
        f"keywords:\n"
        f"  - validation\n"
        f"  - orchestration\n"
        f"  - enter-genomics\n"
        f"related_documents:\n"
        f"  - docs/validation/engines/index.md\n"
        f"  - docs/validation/validation-status.md\n"
        f"---\n"
        f"# ENTER-Genomics Orchestration — Scientific Validation Card\n\n"
        f"> **Auto-generated from `registries/external_validation/snapshots.lock.json`.**\n\n"
        f"## Registration summary\n\n"
        f"| Property | Value |\n"
        f"|---|---|\n"
        f"| Component | `ENTER-Genomics` unified orchestration, Seven Ledgers (`L1`-`L7`), Platform Gates (`A`-`P`) |\n"
        f"| Integrated validation studies | [EV-401](../studies/EV-401.md), [EV-402](../studies/EV-402.md), [EV-403](../studies/EV-403.md), [EV-404](../studies/EV-404.md) |\n"
        f"| Current status | Evidence pending verification (`TARGET_REVISION_UNVERIFIED`) |\n"
        f"| `BAR_INCREMENT` | `0` |\n\n"
        f"## Dimension vector (V1–V5)\n\n"
        f"| V1 | V2 | V3 | V4 | V5 |\n"
        f"|---|---|---|---|---|\n"
        f"| `NE` | `NE` | `NE` | `NE` | `NE` |\n\n"
        f"## Validation scope\n\n"
        f"- Cross-engine orchestration, study manifest immutability, deterministic execution witnesses, and seven-ledger evidence governance.\n"
        f"- Enforcement of `GOV-001` through `GOV-036` under target integration (`G2`) and end-to-end target (`G3`) evidence classes—strictly distinct from `G0` validator self-tests.\n"
        f"- Preservation of `MISS != 0.0`, evidence independence (`N_analysis_methods != N_independent_datasets`), and `python -O` guard execution.\n\n"
        f"## Key interpretation boundary\n\n"
        f"> Passing orchestration software tests or synthetic end-to-end demonstrations (`synthetic_validation`) does not establish empirical scientific validation of any underlying statistical estimator or biological claim.\n"
    )


def render_engines_index(engines_cat: dict[str, Any], snap: dict[str, Any]) -> str:
    rows = []
    for eng in engines_cat["engines"]:
        slug = eng["validation_card_path"].split("/")[-1]
        active = ", ".join(eng["active_registered_studies"])
        planned = ", ".join(eng["planned_studies"]) or "—"
        rows.append(
            f"| [{eng['name']}]({slug}) | `{eng['engine_id']}` | `{active}` | `{planned}` | {eng['scientific_status']} |"
        )
    rows.append(
        "| [ENTER-Genomics orchestration](enter-genomics.md) | `ENG-ORCHESTRATION` | `EV-401, EV-402, EV-403, EV-404` | — | Evidence pending verification |"
    )
    return (
        f"---\n"
        f"document_id: DOC-VAL-ENG-000\n"
        f"title: Engine-Specific Validation Cards\n"
        f"document_type: validation-index\n"
        f"component: ENTER-Genomics\n"
        f"scope: engine-validation\n"
        f"status: active\n"
        f"documentation_version: \"1.0\"\n"
        f"source_revision: \"{snap['validator']['commit']}\"\n"
        f"keywords:\n"
        f"  - validation\n"
        f"  - engines\n"
        f"  - coverage\n"
        f"related_documents:\n"
        f"  - docs/validation/index.md\n"
        f"  - docs/validation/validation-status.md\n"
        f"---\n"
        f"# Engine-Specific Validation Cards\n\n"
        f"> **Auto-generated from `registries/external_validation/snapshots.lock.json` and `crosswalks.toml`.** This is a **registered coverage matrix, not a pass matrix**. Blanket engine-level passes are prohibited (`VALDOC-INV-006`).\n\n"
        f"| Engine | ID | Active registered studies | Planned studies | Scientific status |\n"
        f"|---|---|---|---|---|\n"
        + "\n".join(rows)
        + f"\n\n## Workspace packages outside current ENTER-VALIDATE 2.0 coverage\n\n"
        f"`ENTER-Cell` (`packages/enter-cell`, `0.1.0`) and `ENTER-Spatial` (`packages/enter-spatial`, `0.1.0`) were introduced in `enter-genomics 0.4.0` and do not yet have registered study coverage in `enter-validate@{snap['validator']['commit'][:10]}`. They are tracked as open validation obligations (`NF-004`).\n"
    )


def main() -> int:
    snap = load_json(REG_DIR / "snapshots.lock.json")
    engines_cat = load_json(CATALOG_DIR / "validation-engines.json")

    (VAL_DOCS_DIR / "studies").mkdir(parents=True, exist_ok=True)
    (VAL_DOCS_DIR / "engines").mkdir(parents=True, exist_ok=True)

    (VAL_DOCS_DIR / "validation-status.md").write_text(render_dashboard(snap, engines_cat), encoding="utf-8")

    study_to_engines: dict[str, list[str]] = {}
    for eng in engines_cat["engines"]:
        for sid in eng["active_registered_studies"]:
            study_to_engines.setdefault(sid, []).append(eng["name"])

    (VAL_DOCS_DIR / "studies" / "index.md").write_text(render_studies_index(snap), encoding="utf-8")
    for idx, study in enumerate(snap["studies"], start=1):
        sid = study["study_id"]
        text = render_study_page(study, snap, idx, study_to_engines.get(sid, []))
        (VAL_DOCS_DIR / "studies" / f"{sid}.md").write_text(text, encoding="utf-8")

    (VAL_DOCS_DIR / "engines" / "index.md").write_text(render_engines_index(engines_cat, snap), encoding="utf-8")
    for eng in engines_cat["engines"]:
        slug = eng["validation_card_path"].split("/")[-1]
        (VAL_DOCS_DIR / "engines" / slug).write_text(render_engine_card(eng, snap), encoding="utf-8")
    (VAL_DOCS_DIR / "engines" / "enter-genomics.md").write_text(render_orchestration_card(snap), encoding="utf-8")

    print("generate_markdown: OK (dashboard, 20 study pages, studies index, 10 engine cards, engines index written).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
