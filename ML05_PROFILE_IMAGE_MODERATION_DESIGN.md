# ML05 Design: ProfileImageModeration

**Status:** `propuesto` (Design Phase)
**Author:** Byron (ML Responsible)
**Date:** 2026-12-14
**Dependencies:** ML04 (closed), D08 (contract), Azure subscription

---

## 1. Responsibility & Scope

### 1.1 Module Responsibility

The `ProfileImageModeration` module (ML05) is responsible for **automated moderation of user profile images** uploaded to the Rutitas platform. It determines whether an image is acceptable for use as a profile picture based on safety and policy guidelines.

### 1.2 Scope

| In Scope | Out of Scope |
|----------|--------------|
| Profile image safety classification | General content moderation (text, video) |
| Real-time & batch inference | Model training / fine-tuning |
| Azure AI Content Safety integration | Custom model training |
| Policy decision: APPROVED / REJECTED / REVIEW | Manual review workflows |
| Audit trail & logging | Human review UI |

### 1.3 Boundaries

| Boundary | Decision |
|----------|----------|
| **Owner** | ML Team (Byron) |
| **Consumer** | Backend (API), Mobile (display) |
| **Data** | User-uploaded profile images only |
| **Provider** | Azure AI Content Safety (proposed) |
| **Budget** | $0 MXN (Azure for Students / free tier) |

> **IMPORTANTE -- Estado del documento:**

> - Este documento es **exclusivamente una propuesta de diseno** (`propuesto`).
> - **No existe implementacion de ML05** (codigo, modelo, pipeline, API, CLI, tests).
> - **No existe integracion con Backend ni Android** (contrato D08 pendiente).
> - **No existen recursos Azure desplegados** ni servicio operativo.
> - Su implementacion depende de las aprobaciones y decisiones pendientes (Seccion 13).
> - No presenta el diseno como aprobado ni comprometido.

---

## 2. Moderation Categories

Based on Azure AI Content Safety categories:

| Category | Severity Levels | Description |
|----------|-----------------|-------------|
| **Hate** | 0 (Safe) – 6 (Severe) | Hate speech, extremist symbols |
| **Sexual** | 0 (Safe) – 4 (Severe) | Nudity, sexual acts, suggestive |
| **Violence** | 0 (Safe) – 6 (Severe) | Gore, weapons, self-harm |
| **Self-Harm** | 0 (Safe) – 4 (Severe) | Suicide, cutting, eating disorders |

**Note:** Categories align with Azure AI Content Safety API response format.

---

## 3. Severity Levels & Decision Mapping

| Azure Severity | Internal Level | Action | Backend Response |
|----------------|----------------|--------|------------------|
| 0 (Safe) | **APPROVED** | Auto-approve | `{"status": "APPROVED", "categories": {...}}` |
| 1–2 (Low) | **REVIEW** | Flag for human review | `{"status": "REVIEW", "categories": {...}, "reasons": [...]}` |
| 3–4 (Medium) | **REJECTED** | Auto-reject | `{"status": "REJECTED", "categories": {...}, "reasons": [...]}` |
| 5–6 (High) | **REJECTED** | Auto-reject + alert | `{"status": "REJECTED", "categories": {...}, "alert": true}` |

**Policy:** Conservative by default. Any severity ≥ 1 triggers REVIEW. Only severity 0 = APPROVED.

---

## 4. API Contract (ML05 ↔ Backend)

### 4.1 Request (Backend → ML05)

```http
POST /api/v1/ml/moderate/profile-image
Content-Type: multipart/form-data

{
  "image": <binary>,           // Required: JPEG/PNG, max 10MB
  "user_id": "usr_123",        // Required: for audit trail
  "request_id": "req_abc123"   // Optional: idempotency key
}
```

### 4.2 Response (ML05 → Backend)

```json
{
  "request_id": "req_abc123",
  "status": "APPROVED" | "REJECTED" | "REVIEW",
  "categories": {
    "hate": 0,
    "sexual": 1,
    "violence": 0,
    "selfHarm": 0
  },
  "severity": {
    "hate": 0,
    "sexual": 1,
    "violence": 0,
    "selfHarm": 0
  },
  "decision": "REVIEW",
  "reasons": ["sexual: severity 1 (low)"],
  "processed_at": "2026-12-14T10:30:00Z",
  "model_version": "azure-content-safety-v1",
  "trace_id": "trace_xyz789"
}
```

### 4.3 Error Responses

| HTTP | Code | Description |
|------|------|-------------|
| 400 | `INVALID_IMAGE` | Invalid format, corrupt, >10MB |
| 413 | `PAYLOAD_TOO_LARGE` | Image > 10MB |
| 415 | `UNSUPPORTED_MEDIA` | Not JPEG/PNG/WebP |
| 429 | `RATE_LIMITED` | Rate limit exceeded |
| 500 | `PROVIDER_ERROR` | Azure AI Content Safety unavailable |
| 503 | `SERVICE_UNAVAILABLE` | ML05 degraded/maintenance |
| 504 | `PROVIDER_TIMEOUT` | Azure timeout (>30s) |

---

## 5. Azure AI Content Safety Integration

### 5.1 Provider Configuration

```yaml
provider:
  name: "azure-ai-content-safety"
  endpoint: "https://<resource>.cognitiveservices.azure.com/"
  api_version: "2024-09-01"
  credentials:
    type: "managed_identity"  # or api_key
```

### 5.2 Request to Azure

```http
POST /content/safety/image:analyze
Content-Type: application/json

{
  "image": { "content": "<base64>" },
  "categories": ["Hate", "Sexual", "Violence", "SelfHarm"],
  "outputType": "FourSeverityLevels"
}
```

### 5.3 Response Mapping

| Azure Response | ML05 Internal |
|----------------|---------------|
| `categories[].severity` (0-6) | Direct mapping |
| `blocklists` matches | Additional REJECT signal |
| `metadata` | Passed through for audit |

---

## 6. Error Handling & Availability

### 6.1 Failure Modes

| Scenario | ML05 Behavior | Backend Fallback |
|----------|---------------|------------------|
| Azure timeout (>30s) | Return `REVIEW`, log timeout | Proceed with REVIEW status |
| Azure 5xx / network error | Return `REVIEW`, log error | Proceed with REVIEW |
| Azure 429 (rate limit) | Return `REVIEW`, exponential backoff | Queue for retry |
| Azure 401/403 (auth) | Return `REVIEW`, alert oncall | Manual review required |
| Invalid image format | Return 400 `INVALID_IMAGE` | N/A (client fix) |

### 6.2 Availability Targets

| Metric | Target |
|--------|--------|
| Latency (p95) | < 2s (incl. Azure call) |
| Availability | 99.9% (Azure SLA) |
| Timeout | 30s hard limit |

---

## 7. Privacy & Data Protection

| Requirement | Implementation |
|-------------|----------------|
| **No persistence** | Images NOT stored; processed in-memory only |
| **PII handling** | `user_id` logged for audit only; image bytes discarded after processing |
| **Retention** | Request/response logs: 30 days; images: 0 days |
| **Encryption** | TLS 1.3 in transit; Azure managed encryption at rest |
| **Access control** | Managed Identity; least privilege (ContentSafetyReader) |

### Data Flow

```text
Mobile → Backend → ML05 → Azure AI Content Safety → ML05 → Backend → Mobile
                     ↑                                    ↑
               In-memory only                        Decision only
               (discarded after)                       (logged)
```

---

## 8. Security & Credentials

| Aspect | Implementation |
|--------|----------------|
| **Authentication** | Azure Managed Identity (no API keys in code) |
| **Authorization** | RBAC: `Cognitive Services Content Safety Reader` |
| **Network** | Private endpoint / VNet injection (recommended) |
| **Secrets** | Zero secrets in repo; Key Vault for any config |
| **Audit** | All requests logged with `trace_id`, `user_id`, `decision` |

---

## 9. Retention & Disposal

| Data Type | Retention | Disposal |
|-----------|-----------|----------|
| Request/Response logs | 30 days | Auto-purge |
| Image bytes | 0 days (in-memory only) | Immediate GC |
| Audit trail (decision only) | 1 year | Anonymize user_id |
| Metrics/aggregates | Indefinite | Aggregated only |

---

## 10. Testing Strategy

### 10.1 Test Categories

| Test Type | Coverage | Tools |
|-----------|----------|-------|
| Unit | Policy mapping, error mapping | pytest |
| Integration | Azure mock (WireMock) | pytest + responses |
| Contract | Schema validation | schemathesis |
| Load | 100 RPS sustained | locust/k6 |
| Chaos | Azure failures, timeouts | chaos-mesh |

### 10.2 Test Images (Non-sensitive)

| Category | Source | Purpose |
|----------|--------|---------|
| Safe | Generated (solid colors) | Baseline APPROVED |
| Sexual (low) | Cartoons/sketches | REVIEW mapping |
| Violence (low) | Cartoons/sketches | REVIEW mapping |
| Hate symbols | Synthetic SVGs | REJECTED mapping |
| Corrupt/JPEG | Malformed bytes | Error handling |

**No real sensitive images in repo or CI.**

---

## 11. Monitoring & Alerts

| Metric | Alert Threshold | Action |
|--------|-----------------|--------|
| Error rate | > 1% in 5m | Page oncall |
| Latency p95 | > 5s | Investigate |
| Azure latency p95 | > 10s | Check Azure status |
| REVIEW rate | > 20% | Review policy |
| REJECTED rate | > 5% | Audit sample |

### Dashboards

- **Grafana**: ML05 latency, error rate, decision distribution
- **Azure Monitor**: Content Safety API latency, errors, quota

---

## 12. Deployment & Operations

### 12.1 Deployment

| Environment | Method | Config |
|-------------|--------|--------|
| Dev | `az containerapp up` | `.azureml/dev.env` |
| Staging | GitHub Actions | `.azureml/staging.env` |
| Prod | Manual approval | `.azureml/prod.env` |

### 12.2 Rollback

```bash
# Quick rollback (container)
az containerapp update -n ml05-inference -g rg-ml --image <prev-tag>
```

---

## 13. Open Questions / Decisions Needed

| # | Question | Decision Required From |
|---|----------|------------------------|
| 1 | Confirm Azure AI Content Safety as provider | ML Lead + Architecture |
| 2 | Approve budget (Azure Content Safety pricing) | Tech Lead + Finance |
| 3 | Define REVIEW escalation SLA | Product + Backend |
| 4 | Approve image retention (0 days) | Legal/Privacy |
| 5 | Approve REVIEW escalation SLA | Product + Backend |
| 6 | Confirm Azure region (westus/westus2) | Architecture |

---

## 14. Appendix: Azure AI Content Safety Pricing (Reference)

| Tier | Price (USD) | Images/Month |
|------|-------------|--------------|
| Free (F0) | $0 | 1,000 |
| Standard (S1) | ~$1.50/1k | 100k+ |

> **Note:** Azure for Students provides $100 credit. At S1 pricing, ~66k images/month within budget.

---

## 15. Appendix: Content Safety Response Example

```json
{
  "categoriesAnalysis": [
    {"category": "Hate", "severity": 0},
    {"category": "Sexual", "severity": 1},
    {"category": "Violence", "severity": 0},
    {"category": "SelfHarm", "severity": 0}
  ],
  "blocklistsMatch": []
}
```

---

*Document Status: `propuesto` — Pending review by ML Lead, Architecture, Security, Product, Legal*
 
 
