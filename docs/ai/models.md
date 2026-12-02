# ORBIT Phase 2 — AI Models & Algorithms Specification

## 1. Medical NLP & Negation Engine
- **Entity Extraction**: Multi-class regex and lexical parsing extracting organs, procedures, diagnoses, medications, lab tests, and imaging modalities.
- **Terminology Normalizer**: Maps syntactic variations (`"R renal structure"`, `"right kidney"`, `"non-visualization of right kidney"`) to canonical concepts (`RIGHT_KIDNEY`, `LEFT_KIDNEY`, `LIVER`, `HEART`, `RIGHT_LUNG`, `LEFT_LUNG`, `PANCREAS`).
- **Negation & Uncertainty**: Distinguishes:
  - Definitive presence (`PRESENT`)
  - Definitive absence (`ABSENT`)
  - Non-visualization / sub-optimal scans (`UNCERTAIN` — not treated as anatomical absence)
  - Ruled out pathology (`NO_ABNORMALITY` — organ remains present)
  - Historical context (`HISTORICAL`)

## 2. Machine Learning Anomaly Ensemble
- **Feature Vector (10 Dimensions)**:
  1. `organ_status_change`
  2. `procedure_present`
  3. `consent_present`
  4. `supporting_evidence_count`
  5. `timeline_gap_days` (normalized)
  6. `conflicting_records_count`
  7. `cross_hospital_conflicts`
  8. `record_edit_count`
  9. `data_completeness`
  10. `semantic_conflict_score`
- **Models**:
  - **Isolation Forest**: Tree-based isolation score (`n_estimators=100`, `contamination=0.1`).
  - **Local Outlier Factor (LOF)**: Density-based local outlier detection (`n_neighbors=20`).
  - **One-Class SVM**: Hyperplane boundary anomaly detection (`nu=0.1`, `kernel="rbf"`).
  - **Ensemble Composite**: `0.50 * IF + 0.30 * LOF + 0.20 * SVM`.

## 3. Explainable Risk Scoring Engine
- **Itemized Factor Matrix**:
  - Organ status transition: `+30`
  - Missing expected procedure: `+25`
  - Evidence gap: `+20`
  - Cross-hospital conflict: `+10`
  - Temporal inconsistency: `+10`
  - ML anomaly signal: `+5`
- **Categorization**:
  - `0 – 24`: `NORMAL` (🟢)
  - `25 – 59`: `REVIEW_REQUIRED` (🟡)
  - `60 – 100`: `HIGH_RISK_ANOMALY` (🔴)
