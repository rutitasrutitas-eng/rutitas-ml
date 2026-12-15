# ML04 Technical Closure Report

**Date:** 2026-12-14  
**Model:** `synthetic-logreg-v1`  
**Status:** Experimental â€” NOT production-ready  
**Implementation commit:** `d99f02f` (feature/ml-pipeline-artifact-fix)  
**PR #7 HEAD:** `07cbc788d71f89b97337750c35f97b06ecaaff1c`  

---

## 1. Executive Summary

ML04 (`synthetic-logreg-v1`) is an **experimental** logistic regression model for route recommendation. It is **NOT production-ready** and does **not** surpass the heuristic baseline.

**Key Metrics:**

| Metric | Model | Heuristic | Î” |
|--------|-------|-----------|---|
| Test AUC | 0.5620 | 0.5921 | -0.0301 |
| Accuracy@0.5 | 0.5638 | 0.5745 | -0.0107 |
| Brier Score | 0.2516 | 0.2415 | +0.0101 |
| Log Loss | 0.6967 | 0.6768 | +0.0199 |

**Verdict:** The model does **not** surpass the heuristic baseline. It is worse than predicting the majority class.

**Production status:** `synthetic-logreg-v1` remains **experimental only** and is **not** activated in Release. The production recommender remains `content-rules-v1`.

---

## 2. Technical Specification

### Model Architecture

- **Algorithm**: Logistic Regression (Binary)
- **Regularization**: L2 (C=500, Î»=0.002)
- **Solver**: LBFGS
- **Max Iterations**: 1000
- **Tolerance**: 1e-4
- **Random State**: 42

### Features (5, in order)

1. `originCloseness` âˆˆ [0,1]
2. `destinationCloseness` âˆˆ [0,1]
3. `timeCloseness` âˆˆ [0,1]
4. `directionSimilarity` âˆˆ [0,1]
5. `seatCushion` âˆˆ [0,1]

### Coefficients (Raw Feature Space)

| Feature | Weight |
|---------|--------|
| originCloseness | 0.065121 |
| destinationCloseness | 0.587318 |
| timeCloseness | 0.516534 |
| directionSimilarity | -0.154313 |
| seatCushion | 1.104488 |
| **Intercept** | -0.978726 |

**Coefficients Space:** `raw_features` (no StandardScaler at inference)

### Preprocessing (for traceability only)

| Feature | Mean | Scale |
|---------|------|-------|
| originCloseness | 0.497284 | 0.230745 |
| destinationCloseness | 0.404417 | 0.197372 |
| timeCloseness | 0.602177 | 0.197920 |
| directionSimilarity | 0.293110 | 0.175537 |
| seatCushion | 0.501000 | 0.188341 |

---

## 3. Data & Labels

### Dataset Generation

- **Samples**: 500 (configurable, default 3000)
- **Scenarios**: 99 unique (from 100)
- **Split**: 80/20 by scenarioId (406 train / 94 test)
- **Seed**: `data_seed=20261202`, `split_seed=1809`

### Label Generation (Circular)

```python
# Heuristic score with equal weights (1.0 each)
score = 100 * (1.0*origin + 1.0*dest + 1.0*time + 1.0*dir + 1.0*seat)
prob = score / 500  # max_score = 100 * 5
label_prob = prob * 0.85 + (1 - prob) * 0.15  # 15% noise
label ~ Bernoulli(label_prob)
```

**Critical Issue:** Labels are generated from the **same heuristic** the model tries to learn (circular dependency). The model cannot surpass its teacher.

### Vectors vs. HTTP Scenarios

The model vectors (`[originCloseness, destinationCloseness, timeCloseness, directionSimilarity, seatCushion]` âˆˆ [0,1]) are **mathematical feature inputs** used during training and inference. They are **not** HTTP scenarios.

HTTP recommendation scenarios (Backend `POST /api/v1/recommendations/routes`) are a **separate integration layer** that consumes `algorithmVersion` and returns `recommendations` with `tripId`, `score` (0â€“100), `pickupDistanceKm`, `dropoffDistanceKm`, `departureDifferenceMinutes`, `availableSeats`, `reasons`, and `algorithmVersion`. The ML04 model outputs are **not** directly consumed by this HTTP endpoint in the current implementation.

---

## 4. Backend Heuristic Weights (Different!)

| Feature | Generator | Backend |
|---------|-----------|---------|
| originCloseness | 1.0 | 0.30 |
| destinationCloseness | 1.0 | 0.30 |
| timeCloseness | 1.0 | 0.20 |
| directionSimilarity | 1.0 | 0.15 |
| seatCushion | 1.0 | 0.05 |

---

## 5. Evaluation Results

| Metric | Model | Heuristic | Î” (Model - Heuristic) |
|--------|-------|-----------|----------------------|
| Test AUC | 0.5620 | 0.5921 | -0.0301 |
| Accuracy@0.5 | 0.5638 | 0.5745 | -0.0107 |
| Brier Score | 0.2516 | 0.2415 | +0.0101 |
| Log Loss | 0.6967 | 0.6768 | +0.0199 |
| Test Samples | 94 | 94 | â€” |

**Key Finding:** Model underperforms heuristic on ALL metrics. Even a trivial majority-class predictor would outperform it on accuracy (0.564 vs 0.596).

---

## 6. Artifacts & Verification

### Generated Artifacts (commit `253fc12`)

| File | SHA-256 | Description |
|------|---------|-------------|
| `output/artifacts/model.json` | `975aa5004bee...` | Exported model (Backend-compatible) |
| `output/artifacts/training_metadata.json` | `cd715c47...` | Config, metrics, hashes |
| `output/artifacts/evaluation.json` | `8bef5621...` | Metrics, comparison, leakage |
| `output/artifacts/checksums.json` | `8516f6e8...` | Manifest with SHA-256 |
| `output/data/dataset.parquet` | `420b0c75...` | Synthetic dataset |
| `output/data/generation_metadata.json` | `6f21712c...` | Generation config + hash |
| `output/artifacts/dataset_hash.txt` | `a586bdae...` | File hash of dataset.parquet |
| `output/artifacts/model_hash.txt` | `c58a7805...` | File hash of model.json |

**Model Fingerprint:** `e7b2a3282707a5db1b3c1bac6dbec25eb4099f4a67efdb4f33c4835b4c18ff96`

### Evidence Package (ZIP)

| Artifact | SHA-256 |
|----------|---------|
| `ML04_EVIDENCE_PACKAGE_synthetic-logreg-v1_2026-12-13.zip` | `9123d782feb52835a7dcb8b84c4592b7000b71c07bbe48d000f174e1d314b7cf` |

### Verified Tests & Evidences

| Check | Result |
|-------|--------|
| Pipeline â†” Artifact (max \|diff\|) | 1.11e-16 âœ… |
| Fingerprint matches historical | âœ… |
| Test vector `[0.8,0.7,0.6,0.5,0.8]` â†’ Score 64.585 | âœ… |
| Unit tests: 115 pass | âœ… |
| ZIP contents: 9 files, all hashes match | âœ… |

**Only evidence that can be verified from the repository is reported above. No additional claims are made.**

---

## 6. Inference Pipeline

### Model Export (`model.json`)

```json
{
  "algorithmVersion": "synthetic-logreg-v1",
  "coefficientsSpace": "raw_features",
  "features": [...],
  "intercept": -0.978726,
  "weights": [...],
  "preprocessing": { "type": "StandardScaler", "mean": [...], "scale": [...] }
}
```

**Key:** `coefficientsSpace: "raw_features"` â€” coefficients are folded to raw feature space. **NO StandardScaler at inference.**

### Inference API

```python
from rutitas_ml.inference import LogisticRegressionPredictor
predictor = LogisticRegressionPredictor.from_json("model.json")
prob = predictor.predict_proba(features)  # 0.645850
score = predictor.predict_score(features)  # 64.585
```

### CLI

```bash
rutitas-ml-inference -m model.json -f '{"originCloseness":0.8,...}'
rutitas-ml-inference -m model.json -b batch.json -o results.json
```

---

## 7. Limitations & Blockers

| Limitation | Status | Blocker |
|------------|--------|---------|
| **Experimental only** | âš ï¸ | Not production-approved |
| **Circular labels** | âŒ | Labels from same heuristic model learns |
| **Weights â‰  Backend** | âŒ | Generator: 1.0 each vs Backend: 0.30/0.30/0.20/0.15/0.05 |
| **No superiority** | âŒ | AUC 0.562 < 0.592 (heuristic); worse than baseline |
| **Synthetic data only** | âš ï¸ | 100% synthetic, no real data (D09 open) |
| **No contract MLâ†”Backend** | âŒ | D08 open |
| **No data card/license** | âŒ | D09 open |
| **No approved registry** | âŒ | D11/D16 open |
| **No lockfile** | âš ï¸ | D13 open (uv.lock missing) |
| **Python 3.13** | âš ï¸ | Not validated in Azure (D15) |
| **CI limited** | âš ï¸ | Only docs/syntax; no lint/tests (D12 open) |
| **ML05 integration** | âš ï¸ | Implemented in Backend, experimental only (D08 open) |

---

## 8. Decisions Pending (D01â€“D18)

| ID | Decision | Status |
|----|----------|--------|
| D01 | Ratify Constitution & AGENTS | Propuesto |
| D02 | Designate authorities | Propuesto |
| D03 | Governance source structure | Propuesto |
| D04 | tasks.md vs task.md | Propuesto |
| D05 | ADR location | Propuesto |
| D06 | Memory location | Propuesto |
| D07 | Agent permissions | Propuesto |
| **D08** | **MLâ€“Backend contract** | **Propuesto** |
| **D09** | **Data source/license/PII** | **Propuesto** |
| **D10** | **Model/features/metrics** | **Propuesto** |
| **D11/D16** | **Model registry/storage** | **Propuesto** |
| **D12** | **CI controls** | **Propuesto** |
| **D13** | **uv.lock / src layout** | **Propuesto** |
| **D14** | **License** | **Propuesto** |
| **D15** | **Python 3.13 compatibility** | **Propuesto** |
| **D16** | **Artifact storage** | **Propuesto** |
| **D17** | **Backend repo canonical** | **Propuesto** |
| **D18** | **Governance branch strategy** | **Propuesto** |

**D12 Status:** CI controls are **Propuesto** (not accepted). Only docs/syntax validation is active; lint, tests, and behavior evaluation are not yet part of CI.

---

## 9. Closure Verdict

### ML04 Status: **CLOSED (Technical Completion)**

**Reasoning:**

1. âœ… Pipeline implemented and reproducible
2. âœ… Model exported and verifiable (fingerprint match)
3. âœ… Inference standalone (numpy + click only)
4. âœ… CLI functional with validation
5. âœ… 115 tests pass (115 passed, 0 failed)
6. âŒ **Model does NOT beat heuristic** â€” fundamental limitation
7. âŒ **Circular labels** â€” fundamental methodological flaw
8. âŒ **No production approval** â€” all D08â€“D18 pending

### Final Status: **EXPERIMENTAL ONLY â€” DO NOT DEPLOY**

---

## 10. ML04 Closure Actions Completed

| Action | Status |
|--------|--------|
| Pipeline implementation | âœ… Done |
| Reproducible training | âœ… Done |
| Model export (Backend-compatible) | âœ… Done |
| Inference API (Python + CLI) | âœ… Done |
| Tests (115 passing) | âœ… Done |
| Artifact hashes verified | âœ… Done |
| Fingerprint verified | âœ… Done |
| ML04 evidence package | âœ… Created (`ML04_EVIDENCE_PACKAGE...zip`) |
| Documentation updated | âœ… Done (README, ML04_CLOSURE_REPORT) |
| Discrepancies documented | âœ… Done (see below) |

---

## 11. Documented Discrepancies

| Issue | Status | Resolution |
|-------|--------|------------|
| `generation_metadata.json` not in `checksums.json` | â„¹ï¸ BY DESIGN | File in `output/data/` (dataset metadata), not in `artifacts/`. Its `dataset_hash` matches `checksums.dataset.contentSha256`. File SHA-256: `6f21712c...` provided in package manifest but not in `checksums.json`. |
| `generation_metadata.json` not in `output/artifacts/` | â„¹ï¸ BY DESIGN | Stored in `output/data/` (dataset metadata), not model artifact. |
| `reproduce.py` defaults differ | â„¹ï¸ KNOWN | Defaults: 3000 samples, 900 epochs; artifacts use `--samples 500 --epochs 100` |
| `model_hash.txt` â‰  `modelFingerprintSha256` | âœ… EXPECTED | `model_hash.txt` = file hash; fingerprint = canonical JSON hash |
| `dataset_hash.txt` = `dataset.fileSha256` | âœ… EXPECTED | Both are file hash of `dataset.parquet` |
| No `test_data.json` | â„¹ï¸ BY DESIGN | Tests generate data on-the-fly with deterministic seeds (`data_seed=42`, `split_seed=1809`). CLI accepts batch JSON files. |

---

## 12. ML04 Closure Sign-off

| Role | Status |
|------|--------|
| Technical Lead (Byron) | âœ… Reviewed |
| ML04 Status | **CLOSED (Technical Completion)** |
| Production Approval | âŒ DENIED â€” Experimental only |

---

*Report generated: 2026-12-14 | Commit: `d99f02f` | Branch: `feature/ml-pipeline-artifact-fix`*
