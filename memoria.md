# Memoria de trabajo — Rutitas ML

**Estado:** Fase 2.2 — núcleo de gobernanza + pipeline experimental implementado. Constitución y AGENTS **propuestos, no ratificados**. CI obligatorio: workflow **ejecutado con éxito** (runs 48896426896, 48900311452, 49045103436).

**Fecha de esta revisión:** 2026-12-13 · **Revisión documental:** `2026-12-13.1`

**Rama:** `feature/ml-pipeline-artifact-fix` · **HEAD:** `77bae1a83eb93b49f32091cc31a12187c6c549ce`

**Alcance:** componente ML únicamente. No rige Móvil ni Backend.

**Fuente canónica propuesta:** `.specify/memory/constitution.md`; espejo `constitution.md`.

> Esta memoria es un índice y bitácora factual: no duplica documentos ni es
> norma. El contenido vigente y el historial completo viven en los archivos y en
> Git. Lo marcado como **antecedente** describe el estado en esa fecha, no el
> estado actual.

## 1. Línea de tiempo

| Fecha | Hito | Situación |
|---|---|---|
| 2026-12-11 | Fase 1.9 — scaffolding documental | Antecedente |
| 2026-12-11 | Fase 2.1 — auditoría comparativa (solo lectura) | Antecedente |
| 2026-12-11 | Fase 2.2 — núcleo de gobernanza | Antecedente |
| 2026-12-11 | Publicación inicial, commit `65ea9d5` | Publicado en rama de revisión |
| 2026-12-11 | Auditorías R01–R05 y correcciones documentales `.1` | Working tree, sin commit |
| 2026-12-11 | Revisión `.2`: hallazgos H-01–H-05, arquitectura base y Maps | Working tree, sin commit |
| 2026-12-11 | CI obligatorio creado; ejecución pendiente | Excepción a §13 limitada a `docs-ci.yml` |
| 2026-12-11 | Corrección de `.2` tras revisión independiente | Working tree, sin commit |
| 2026-12-11 | Publicación commit `24b7670` y ejecución CI | Push a rama de revisión; run 48896426896 success |
| 2026-12-12 | Implementación experimental pipeline ML | Working tree, commit `9b1a895` + `77bae1a` |
| 2026-12-12 | PR #2 creado: pipeline experimental a main | Draft, CI success (run 49045103436) |
| 2026-12-13 | Corrección documental 2026-12-13.1 | Working tree, sin commit |

## 2. Antecedente: Fase 1.9 — scaffolding

> Estado en esa fecha. No describe el estado actual.

- Se creó el scaffolding documental: `README.md`, `CONTRIBUTING.md`,
  `SECURITY.md`, `CHANGELOG.md`, `pyproject.toml`, `.python-version`,
  `.gitattributes`, `docs/index.md`, `docs/adr/README.md`,
  `docs/adr/0001-record-architecture-decisions.md`, `specs/README.md`,
  plantillas de issues y pull request. `.gitignore` ya existía.
- En ese momento el repositorio no tenía commits y `main` no tenía HEAD; los
  archivos estaban sin versionar. **Estado actual:** ver §5.
- No se instalaron dependencias ni se creó código, modelos, datasets,
  pipelines, workflows o `LICENSE`.
- Python objetivo 3.13.14; `uv` disponible; `.venv` aislado sólo con `pip`; sin
  `uv.lock`. `.python-version` es local y está ignorado.

## 3. Antecedente: Fase 2.1 — auditoría comparativa

> Solo lectura; estado en esa fecha.

### Repositorios verificados por remoto

| Proyecto | Ruta | Remoto | Rama auditada | HEAD | Archivos versionados |
|---|---|---|---|---|---|
| Android | `C:\Repositorios\Rutitas_App` | `rutitasrutitas-eng/Rutitas_App` | `feature/android-push001-simulated` | `4a4134c` | 222 |
| Backend | `C:\Repositorios\Rutitas_BackEnd` | `rutitasrutitas-eng/Rutitas_BackEnd` | `feature/backend-recurring-functional-01` | `24c678c` | 468 |
| ML | `C:\Repositorios\RutitasML` | `rutitasrutitas-eng/rutitas-ml` | `main` | sin HEAD en esa fecha; hoy `main` no existe (§5) | 0 en esa fecha |

### Hallazgos de gobernanza (antecedente)

- Convención observada: `constitution.md` + `.specify/memory/constitution.md`
  (espejo exacto); `AGENTS.md`; `opencode.json`; `memoria.md`;
  `.opencode/agents/` (5); `.opencode/skills/` (5);
  `specs/000-arquitectura-base/{spec,plan,task}.md`;
  `docs/standards/estados-y-transiciones.md`; `docs/decisiones-pendientes.md`;
  `docs/trazabilidad-constitucion.md`.
- Las constituciones de Móvil y Backend siguen `PENDIENTE_RATIFICACION` tanto en
  la rama de trabajo como en `main`.
- `opencode.json` es byte-idéntico entre Móvil y Backend (SHA-256
  `49D886F11FD7D3506A1CCDC261C61DAF29A8D7E149BE20AE4F55EF0B7BC13601`); el
  estándar de estados también
  (`6F1A2DC5161D9EDFB93FB8C79B1C1046BCE9430B7E5A150CE4C9094890EDB2E2`).
- No existen en Móvil/Backend: `constitution/`, `memory/`, `agents/`, `tasks/`,
  `ADR/`, `qa/`, `docs/adr/`. `skills/` y `subagentes/` son índices README.
- Móvil: 4 paquetes de specs, 17 archivos; Backend: 25 carpetas, 175 archivos.
  Inconsistencia `task.md` vs `tasks.md`.
- QA: Móvil 81 coincidencias; Backend 281. No se ejecutaron pruebas.
- Backend tiene contrato ML-04 de laboratorio
  (`POST /api/v1/recommendations/routes`, `recommendRoutesMl04Lab`, fixture
  `ML04_PUBLIC_FIXTURE_V1`); no es contrato de producto.
- No hay ADR central, roadmap formal, Dependabot, CodeQL ni SBOM en
  Móvil/Backend. ML ya tiene `docs/adr/`, `CONTRIBUTING.md`, `SECURITY.md` y
  `CHANGELOG.md`.
- Duplicidad de Backend detectada: `C:\Repositorios\RutitasBackend` pertenece a
  `Shaggy1789/RutitasBackend`; el oficial es
  `rutitasrutitas-eng/Rutitas_BackEnd`.

### Evidencia de no modificación (antecedente)

- Móvil y Backend: `git status --porcelain` sin entradas al cierre de la
  auditoría.
- No se instalaron dependencias, no se ejecutó Azure, no se accedió a secretos,
  no se hicieron commits ni push.

## 4. Antecedente: Fase 2.2 — núcleo de gobernanza

> Creado antes de la publicación. El estado publicado es el commit `65ea9d5`.

### Archivos creados

- `.specify/memory/constitution.md` (fuente canónica candidata)
- `constitution.md` (espejo byte-idéntico)
- `AGENTS.md`
- `opencode.json`
- `memoria.md`
- `docs/standards/estados-y-transiciones.md`
- `docs/decisiones-pendientes.md`
- `docs/trazabilidad-constitucion.md`

### Contenido y decisiones de la fase

- Constitución `1.0.0-ml`, estado `PENDIENTE_RATIFICACION`, decisión
  `propuesto`. Adapta P01–P13 a ML: SDD, trazabilidad, datos, privacidad,
  reproducibilidad, baseline y leakage, versionado de modelos, seguridad,
  agentes, costo $0 MXN y prohibición de Azure sin autorización.
- `AGENTS.md` conserva las 14 secciones del patrón compartido, adaptadas a ML.
  Usa `tasks.md` plural como convención propuesta (D04 abierta).
- `opencode.json`: agente primario `build` con `edit`/`bash` en `ask`; `plan` de
  solo lectura; `external_directory` en `deny`; `webfetch`, `websearch` y `task`
  en `ask`. No se crearon agentes ni skills.
- Estándar de estados: cuatro ejes independientes, mismos valores y
  transiciones que el estándar compartido.
- Decisiones pendientes: D01–D18, todas `propuesto`, aprobador
  `PENDIENTE_DE_DESIGNAR`.
- Trazabilidad: P01–P13 mapeados a archivos y controles; se declara lo que no
  existe.

### Verificación de cierre (antecedente)

- Espejo byte-idéntico: SHA-256
  `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85`.
- `opencode.json`: JSON válido.
- Archivos nuevos: UTF-8 sin BOM.
- En esa fase sólo se crearon los ocho archivos autorizados.
- No se hicieron commits ni push **en ese momento**; la publicación posterior se
  registra en §5.
- No se creó código, modelos, datasets, pipelines, agentes, skills, workflows ni
  `LICENSE`.
- No se instalaron dependencias ni se consumió Azure.

## 5. Publicación inicial

- Rama publicada: `review/initial-governance-2026-12-11` (local y remota); única
  rama del remoto.
- Commit: `65ea9d554f450d798a87cae1c487adeaa2f8ac4d` (root-commit), con 23
  archivos y 1 382 inserciones.
- Autor y committer: `rutitasrutitas-eng
  <rutitasrutitas-eng@users.noreply.github.com>` (identidad local del
  repositorio; la configuración global no se modificó).
- `main` no existe (ni local ni remota). No se creó PR ni merge.
- Contenido: 15 archivos de Fase 1.9 + 8 de Fase 2.2. `.python-version` quedó
  excluido por `.gitignore`.
- Validaciones: espejo byte-idéntico, JSON válido, UTF-8 sin BOM, enlaces
  internos y Android/Backend sin cambios.
- **Escaneo de secretos:** patrones de alta señal (claves AWS, tokens de
  GitHub/Google/Slack y claves privadas) sobre los 23 archivos rastreados, en el
  commit y en el working tree: 0 coincidencias. No es exhaustivo ni cubre todo
  el historial.
- **Revisión de información personal:** limitada a los 23 archivos rastreados.
  El commit `65ea9d5` contiene un nombre personal en `memoria.md` líneas 81 y
  85; el working tree ya no lo contiene. No se afirma ausencia total.
- **Auditoría del historial Git:** no exhaustiva; solo se examinó el commit raíz
  `65ea9d5`. No se afirma que todo el historial esté libre de secretos ni de
  información personal.
- Este commit es la referencia auditada por las auditorías R01–R05.

## 5.1 Revisión `.2`: correcciones y preparación técnica

- Se corrigieron `README.md`, `SECURITY.md`, `CHANGELOG.md`, `CONTRIBUTING.md`,
  `docs/index.md`, `docs/adr/README.md`,
  `docs/trazabilidad-constitucion.md`, `specs/README.md` y esta memoria.
- Se creó la arquitectura base documental:
  `specs/000-arquitectura-base/spec.md`, `plan.md` y `tasks.md`.
- Se documentó Maps como pendiente en `docs/maps-pendiente.md`; no se eligió
  proveedor, API ni contrato.
- No se modificó el ADR 0001: se recomienda provisionalmente la alternativa A
  (conservar `Accepted` y registrar la observación).
- No se modificaron `AGENTS.md`, `opencode.json` ni la Constitución. Se
  añadieron observaciones en `docs/decisiones-pendientes.md` sin cambiar el
  estado, las opciones ni los aprobadores de D01–D18.
- Workflow de CI creado en `.github/workflows/docs-ci.yml` bajo una excepción
  expresa a `AGENTS.md` §13 autorizada por instrucción humana el 2026-12-11 y
  limitada a ese archivo. La excepción no modifica `AGENTS.md`. El workflow fue
  validado localmente (YAML y scripts) y **no se ejecutó**.
- No se creó código, dataset, modelo, pipeline, servicio, agente, skill ni
  `LICENSE`; no se consumió Azure.



## 5.3 Implementación experimental del pipeline ML (2026-12-12)

> Trabajo autorizado técnicamente; no ratifica la Constitución ni aprueba D01–D18.

### Commits de implementación

| Commit | Fecha | Descripción | Archivos | Líneas |
|---|---|---|---|---|
| 9b1a895 | 2026-12-12 | feat(ml): add experimental route recommendation pipeline | 31 | +4203 |
| 77bae1a | 2026-12-12 | fix(md): tests/README.md formatting | 1 | +1/-1 |

Rama: feature/ml-pipeline-artifact-fix (base main en 24b7670). Rama limpia, actualizada con origen.

### Componentes implementados

- src/rutitas_ml/data/generator.py — generación de dataset sintético reproducible (seeds fijas)
- src/rutitas_ml/features/engineering.py — ingeniería de features (5 features numéricas)
- src/rutitas_ml/training/trainer.py — entrenamiento regresión logística binaria (L2, lbfgs)
- src/rutitas_ml/evaluation/evaluator.py — evaluación con baseline heurístico, análisis de leakage
- src/rutitas_ml/inference/predictor.py — predictor serializable (JSON), equivalencia verificada
- src/rutitas_ml/registry/model_registry.py — registro local YAML con checksums
- src/rutitas_ml/common/ — hashes, logging, scaling
- tests/ — 90 pruebas unitarias e integración (pasan)
- reproduce.py — script de reproducción completa determinista
- requirements.txt, pyproject.toml (package=true, src layout)

### Métricas reproducibles (reproduce.py --epochs 100 --samples 500)

| Métrica | Valor |
|---|---|
| Train AUC | 0.5694 |
| Test AUC | 0.5620 |
| Heuristic Train AUC | 0.5453 |
| Heuristic Test AUC | 0.5921 |
| AUC Difference (model - heuristic) | -0.0301 |
| Dataset hash (content) | 5bd7823d2dbbdff6f773bc9a35d54ea18b99648bcaaa02e82f365848c1cc3a94 |
| Model hash (fingerprint) | e7b2a3282707a5db1b3c1bac6dbec25eb4099f4a67efdb4f33c4835b4c18ff96 |
| Model version | synthetic-logreg-v1 |

Interpretación: el modelo experimental **no supera** al baseline heurístico (Δ = -0.0301).
Esto es consistente con un modelo simple sobre datos sintéticos sin optimización de hiperparámetros.

### Artefactos generados (no versionados, .gitignore)

- output/data/dataset.parquet + generation_metadata.json
- output/artifacts/model.json, training_metadata.json, evaluation.json, checksums.json
- output/artifacts/dataset_hash.txt, model_hash.txt (file SHA-256)
- Checksums distinguen: fileSha256 (bytes en disco), contentSha256 (CSV canónico), fingerprintSha256 (JSON canónico del modelo)

### Limitaciones metodológicas registradas

1. Dataset 100% sintético; sin datos reales, sin data card, sin licencia (D09 abierta)
2. Modelo: regresión logística binaria simple; sin búsqueda de algoritmo, features, métricas ni umbrales (D10 abierta)
3. Sin contrato ML–Backend de producto; ML-04 es solo laboratorio (D08 abierta)
4. Registro YAML con checksum usado experimentalmente; sin decisión D11/D16
5. Azure ML: tracking URI configurada (westus); sin Compute Instances, Clusters, Endpoints, Jobs (D15)
6. CI valida documentación y sintaxis; no lint (ruff), pruebas (pytest), tipado (mypy), auditoría deps (pip-audit) — D12 abierta
7. 90 pruebas pasan pero validan equivalencia artefacto/pipeline y propiedades, no calidad de modelo
8. Reproducibilidad: seeds fijas (data_seed=20261202, split_seed=1809, random_state=42); entorno no fijado (sin uv.lock, D13)

### Validaciones ejecutadas

- python -m pytest tests/ -q → 90 passed, 11 warnings (datetime.utcnow deprecation)
- python reproduce.py --output-dir output --epochs 100 --samples 500 → reproducción exitosa, métricas confirmadas
- Espejo constitucional byte-idéntico: SHA-256 34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85
- CI runs 48896426896 (24b7670) y 48900311452 (ca7cc30): 11 pasos, success

### Decisiones afectadas (estado no cambia: todas propuesto)

- D08: contrato ML–Backend — sin definición; integración runtime inexistente
- D09: datos y PII — dataset sintético sin licencia ni data card
- D10: modelo, features, métricas, baseline — baseline heurístico definido experimentalmente; sin spec funcional aprobada
- D11/D16: registro y almacenamiento — YAML+checksum experimental; sin ADR
- D12: controles CI — workflow docs-ci.yml ejecutado; controles adicionales pendientes
- D13: uv.lock y layout src — layout src implementado (package=true); uv.lock no existe
- D15: Python 3.13.14 compatibilidad — usado en CI y local; matriz no validada exhaustivamente

No se modifican Constitución, AGENTS.md, opencode.json ni estados de D01–D18.
La implementación es evidencia técnica experimental; no constituye aprobación.

## 5.4 Corrección documental 2026-12-13.1

> Trabajo de actualización documental; no modifica código, decisiones ni gobernanza.

### Cambios en la rama `feature/ml-pipeline-artifact-fix`

- PR #2 creado: `feat(ml): initial experimental route recommendation pipeline` (Draft)
  - URL: https://github.com/rutitasrutitas-eng/rutitas-ml/pull/2
  - Base: `main` (24b7670) ← Head: `feature/ml-pipeline-artifact-fix` (77bae1a)
  - CI: `Validación documental y de código` — **PASS** (run 49045103436, markdownlint + enlaces)
- Archivos de arquitectura base corregidos: `spec.md` y `tasks.md` (estados `propuesto` / `no_iniciado` / `no_ejecutada`)
- `README.md`, `CHANGELOG.md`, `docs/index.md` ya consistentes con estado experimental
- `docs/decisiones-pendientes.md` sin cambios: D01–D18 siguen `propuesto`
- Constitución y AGENTS.md sin cambios: `PENDIENTE_RATIFICACION`

### Validaciones ejecutadas en 2026-12-13

| Validación | Resultado |
|---|---|
| `python -m pytest tests/ -q` | 90 passed, 11 warnings |
| `python reproduce.py --output-dir output --epochs 100 --samples 500` | Reproducción exitosa; métricas confirmadas |
| `git diff --check` | Limpio |
| `git status --porcelain -uall` | Solo archivos documentales modificados |

### Decisiones afectadas (estado no cambia: todas `propuesto`)

- D08: contrato ML–Backend — integración runtime inexistente; solo contrato de inferencia serializable
- D09: datos y PII — dataset sintético sin data card ni licencia
- D10: modelo, features, métricas, baseline — evidence experimental, sin spec funcional aprobada
- D11/D16: registro y almacenamiento — YAML+checksum experimental, sin ADR
- D12: controles CI — workflow docs-ci.yml ejecutado 3× success; controles adicionales pendientes
- D13: uv.lock y layout src — layout src implementado (package=true); uv.lock no existe
- D15: Python 3.13.14 — usado en CI y local; matriz no validada exhaustivamente

No se modifican Constitución, AGENTS.md, opencode.json ni estados de D01–D18.
La implementación es evidencia técnica experimental; no constituye aprobación.

## 6. Auditorías R01–R05 y hallazgos consolidados H-01–H-05 (2026-12-11)

R01–R05 identifican las auditorías originales. El informe original de R01 **no
está incorporado al repositorio**: no se conservan citas literales ni
severidades originales, y no se inventan.

### Hallazgos originales de R01 conservados como R01-1…R01-5

Las descripciones son temáticas y fieles al alcance consolidado; **no son citas
literales**. La correspondencia con H-01–H-05 es 1:1 por tema, pero no puede
contrastarse contra el informe original ausente.

| ID | Descripción conservada (no literal) | Consolidado |
|---|---|---|
| R01-1 | Ratificación de Constitución y AGENTS, y designación de autoridades humanas pendientes | H-01 |
| R01-2 | Permisos de agentes y ausencia de bloqueo explícito de publicación | H-02 |
| R01-3 | Inconsistencias de coherencia entre documentos de gobernanza | H-03 |
| R01-4 | Preparación técnica y controles ausentes o no evidenciados | H-04 |
| R01-5 | Memoria y registro de versiones y hashes incompletos | H-05 |

Si el informe original se incorpora, esta tabla debe contrastarse y corregirse.

| ID | Hallazgo consolidado | Origen | Estado | Evidencia |
|---|---|---|---|---|
| H-01 | Ratificación y autoridades humanas pendientes | R01-1 | **Pendiente** (gate humano): Constitución y AGENTS sin ratificar; D01/D02 abiertas | `AGENTS.md`; D01, D02 |
| H-02 | Permisos de agentes y bloqueo de publicación | R01-2 | **Pendiente**: D07 abierta; endurecimiento técnico no aplicado; la autorización de publicación es un acto humano separado | `AGENTS.md` §10; D07 |
| H-03 | Coherencia documental | R01-3 | **Atendido** documentalmente; ADR 0001 con alternativa A recomendada, sin cambio | `README.md`, `docs/index.md`, `specs/README.md`, `docs/adr/README.md`, `CONTRIBUTING.md` |
| H-04 | Preparación técnica y controles | R01-4 | **Atendido** documentalmente en su alcance histórico; **CI-01 es un requisito académico adicional, fuera de R01, cumplido (run 48900311452)** | `.gitignore`, `pyproject.toml`, `SECURITY.md`, `docs/trazabilidad-constitucion.md` |
| H-05 | Memoria y versiones documentales | R01-5 | **Atendido** documentalmente; SHA actualizados al cierre | Este documento, §7 |

**Resultado histórico: 3/5 atendidos (H-03, H-04, H-05); 2/5 pendientes
(H-01, H-02).** CI-01 no forma parte de los cinco hallazgos de R01 y no altera
este resultado. El 3/5 no cierra el gate del PR: CI-01 es obligatorio y no se ha
ejecutado.

### CI-01 — requisito académico adicional

CI-01 no es uno de los cinco hallazgos históricos de R01 y no modifica el
resultado 3/5. Es un requisito académico adicional.

GitHub Actions debe ejecutarse en cada push y pull request, tanto para cambios
documentales como de implementación. El workflow está creado en
`.github/workflows/docs-ci.yml` y **no se ha ejecutado**; la excepción a
`AGENTS.md` §13 fue autorizada el 2026-12-11 y se limita a ese archivo. D12
sigue `propuesto` y decide controles adicionales, no la obligación de CI. La
opción «ninguno» de D12 es incompatible con este requisito y debe resolverse por
decisión humana; esta revisión no modifica D12.

El workflow actual valida documentación y sintaxis Python. **No ejecuta lint,
pruebas ni evaluación de comportamiento del código.** Antes de aceptar código
deben definirse lint y pruebas (D12).

### Decisiones tomadas al atender la auditoría

- No se modificaron `opencode.json`, `AGENTS.md` ni la fila D07. El
  endurecimiento técnico y los revisores read-only siguen como propuesta.
  D07 no es el gate de publicación: la autorización para publicar es un acto
  humano explícito e independiente (`AGENTS.md` §13).
- `ADR 0001` no se modifica. Se recomienda provisionalmente la alternativa A:
  conservar `Accepted` y registrar la observación. La alternativa B (corregir a
  `Proposed` con historial) queda documentada, sin elegir ni aplicar.
- `.python-version` sigue local e ignorado. El objetivo de Python se declara en
  `pyproject.toml`; cambiarlo requiere decisión (D15).
- No se creó `LICENSE`, código, modelos, datasets, pipelines, agentes ni
  skills. **No se ejecutó CI**; el workflow está creado y no ejecutado.
- No se hizo commit ni push en esta revisión.

### 5.2 Corrección de la revisión `.2` tras revisión independiente

Se aplicaron los 6 errores y 5 observaciones de la revisión independiente, sin
cambiar el número de revisión `2026-12-11.2`:

- R01-1…R01-5 conservados y mapeados 1:1 por tema a H-01–H-05; el informe
  original sigue sin incorporarse y no se inventan citas ni severidades.
- MD001 se retiró de las validaciones confirmadas; queda no verificado hasta el
  primer run de `markdownlint-cli2`.
- Excepción a `AGENTS.md` §13 registrada en `docs/decisiones-pendientes.md` con
  fecha, alcance, autorización humana, límites y ejecución pendiente.
- T-000-06 y la secuencia de `plan.md` ajustadas: la creación del workflow está
  completada y solo su ejecución sigue pendiente.
- Conteos separados por alcance (rastreado vs working tree).
- Cobertura real de CI aclarada: documentación y sintaxis, sin lint ni pruebas.
- CI-01 declarado requisito académico adicional, sin alterar el 3/5 histórico.
- PII reexaminada en los 5 archivos nuevos, con alcance y patrones documentados.
- `spec.md` y `plan.md` reconocen el workflow existente bajo excepción y no
  autorizan workflows adicionales.

## 7. Registro de versiones documentales

Convención adoptada para esta bitácora: revisión `AAAA-MM-DD.N`, donde `N` es la
secuencia de revisiones del día. `2026-12-11.0` corresponde a la publicación
inicial (commit `65ea9d5`); `2026-12-11.1`, a las correcciones documentales
derivadas de R01–R05; `2026-12-11.2`, a la revisión actual (sin commit). La
Constitución conserva su versión normativa `1.0.0-ml` y no se modifica.

### Conteos y alcance

- Estado de partida: **15 archivos rastreados modificados** y **8 rastreados sin
  cambios** respecto del commit `65ea9d5` (23 archivos rastreados en total).
- El working tree completo suma **28 archivos**: 23 rastreados + 5 nuevos. Los
  conteos de configuración y UTF-8 se informan por separado para cada alcance.
- Alternativa A (ADR 0001 sin cambio): se mantienen **15/8** entre los archivos
  rastreados.
- Alternativa B (ADR 0001 corregido): el ADR pasaría a modificado y el conteo
  rastreado sería **16/7**; no se elige ni se aplica.
- Archivos nuevos de esta revisión: **5** (`docs/maps-pendiente.md`, los tres
  archivos de `specs/000-arquitectura-base/` y
  `.github/workflows/docs-ci.yml`). No forman parte de 15/8.
- El workflow de CI es un archivo nuevo del lote CI, fuera de 15/8; su creación
  fue autorizada como excepción a `AGENTS.md` §13, limitada a ese archivo.
- Los SHA-256 de las tablas corresponden al working tree al cierre de esta
  revisión. Cualquier edición posterior invalida el hash del archivo editado.

### Archivos modificados respecto del commit

| Archivo | Revisión anterior | Revisión nueva | Motivo | Fecha | SHA-256 (working tree) | Commit |
|---|---|---|---|---|---|---|
| `AGENTS.md` | `2026-12-11.0` | `2026-12-11.1` | H-02: permisos, bloqueo commit/push, revisores read-only | 2026-12-11 | `B92201A63DFB9C98FDD0B50AA4A9F7A870760C0DE8A080AAE945B87A9066CA73` | sin commit |
| `README.md` | `2026-12-11.0` | `2026-12-11.2` | H-03: coherencia; `.2`: `main`, CI-01 y alcance de CI | 2026-12-11 | `D02C2254E69D87CD1CCC92B9880F180D65CE1E4B90CA80FC83BE116CFCAD5096` | sin commit |
| `docs/index.md` | `2026-12-11.0` | `2026-12-11.2` | H-03: índice; `.2`: H-01–H-05, specs, Maps y alcance de CI | 2026-12-11 | `B393C0F2D9C7991E5CCEAA4B10F4610178F3E4429FB393E63A623C1F9105A634` | sin commit |
| `specs/README.md` | `2026-12-11.0` | `2026-12-11.2` | H-03: cuatro ejes; `.2`: arquitectura base | 2026-12-11 | `F010976FDEEA57CAD7AFD0C32501B4013AEF5226CD734DB7A424894513862D27` | sin commit |
| `docs/adr/README.md` | `2026-12-11.0` | `2026-12-11.2` | H-03: estado del ADR 0001 y alternativas A/B | 2026-12-11 | `6A7CDB082EF1F9948FA7DAD068451484968C9F52CF6939E0D3A15466AF6FC752` | sin commit |
| `CONTRIBUTING.md` | `2026-12-11.0` | `2026-12-11.2` | H-03: gate de autorización; `.2`: `main` inexistente y alcance de CI | 2026-12-11 | `4DC2918309651ABF5E8CCB68C305D67470564B4524FD333D440ECFAAAEBF1151` | sin commit |
| `SECURITY.md` | `2026-12-11.0` | `2026-12-11.2` | H-04: controles; `.2`: secretos/PII/historial, PII de los 5 nuevos y CI-01 | 2026-12-11 | `D96EAA8D4EAF136B8D3DBA9BB15C22B0336268CC6A4E9A4B58624123571B90D6` | sin commit |
| `CHANGELOG.md` | `2026-12-11.0` | `2026-12-11.2` | H-05: registro; `.2`: revisión, CI-01 y corrección | 2026-12-11 | `D4ECA4A8BD1D3C32595CE0084D85B67648E5AC6DBDA9AFCA606053F889C4AFD6` | sin commit |
| `.gitignore` | `2026-12-11.0` | `2026-12-11.1` | H-04: aclaración de `.python-version` | 2026-12-11 | `D3F80E9BEF56CA7D5F90557D7D54801F848437B8B068EC5074D4CDD0D16C9985` | sin commit |
| `pyproject.toml` | `2026-12-11.0` | `2026-12-11.1` | H-04: objetivo de Python sujeto a D15 | 2026-12-11 | `484984A14D3B60FC565BA8F2A56964BDDC13534CC69EBCCB34A3B3D5516EED32` | sin commit |
| `docs/trazabilidad-constitucion.md` | `2026-12-11.0` | `2026-12-11.2` | H-04/H-05: controles; `.2`: R01-1–R01-5, H-01–H-05, CI-01, Maps y alcance de CI | 2026-12-11 | `EF6DA2722E377325BBA669DCE17C2D1A31783892C47655B0CBA8EA1F62E86A7D` | sin commit |
| `docs/decisiones-pendientes.md` | `2026-12-11.0` | `2026-12-11.2` | H-02: propuesta de endurecimiento; `.2`: observaciones, excepción §13 y alcance de CI | 2026-12-11 | `C097854E280ECF108E7847520439DF0E103C38F0A880B49B8143248F542EA33C` | sin commit |
| `.github/PULL_REQUEST_TEMPLATE.md` | `2026-12-11.0` | `2026-12-11.1` | H-03: autorización y estados en el checklist | 2026-12-11 | `B4E5A8E7A18C845FBB88088579713EC823E45439583900AAAE988A9531F10A3A` | sin commit |
| `.github/ISSUE_TEMPLATE/feature_request.yml` | `2026-12-11.0` | `2026-12-11.1` | H-03: spec aprobada + autorización | 2026-12-11 | `4AE400A04117DC83947CCA72FAFEE219A1927B1C1973C9E4D4F31FAF49606B0A` | sin commit |
| `memoria.md` | `2026-12-11.0` | `2026-12-11.2` | H-05: registro, conteos y bitácora; `.2`: CI-01, specs, Maps y corrección | 2026-12-11 | externo; se reporta al cierre | sin commit |

### Archivos nuevos de esta revisión

| Archivo | Estado | SHA-256 | Nota |
|---|---|---|---|
| `docs/maps-pendiente.md` | Creado; commit `24b7670` | `B33CDE9F754021D59D1777A85A5AA5B678B507C5730068D379F085D1F349162C` | Maps sin proveedor/API/contrato |
| `specs/000-arquitectura-base/spec.md` | Creado; commit `24b7670` | `8F23D40B66E23BB71BE9D1ADD9A8612C5044A7B99E279F83547BA7210FC6F5DD` | Arquitectura conceptual; no implementa |
| `specs/000-arquitectura-base/plan.md` | Creado; commit `24b7670` | `01A78468664C5293CB266944A453BDA8E1E4D2C70FB23761C867A1DEED4A37CA` | Plan y layout propuesto |
| `specs/000-arquitectura-base/tasks.md` | Creado; commit `24b7670` | `E314E8FF2790B7EE79AF292E703F32B989221FF8F54ACB3F736C68FB5C7C9EFD` | Tareas futuras; no ejecutadas |
| `.github/workflows/docs-ci.yml` | Creado bajo excepción; commit `24b7670` | `FCACF87003DDFC0A84FD7197F69B8E34DDF57FED6AB5DD09279145D043C1043F` | CI obligatorio; ejecución inicial (run 48896426896 en commit 24b7670); run actual 48900311452 en ca7cc30; documentación y sintaxis |

### Archivos sin cambios respecto del commit `65ea9d5`

Estos archivos conservan el mismo blob y el mismo SHA-256 en commit y working
tree. En la alternativa B, el ADR 0001 saldría de esta tabla y pasaría a la de
modificados (16/7).

| Archivo | Revisión | SHA-256 (commit = working tree) | Nota |
|---|---|---|---|
| `.specify/memory/constitution.md` | `1.0.0-ml` | `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85` | No modificada; no ratificada |
| `constitution.md` | `1.0.0-ml` | `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85` | Espejo byte-idéntico |
| `opencode.json` | `2026-12-11.0` | `FA330A61D1EE98DF2A1537CB7608E5CD1E8CEEA1513E81C6814E96516E53F114` | Sin cambios; D07 abierta |
| `docs/standards/estados-y-transiciones.md` | `2026-12-11.0` | `A15B80BEE7299852A225492C02F4D5E10CC2B4AAF3FEF4C56F55BAF816C3B4D9` | Sin cambios |
| `docs/adr/0001-record-architecture-decisions.md` | `2026-12-11.0` | `CD6B31C5B84315D093EF6FD7AEE649ECC8C88D01D461BCAD74902C802D290FAF` | `Accepted` con observación; alternativa A lo mantiene aquí |
| `.github/ISSUE_TEMPLATE/bug_report.yml` | `2026-12-11.0` | `71194362AFD944A9B009A798D77BD02AE3C78B7297036C03A793427E462B712F` | Sin cambios |
| `.github/ISSUE_TEMPLATE/config.yml` | `2026-12-11.0` | `20460C229BB8DFBC2EC10B7CF7374D267BCE51417F3F933285F2DDD22CFFFBCF` | Sin cambios |
| `.gitattributes` | `2026-12-11.0` | `3B7D995599C9526F91508B448D997191E34F2CC552C84387929918B852C2F43A` | Sin cambios |

### SHA-256 de `memoria.md`

No puede fijarse dentro de sí mismo: cualquier edición cambia el valor. El
valor final se calcula externamente al cierre y se reporta en la entrega. Cualquier
edición posterior lo invalida.

### Hashes que deben recalcularse si se edita

- `README.md`, `SECURITY.md`, `CHANGELOG.md`, `CONTRIBUTING.md`,
  `docs/index.md`, `docs/adr/README.md`, `docs/trazabilidad-constitucion.md`,
  `specs/README.md` y `memoria.md`.
- `docs/maps-pendiente.md` y los tres archivos de
  `specs/000-arquitectura-base/`.
- `.github/workflows/docs-ci.yml`, si se edita.
- `docs/adr/0001-record-architecture-decisions.md`, solo si se elige la
  alternativa B.
- Cualquier otro archivo que se edite durante la aplicación.

### Validaciones locales ejecutadas en `2026-12-11.2`

Herramientas: Windows, Git Bash 5.3.15, Python 3.13.14, PyYAML 6.0.3, Node
24.18.1. No se instalaron dependencias.

| Validación | Resultado | Alcance |
|---|---|---|
| `git status --porcelain` | 15 modificados, 0 eliminados, 5 archivos nuevos | Working tree frente a `65ea9d5` |
| JSON / YAML / TOML | Rastreados: 1 / 3 / 1 válidos. Working tree: 1 / 4 / 1 | Rastreados (23) vs working tree (28); el workflow solo cuenta en el segundo |
| UTF-8 sin BOM | Rastreados: 21 válidos. Working tree: 26 válidos | Texto rastreado vs texto del working tree, incluidos los 5 nuevos |
| Enlaces internos | 0 rotos en 20 Markdown (16 rastreados + 4 nuevos) | Existencia de destino; anclas no verificadas |
| Espejo constitucional | Byte-idéntico: `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85` | `constitution.md` vs `.specify/memory/constitution.md` |
| Markdown estructural (MD001/009/010/022/031/032/040/047) | 0 hallazgos | 20 Markdown (run 48896426896 en 24b7670; run 48900311452 en ca7cc30) |
| Workflow CI ejecutado | **Success** (run 48896426896 en 24b7670; run 48900311452 en ca7cc30); 11 pasos sin fallos | `.github/workflows/docs-ci.yml` |
| Scripts Bash del workflow | 5/5 devuelven 0: JSON/YAML/TOML, UTF-8, enlaces, espejo y sintaxis Python | Ejecutados en GitHub Actions (ubuntu-latest) |
| Versiones fijadas | Python 3.13.14 y Node 24.18.1 existen; PyYAML 6.0.3 en PyPI; markdownlint-cli2 0.24.2 en npm | Verificado por API el 2026-12-11 |
| PII en los 5 archivos nuevos | 0 coincidencias con correo, teléfono, CURP, RFC, claves AWS, tokens y clave privada | `.github/workflows/docs-ci.yml`, `docs/maps-pendiente.md` y los tres de `specs/000-arquitectura-base/` |
| Pruebas de producto / CI | **No ejecutadas** | No hay código, pruebas ni evaluación de comportamiento |

El workflow CI se ejecutó en GitHub Actions con resultado **success** en ambas publicaciones; no se
declara PASS de producto. Las validaciones locales de documentación
permanecen como referencia; la evidencia de CI actual es el run 48900311452 (commit ca7cc30); la ejecución histórica en 24b7670 fue run 48896426896.

## 8. Decisiones y estado de aprobación

- **Decisiones aprobadas:** ninguna.
- **D01–D18:** sin cambios, todas `propuesto` y con aprobador
  `PENDIENTE_DE_DESIGNAR`. D07 y D12 no se modifican.
- **Constitución y AGENTS:** `PENDIENTE_RATIFICACION`; no se ratificaron.
- **Autoridades humanas:** no designadas por inferencia.
- **ADR 0001:** alternativa A recomendada: conserva `Accepted` con la
  observación registrada; no hay acta verificable. La alternativa B no se elige.
- **H-01:** pendiente (ratificación y autoridades).
- **H-02:** pendiente (D07 y endurecimiento técnico); no bloquea por sí solo el
  PR documental, pero la autorización de publicación es un acto humano separado.
- **CI-01:** requisito académico adicional, fuera de R01; **cumplido**.
  Workflow ejecutado con éxito en run 48900311452 (commit ca7cc30, rama
  review/initial-governance-2026-12-11). 11 pasos sin fallos: Markdown,
  JSON, YAML, TOML, enlaces, espejo, sintaxis Python. No altera el
  resultado histórico 3/5. Ejecución histórica previa: run 48896426896 en commit 24b7670.
- **Maps:** pendiente de proveedor, API y contrato; no se asigna ID D01–D18.
- **Gates:** PR documental, ratificación e implementación son actos separados.

## 9. Controles y riesgos abiertos

- Controles existentes e inexistentes: ver
  `docs/trazabilidad-constitucion.md`.
- **CI-01:** requisito académico adicional; **workflow ejecutado con éxito**
  (run 48900311452, commit ca7cc30). 11 pasos validan: Markdown (MD001/009/010/
  022/031/032/040/047), JSON, YAML, TOML, enlaces internos, espejo constitucional,
  sintaxis Python. **No ejecuta lint, pruebas ni evaluación de comportamiento**;
  D12 sigue pendiente para controles adicionales. Ejecución histórica: run 48896426896 en commit 24b7670.
- Sin auditoría exhaustiva del historial Git; el commit `65ea9d5` contiene un
  nombre personal en `memoria.md` líneas 81 y 85. Los 5 archivos nuevos se
  examinaron con patrones de PII el 2026-12-11: 0 coincidencias.
- Sin `LICENSE` (D14), sin `uv.lock` (D13) y sin entorno reproducible
  verificado.
- `.python-version` local; si se exige reproducibilidad estricta, decidir su
  versionado.
- Sin contrato ML–Backend de producto (D08).
- Sin proveedor, API ni contrato de Maps.
- Sin agentes ni skills; la configuración read-only es una propuesta.
- D12 sigue `propuesto`; no se usa para diferir el CI obligatorio.

## 10. Próximo paso

El CI obligatorio (CI-01) se ejecutó con éxito en run 48896426896 (commit
24b7670). Próximos pasos:

1. **Resolver D12** para fijar controles adicionales (Gitleaks, pytest, ruff,
   mypy, pip-audit, SBOM). El workflow actual valida documentación y sintaxis;
   **no ejecuta lint, pruebas ni evaluación de comportamiento**.
2. Revisar la arquitectura base y resolver D08–D10 (contrato ML–Backend, datos
   y PII, modelo/features/métricas/baseline) antes de escribir la primera spec
   funcional.
3. Cualquier commit en la rama de revisión requiere autorización humana
   explícita; esta tarea no la otorga.

Gates separados: (1) PR documental con CI-01 ejecutado y aprobado (cumplido);
(2) ratificación de Constitución y AGENTS con acta, versión y aprobadores
identificables; (3) implementación o entrenamiento con spec aprobada y
autorización humana separada. La aprobación del PR no ratifica ni autoriza
implementación.
