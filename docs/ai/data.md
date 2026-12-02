# ORBIT Phase 2 — Synthetic AI Benchmark Dataset

## 1. Overview
To ensure reproducible, leak-free evaluation without real patient health data, ORBIT generates a deterministic **500-case synthetic clinical dataset** partitioned into **400 training samples** and **100 held-out test samples**.

## 2. Category Distribution
| Category | Samples (Total) | Percentage | Ground Truth Label | Description |
| :--- | :--- | :--- | :--- | :--- |
| **NORMAL** | 250 | 50% | `is_anomaly = False` | Consistent bilateral organ presence across 3–8 longitudinal encounters. |
| **LEGITIMATE_CHANGE** | 100 | 20% | `is_anomaly = False` | Documented surgical excision (e.g. Radical Nephrectomy CPT 50220) with signed consent. |
| **UNEXPLAINED_CHANGE** | 75 | 15% | `is_anomaly = True` | Organ status changes from PRESENT to ABSENT without surgical procedure or consent. |
| **CONFLICT** | 45 | 9% | `is_anomaly = True` | Cross-hospital state contradictions between simultaneous scans. |
| **MISSING_RECORD** | 30 | 6% | `is_anomaly = True` | Long temporal gaps with missing operative reports. |

## 3. Train/Test Partitioning
- **Training Set (400 cases)**: Used to fit Isolation Forest, LOF, and One-Class SVM.
- **Held-Out Test Set (100 cases)**: Strictly evaluated for precision, recall, F1, FPR, and confusion matrix.
