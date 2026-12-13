# 001 — Azure ML: Job de comando reproducible para inferencia

- **Decisión:** `propuesto`
- **Ejecución:** `no_iniciado`
- **Verificación:** `no_ejecutada`
- **Tipo:** `—`
- **Fecha:** 2026-12-13
- **Revisión documental:** `2026-12-13.1`

> Documento de propuesta. Define la especificación para un Azure ML Command Job
> reproducible que ejecute el pipeline de inferencia `synthetic-logreg-v1` usando
> los artefactos existentes (`model.json`, `output/artifacts/`). No autoriza la
> creación de recursos Azure, registro de modelos ni consumo de presupuesto. Requiere
> resolver D08 (contrato ML–Backend), D09 (datos), D11/D16 (registro) y autorización
> humana de implementación antes de ejecutar.

## 1. Problema y contexto

El componente ML de Rutitas dispone de un modelo experimental `synthetic-logreg-v1`
entrenado localmente con pipeline reproducible (`reproduce.py`). Los artefactos
generados (`model.json`, `training_metadata.json`, `evaluation.json`, `checksums.json`)
son compatibles con la interfaz de inferencia `LogisticRegressionPredictor` y
equivalentes numéricamente al pipeline de entrenamiento (max \|diff\| = 1.11e-16).

El siguiente paso hacia la validación en entorno cloud es definir un **Azure ML
Command Job** reproducible que:

- Ejecute la inferencia standalone (`rutitas-ml-inference`) sobre datos de prueba
- Use el `model.json` como artefacto de entrada
- Sea totalmente reproducible (mismo entorno, mismas dependencias, mismos resultados)
- No requiera recursos de cómputo persistentes (serverless / job efímero)
- Respete el presupuesto $0 MXN (Azure for Students, cuota 6 vCPUs West US)

Esta spec documenta la propuesta **sin autorizar** la ejecución. La ejecución
requiere: (1) spec aprobada, (2) plan aprobado, (3) autorización humana de
implementación, (4) presupuesto y cuotas confirmadas.

## 2. Objetivos

- Definir un Azure ML Command Job YAML reproducible para inferencia batch
- Especificar el entorno de ejecución (Docker / conda / pip) con dependencias mínimas
- Definir entradas (modelo, datos de prueba) y salidas (predicciones, métricas)
- Documentar integración con artefactos existentes (`model.json`, `output/artifacts/`)
- Establecer validaciones de reproducibilidad (hashes, equivalencia numérica)
- Documentar limitaciones: presupuesto $0, cuota 6 vCPUs, sin datos reales

## 3. No objetivos

- Crear recursos Azure (workspace, compute, datastore, endpoint)
- Registrar el modelo en Azure ML Model Registry
- Desplegar Online / Batch Endpoint
- Entrenar o reentrenar el modelo en Azure
- Usar datos reales o personales (D09 pendiente)
- Definir contrato ML–Backend de producto (D08 pendiente)
- Consumir presupuesto Azure / generar costos
- Modificar Backend, Android, modelo, hiperparámetros o datos

## 4. Actores y fronteras

| Actor | Responsabilidad |
|-------|-----------------|
| Componente ML | Artefacto `model.json`, código de inferencia, CLI, tests |
| Azure ML Job | Ejecución efímera, aislamiento, logging, salidas |
| Autoridad humana | Aprobación spec, plan, autorización implementación, presupuesto |
| Azure for Students | Proveedor de cuota (6 vCPUs West US), presupuesto $100/año |

## 5. Fuentes

- `.specify/memory/constitution.md`, `constitution.md`
- `AGENTS.md` (Fase 2.2, §13 excepción puntual documentación)
- `specs/000-arquitectura-base/spec.md`, `plan.md`, `tasks.md`
- `specs/000-arquitectura-base/` (arquitectura base propuesta)
- `INFERENCE_STANDALONE.md` (documentación inferencia standalone)
- `reproduce.py`, `output/artifacts/model.json`, `output/artifacts/checksums.json`
- `docs/decisiones-pendientes.md` (D08–D18)
- `docs/standards/estados-y-transiciones.md`

## 6. Requisitos funcionales

### 6.1 Job de comando Azure ML

- **Tipo:** `command` (no `sweep`, no `pipeline`)
- **Modo:** Batch inference (no online endpoint)
- **Compute:** Serverless / `Standard_D2as_v4` (2 vCPUs, 8 GB) — dentro de cuota 6 vCPUs
- **Tiempo máximo:** 10 min (timeout conservador para batch pequeño)
- **Reintentos:** 0 (job determinista, sin reintentos)

### 6.2 Entradas (inputs)

| Nombre | Tipo | Fuente | Descripción |
|--------|------|--------|-------------|
| `model_json` | `uri_file` | `output/artifacts/model.json` | Modelo exportado (`synthetic-logreg-v1`) |
| `test_data` | `uri_folder` | `output/data/` (o dataset de prueba) | Datos de prueba para batch inference |
| `config` | `literal` | Inline YAML | Parámetros opcionales (batch size, output path) |

### 6.3 Salidas (outputs)

| Nombre | Tipo | Destino | Descripción |
|--------|------|---------|-------------|
| `predictions` | `uri_folder` | Azure ML output / datastore | Archivo `predictions.json` con array de `PredictionResult` |
| `metrics` | `uri_file` | Azure ML output | Archivo `metrics.json` con AUC, accuracy, Brier, LogLoss |
| `logs` | `uri_folder` | Azure ML logs | Logs de ejecución y validación |

### 6.3 Entorno de ejecución

- **Base image:** `mcr.microsoft.com/azureml/openmpi4.1.0-ubuntu22.04` (o `mcr.microsoft.com/azureml/minimal-ubuntu22.04-py310-py311`)
- **Dependencias pip:** `numpy>=1.26.0`, `click>=8.0.0` (extra `[inference]`)
- **Python:** 3.13 (coincide con `requires-python = ">=3.13"` en `pyproject.toml`)
- **Instalación:** `pip install -e ".[inference]"` (editable, sin deps de entrenamiento)

### 6.4 Comando de ejecución

```bash
rutitas-ml-inference -m ${inputs.model_json} -b ${inputs.test_data}/test_data.json -o ${outputs.predictions}
```

O para validación:

```bash
rutitas-ml-inference -m ${inputs.model_json} -b ${inputs.test_data}/test_data.json --validate-only
```

### 6.5 Validaciones de reproducibilidad

El job debe verificar:

1. **Hash del modelo:** SHA-256 de `model.json` coincide con `checksums.json` → `modelFingerprintSha256 = e7b2a3282707a5db1b3c1bac6dbec25eb4099f4a67efdb4f33c4835b4c18ff96`
2. **Equivalencia numérica:** Predicciones del job ≡ predicciones locales (max \|diff\| ≤ 1e-12)
3. **Hash de salidas:** `predictions.json` genera hash determinista reproducible
4. **Métricas:** AUC, accuracy, Brier, LogLoss coinciden con `evaluation.json` local

## 7. Requisitos no funcionales

| Requisito | Especificación |
|-----------|----------------|
| Reproducibilidad | Hash determinista de salidas; mismo entorno, mismos resultados |
| Presupuesto | $0 MXN incremental; dentro de Azure for Students ($100/año) |
| Cuota | ≤ 2 vCPUs (Standard_D2as_v4) ≤ 6 vCPUs West US |
| Tiempo | ≤ 10 min wall-clock |
| Seguridad | Sin secretos en YAML; managed identity; sin credenciales en repo |
| Privacidad | Sin datos personales; dataset sintético únicamente |
| Trazabilidad | Job ID, commit SHA, model hash, dataset hash en metadata del job |

## 8. Criterios de aceptación

- [ ] Job YAML sintácticamente válido (`az ml job validate`)
- [ ] Job ejecutable en `azureml:local` (simulación local) sin errores
- [ ] Hash de `model.json` verificado contra `checksums.json`
- [ ] Predicciones del job = predicciones locales (max \|diff\| ≤ 1e-12)
- [ ] Métricas (AUC, accuracy, Brier, LogLoss) = `evaluation.json` local
- [ ] Hash determinista de `predictions.json` reproducible entre runs
- [ ] Job completa en < 10 min sin errores
- [ ] No se crean recursos persistentes (compute, endpoint, datastore)
- [ ] Documentación YAML comentada y referenciada a esta spec

## 9. Riesgos y preguntas abiertas

- **D08:** Contrato ML–Backend sin definir → job no se integra con Backend
- **D09:** Sin datos reales ni data card → solo dataset sintético
- **D11/D16:** Registro de modelos en Azure ML pendiente → job usa `uri_file` directo
- **D12:** Controles CI para Azure ML pendientes → validación manual
- **D13/D15:** Lockfile y Python 3.13 compatibilidad no validados en Azure
- **Presupuesto:** Azure for Students expira; renovación no garantizada
- **Cuota:** 6 vCPUs West US limitan paralelismo; job secuencial
- **Expiración Azure for Students:** Renovación no garantizada; job puede dejar de funcionar

## 10. Estado de aprobación

`propuesto`. No hay aprobación humana verificable. No autoriza implementación ni creación de recursos Azure.

> Revisión documental: 2026-12-13.1 · Motivo: propuesta Azure ML Command Job reproducible · Estado: `propuesto` · Ver `memoria.md`.
