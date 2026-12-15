# ML05 Design: Profile Image Moderation

**Status:** `implementado (laboratorio, Testing Ãºnicamente)`  
**Author:** Byron (ML Responsible)  
**Date:** 2026-12-14  
**Dependencies:** ML04 (closed, experimental), D08 (contract, pending)  
**Backend commit:** `4a59f4fae07bdc6abe5d17a1f954509deddc864a`  
**Backend branch:** `codex/backend-m05-reschedule`  

---

## 1. Responsibility & Scope

### 1.1 Module Responsibility

The `ProfileImageModeration` module (ML05) is responsible for **automated moderation of user profile images** uploaded to the Rutitas platform. It determines whether an image is acceptable for use as a profile picture based on safety and policy guidelines.

### 1.2 Scope

| In Scope | Out of Scope |
|----------|--------------|
| Profile image safety classification | General content moderation (text, video) |
| Real-time & batch inference | Model training / fine-tuning |
| Synthetic mock provider validation | Custom model training |
| Policy decision: APPROVED / REJECTED / REVIEW | Manual review workflows |
| Audit trail & logging | Human review UI |

### 1.3 Boundaries

| Boundary | Decision |
|----------|----------|
| **Owner** | ML Team (Byron) |
| **Consumer** | Backend (API), Mobile (display) |
| **Data** | User-uploaded profile images only |
| **Provider** | Mock (synthetic), NOT Azure |
| **Budget** | $0 MXN (no external services) |

> **IMPORTANTE -- Estado del documento:**
>
> - Este documento **NO es exclusivamente una propuesta de diseÃ±o**. ML05 tiene una **implementaciÃ³n real** en el Backend.
> - **Existe implementaciÃ³n de ML05** (cÃ³digo, pruebas, laboratorio Testing).
> - **Existe integraciÃ³n con Backend** (contrato D08 implementado en cÃ³digo).
> - **No existen recursos Azure desplegados** ni servicio operativo en producciÃ³n.
> - **Azure Content Safety NO estÃ¡ activado ni aprobado para producciÃ³n.**
> - La implementaciÃ³n actual usa un proveedor **mock/sintÃ©tico** exclusivamente en entorno `Testing`.
> - La persistencia fÃ­sica con MongoDB sigue **pendiente de validaciÃ³n real**.

---

## 2. Moderation Categories

| Category | Severity Levels | Description |
|----------|-----------------|-------------|
| **Hate** | 0 (Safe) â€“ 6 (Severe) | Hate speech, extremist symbols |
| **Sexual** | 0 (Safe) â€“ 4 (Severe) | Nudity, sexual acts, suggestive |
| **Violence** | 0 (Safe) â€“ 6 (Severe) | Gore, weapons, self-harm |
| **Self-Harm** | 0 (Safe) â€“ 4 (Severe) | Suicide, cutting, eating disorders |

---

## 3. Severity Levels & Decision Mapping

| Severity | Internal Level | Action | Backend Response |
|----------|----------------|--------|------------------|
| 0 (Safe) | **APPROVED** | Auto-approve | `{"status": "APPROVED", ...}` |
| 1â€“2 (Low) | **REVIEW** | Flag for human review | `{"status": "REVIEW", ...}` |
| 3â€“4 (Medium) | **REJECTED** | Auto-reject | `{"status": "REJECTED", ...}` |
| 5â€“6 (High) | **REJECTED** | Auto-reject | `{"status": "REJECTED", ...}` |

**Policy:** Conservative by default. Only severity 0 = APPROVED.

---

## 4. API Contract (ML05 â†” Backend)

### 4.1 Request (Backend â†’ ML05)

```http
PUT /api/v1/users/me/photo
Consumes: multipart/form-data
Authorization: Bearer <jwt>

Field: image (file, JPEG/PNG, max 4 MB)
```

### 4.2 Response (Backend â†’ Client)

| HTTP | Status | Condition |
|------|--------|-----------|
| 200 | `ProfilePhotoMetadata` | Image approved and stored |
| 400 | `"Invalid photo."` / `"Invalid photo request."` | Empty/invalid image |
| 413 | `"Photo too large."` | Image > 4 MB |
| 415 | `"Unsupported photo format."` | Not JPEG/PNG |
| 422 | `"Profile photo rejected."` (`code: PHOTO_POLICY_REJECTED`) | Moderation rejected |
| 503 | `"Profile photos unavailable."` | Moderation unavailable / pending review / provider failure |

### 4.3 Success Body (`ProfilePhotoMetadata`)

```json
{
  "photoId": "<uuid>",
  "updatedAtUtc": "2026-12-14T10:30:00Z",
  "contentType": "image/png",
  "sizeBytes": 1234
}
```

---

## 5. Provider: Synthetic Mock (Testing Only)

The current implementation uses a **synthetic mock provider**, NOT Azure AI Content Safety. Azure is **not** activated and **not** approved for production.

| Aspect | Implementation |
|--------|----------------|
| **Provider** | `MockContentSafetyProvider` (synthetic, deterministic) |
| **Environment** | `Testing` only |
| **Azure** | **Not activated**, **not approved for production** |
| **Budget** | $0 MXN (no external services) |

The mock provider approves only the canonical synthetic fixture (`SyntheticImageFixture.CreateApprovedPng()`). Any other image receives `PendingReview` or `Rejected` based on a deterministic hash heuristic.

---

## 6. Error Handling & Fail-Closed Behavior

| Scenario | ML05 Behavior | Backend Response |
|----------|---------------|------------------|
| Provider approves | Image stored and activated | `200 OK` + `ProfilePhotoMetadata` |
| Provider rejects (severity â‰¥ 3) | Image NOT stored | `422` `PHOTO_POLICY_REJECTED` |
| Provider pending review (severity 1â€“2) | Image NOT stored | `503` `Profile photos unavailable.` |
| Provider failure (timeout/exception) | Image NOT stored (fail-closed) | `503` `Profile photos unavailable.` |
| Invalid image content | Rejected before moderation | `400` / `413` / `415` |

**Fail-closed guarantee:** Any provider error, timeout, or invalid policy result prevents storage. The previous photo (if any) remains active.

---

## 7. Privacy & Data Protection

| Requirement | Implementation |
|-------------|----------------|
| **No persistence of rejected images** | Rejected/pending images are discarded immediately |
| **Approved images** | Stored via `MongoPrivateProfilePhotoStore` + `AzurePrivatePhotoBlobs` (synthetic blob transport in tests) |
| **Access control** | JWT authentication required (`sub`, `sessionVersion`) |
| **Audit** | All moderation decisions logged with `trace_id` |

---

## 8. Testing Strategy

| Test Type | Count | Status |
|-----------|-------|--------|
| Unit tests (moderation pipeline) | 119 | âœ… Passing |
| Integration: ProfilePhoto HTTP | 7 | âœ… Passing |
| Integration: ContentSafetyImage HTTP | 19 | âœ… Passing |
| Persistence (MongoDB + vectors) | Documented | â³ Pending MongoDB instance |

### Test Vectors (HTTP)

| Case | Provider | Expected HTTP | Storage |
|------|----------|---------------|---------|
| Approved fixture | `mock` (severity 0) | 200 | Stored |
| Rejected image | `mock` (severity 4) | 422 | Not stored |
| Pending review | `mock` (severity 2) | 503 | Not stored |
| Provider failure | `mock` (exception) | 503 | Not stored |
| Invalid content | Validator fails | 400 | Not stored |
| Unsupported format | Validator rejects | 415 | Not stored |

---

## 9. Pending Decisions (D08â€“D18)

| ID | Decision | Status |
|----|----------|--------|
| **D08** | **MLâ€“Backend contract** | **Propuesto** (partially implemented in code) |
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

### Persistence (MongoDB) â€” Pending

The physical persistence of approved profile photos to MongoDB **has not been validated with a real database instance**. The `Persistence_RejectedAndPendingReview_PreservePreviousPhotoId` test in `ProfilePhotoHttpTests.cs` validates the exit-early path (MongoDB env var not set) but does not exercise the full persistence path against a live `MongoPrivateProfilePhotoStore`.

Required for full validation:

- MongoDB instance at `mongodb://127.0.0.1:27018/?directConnection=true&replicaSet=rs0`
- Environment variable `RUTITAS_DELETE001_TEST_MONGO` set to the above
- Azure blob transport (synthetic) for image storage

---

## 10. Deployment & Operations

| Environment | Status |
|-------------|--------|
| **Testing** | ML05 implemented, mock provider active, tests passing |
| **Staging** | Not deployed |
| **Production** | **Not deployed**, **not approved** |

**ML05 is EXPERIMENTAL ONLY â€” DO NOT DEPLOY TO PRODUCTION.** Azure Content Safety is not activated and not approved for production use.

---

*Document Status: `implementado (laboratorio)` â€” Implementation complete in Backend, pending production approval and MongoDB persistence validation.*
