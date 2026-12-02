# ORBIT Phase 2 — AI Clinical Intelligence Architecture

```
                                  ORBIT AI PIPELINE
                                  
+-----------------------------------------------------------------------------------+
| 1. RAW CLINICAL NARRATIVES (Synthetic EHRs, Imaging Reports, Operative Notes)     |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
| 2. MEDICAL NLP ENGINE (`backend/app/ai/nlp/`)                                     |
|    • Entity Extraction (Organs, Findings, Procedures, Lab tests, Modalities)      |
|    • Terminology Normalization (Synonym canonical mapping to RIGHT_KIDNEY, etc.)  |
|    • Negation & Uncertainty Detector ("not visualized" != anatomical absence)     |
|    • Temporal Anchoring (Explicit dates & relative post-op references)            |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
| 3. TEMPORAL REASONING & TIMELINE BUILDER (`backend/app/ai/timeline/`)             |
|    • Multi-Hospital Chronological Event Ordering                                  |
|    • Organ State Transition Detection (PRESENT -> PRESENT, PRESENT -> ABSENT)     |
|    • Cross-Hospital Old vs. New Comparison Matrix                                 |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
| 4. EVIDENCE CORRELATION & GAP DETECTION (`backend/app/ai/evidence/`)              |
|    • Multi-modal Correlator (Linking CPT Procedures, Scans, and Signed Consents)   |
|    • Evidence Gap Detector (Unexplained organ absence without surgical codes)     |
|    • Causal Node-Edge Evidence Graph Generator (React Flow Schema)                |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
| 5. DETERMINISTIC CLINICAL RULES ENGINE (`backend/app/ai/rules/`)                  |
|    • Rules 1–5: Absence procedure verification, non-visualization safety,         |
|      cross-hospital contradiction alerts, and surgical consent validation         |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
| 6. MACHINE LEARNING ANOMALY DETECTION (`backend/app/ai/anomaly/`)                 |
|    • Feature Vectorization (10-dimensional tabular representation)                |
|    • Ensemble Model: Isolation Forest (50%) + LOF (30%) + One-Class SVM (20%)     |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
| 7. HYBRID DECISION FUSION & TRANSPARENT RISK SCORING                              |
|    • 0–100 Itemized Risk Matrix with explainable factor breakdown chips           |
|    • Grounded Clinical Copilot with clickable citation tracking                   |
+-----------------------------------------------------------------------------------+
                                         │
                                         ▼
+-----------------------------------------------------------------------------------+
| 8. HUMAN-IN-THE-LOOP REGULATORY AUDIT & WORKFLOW                                  |
|    • Decision actions: REQUEST_EVIDENCE, UNDER_REVIEW, ESCALATE, CLOSE_CASE       |
|    • Append-only immutable audit trail logging                                    |
+-----------------------------------------------------------------------------------+
```
