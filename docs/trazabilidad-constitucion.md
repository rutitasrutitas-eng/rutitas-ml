# Trazabilidad de la Constitución — Rutitas ML

Este documento relaciona los principios P01–P13 de la Constitución candidata
de ML con artefactos y controles verificables. **No acredita ratificación,
implementación ni cumplimiento.** La Constitución sigue en
`PENDIENTE_RATIFICACION` y varias rutas son propuestas o están pendientes de
creación.

**Alcance de la Fase 2.2:** este mapa acredita gobernanza documental, no
cumplimiento funcional. La trazabilidad requisito→prueba, las pruebas, las data
cards, las model cards, el baseline y las métricas corresponden a fases
posteriores y no se clasifican como defectos de la Fase 2.2. Su ausencia se
registra para no declararlos como existentes.

## Origen y alcance

La candidata adapta el patrón de gobernanza verificado en `Rutitas_App` y
`Rutitas_BackEnd`: Constitución canónica con espejo exacto, `AGENTS.md`, cuatro
ejes de estado, decisiones pendientes, memoria factual y límites de agentes. No
copia decisiones técnicas de esos proyectos. La auditoría de Fase 2.1 se
realizó en solo lectura.

- Fuente canónica propuesta: `../.specify/memory/constitution.md`.
- Espejo: `../constitution.md` (byte-idéntico; SHA-256
  `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85`).
- Estado: `PENDIENTE_RATIFICACION` / decisión `propuesto`.
- Revisión documental: `2026-12-11.2` (auditorías R01–R05 y preparación técnica; sin commit).

## Mapa principio → artefacto/control

| Principio | Artefacto o control verificable | Ubicación | Estado actual (2026-12-11) |
|---|---|---|---|
| P01 Especificar cambios | Spec aprobada + autorización humana separada | `specs/README.md`; `AGENTS.md` §4 y §5; `specs/NNN/spec.md` futuro | Documentado; no existe spec funcional; la arquitectura base es una propuesta documental |
| P02 Trazabilidad | Mapa de principios, criterios y registro de versiones | `docs/trazabilidad-constitucion.md`; `memoria.md` §7 | Parcial de gobernanza: mapa y registro; la trazabilidad requisito→prueba corresponde a la fase de especificación e implementación |
| P03 Arquitectura proporcional | Registro ADR y plan de arquitectura | `docs/adr/`; `specs/000-arquitectura-base/plan.md` | Parcial: registro ADR y plan documental existen; no hay implementación |
| P04 Contratos | Contrato ML–Backend, contratos de datos y Maps | Spec/contrato futuro; D08; `docs/maps-pendiente.md` | No implementado; ML-04 es referencia de laboratorio y Maps no tiene proveedor/API definidos |
| P05 Integridad y fuente de registro | Data card, splits y registro de artefactos | Spec/data card futuras; D09, D11, D16 | Diferido a la fase de datos: data card, splits y registro de artefactos |
| P06 Seguridad por diseño | Política, `.gitignore` y permisos locales | `SECURITY.md`; `opencode.json`; `.gitignore` | Parcial: política y permisos; CI ejecutado (run 48900311452 en ca7cc30); workflow creado |
| P07 Datos y privacidad | Data card y revisión de PII | Spec/data card futuras; D09 | No implementado; no hay datos ni data card |
| P08 Evaluación honesta y sin leakage | Protocolo de evaluación, baseline y split | Spec 001 futura; D10 | Diferido a la fase de modelado: baseline, split y evaluación |
| P09 Verificación y evidencia | Proceso de evidencia y criterios de aceptación | `specs/README.md`; `memoria.md` | Parcial: proceso documentado; las pruebas de producto se ejecutan en fases posteriores |
| P10 Automatización de calidad | Workflow de CI obligatorio; controles adicionales | `.github/workflows/docs-ci.yml` (ejecutado: run 48900311452 en ca7cc30, success); `pyproject.toml`; D12 | **Cumplido:** workflow ejecutado en run 48900311452 (commit ca7cc30). 11 pasos: Markdown (MD001/009/010/022/031/032/040/047), JSON, YAML, TOML, enlaces, espejo, sintaxis Python. No ejecuta lint, pruebas ni comportamiento. D12 decide controles adicionales, no la obligación de CI. Ejecución histórica: run 48896426896 en commit 24b7670. |
| P11 Entornos y costo | Presupuesto $0 MXN y prohibición de Azure | `README.md`; `docs/index.md`; P11 | Documentado; no hay entorno operativo ni gasto |
| P12 Agentes controlados | Permisos, propuesta de bloqueo y revisores read-only | `AGENTS.md` §10; `opencode.json`; D07 | Parcial: reglas y permisos vigentes; agentes no creados |
| P13 Modelos y artefactos versionados | Registro de modelos y checksums; versiones documentales | P13; D11, D16; `memoria.md` §7; ADR 0001 | Diferido para modelos; el registro documental existe |

## Controles existentes (con evidencia)

| Control | Evidencia | Alcance |
|---|---|---|
| Espejo constitucional | SHA-256 idéntico `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85` | Constitución |
| Sintaxis de OpenCode | `opencode debug config` (2.4.2), `default_agent=build` | `opencode.json` |
| Mínimo privilegio | `external_directory: deny`; `plan` con todo en `deny` | Agentes |
| Ignorado de secretos y artefactos | `.gitignore` líneas 65–101 (ML) y 103–119 (secretos) | Repositorio |
| Escaneo de secretos | 2026-12-11: 23 archivos rastreados (commit y working tree), patrones de alta señal, 0 coincidencias; no exhaustivo | Publicación inicial |
| Revisión de información personal | 2026-12-11: 23 archivos rastreados; nombre personal en `memoria.md` líneas 81/85 del commit `65ea9d5`, ausente en working tree. Los 5 archivos nuevos se examinaron con patrones de PII: 0 coincidencias. No se afirma ausencia total | Publicación inicial y revisión `.2` |
| Auditoría del historial Git | No exhaustiva; solo commit raíz `65ea9d5`; sin conclusión sobre todo el historial | Publicación inicial |
| Estados canónicos | `docs/standards/estados-y-transiciones.md` | Documentos |
| Registro de decisiones | D01–D18 con estado y aprobador pendiente | Gobernanza |
| Bitácora y versiones | `memoria.md` §7 | Documentos |
| Arquitectura base documental | `specs/000-arquitectura-base/{spec,plan,tasks}.md` | Documentos |
| Workflow de CI ejecutado | `.github/workflows/docs-ci.yml`; **success** (run 48900311452 en ca7cc30; run 48896426896 en 24b7670); 11 pasos: Markdown, JSON, YAML, TOML, enlaces, espejo, sintaxis Python; sin lint/pruebas | CI |
| Publicación aislada | Rama de revisión; `main` no existe | Git |

## Controles que no existen

Estos controles corresponden a capacidades aún no autorizadas o a fases
posteriores. Se registran para no declararlos existentes, no como defectos de la
Fase 2.2. El workflow de CI obligatorio se ejecutó con éxito (run 48900311452 en ca7cc30);
no bloquea el gate documental.

- Gitleaks, SBOM, auditoría de dependencias, pruebas y cobertura.
  El workflow de CI está **creado y ejecutado con éxito** (run 48900311452 en ca7cc30; run 48896426896 en 24b7670).
- Dataset, data card, model card, baseline, métricas y registro de modelos.
- Contrato ML–Backend de producto.
- Integración de Maps: proveedor, API y contrato sin definir; ver
  `docs/maps-pendiente.md`.
- Agentes y skills.
- Ratificación de Constitución y AGENTS.
- `LICENSE`, `uv.lock`, código y entorno reproducible verificado.
- Escaneo automatizado de secretos o de dependencias.

## Auditorías R01–R05 y hallazgos H-01–H-05 (2026-12-11)

Referencia auditada: `65ea9d5`. R01–R05 identifican las auditorías originales.
El informe original de R01 **no está incorporado al repositorio**: no se
conservan citas literales ni severidades originales, y no se inventan.

### Hallazgos originales de R01 conservados como R01-1…R01-5

Las descripciones siguientes son temáticas y fieles al alcance consolidado; **no
son citas literales**. La correspondencia con H-01–H-05 es 1:1 por tema, pero no
puede contrastarse contra el informe original ausente.

| ID | Descripción conservada (no literal) | Consolidado | Correspondencia |
|---|---|---|---|
| R01-1 | Ratificación de Constitución y AGENTS, y designación de autoridades humanas pendientes | H-01 | 1:1 por tema; no verificable contra el original |
| R01-2 | Permisos de agentes y ausencia de bloqueo explícito de publicación | H-02 | 1:1 por tema; no verificable contra el original |
| R01-3 | Inconsistencias de coherencia entre documentos de gobernanza | H-03 | 1:1 por tema; no verificable contra el original |
| R01-4 | Preparación técnica y controles ausentes o no evidenciados | H-04 | 1:1 por tema; no verificable contra el original |
| R01-5 | Memoria y registro de versiones y hashes incompletos | H-05 | 1:1 por tema; no verificable contra el original |

Si el informe original se incorpora, esta tabla debe contrastarse y corregirse.

| ID | Hallazgo consolidado | Origen | Estado |
|---|---|---|---|
| H-01 | Ratificación y autoridades humanas pendientes | R01-1 | Pendiente (gate humano) |
| H-02 | Permisos de agentes y bloqueo de publicación | R01-2 | Pendiente: D07 abierta; endurecimiento no aplicado; la publicación es un acto humano separado |
| H-03 | Coherencia documental | R01-3 | Atendido documentalmente; ADR 0001 con alternativa A recomendada, sin cambio |
| H-04 | Preparación técnica y controles | R01-4 | Atendido documentalmente en su alcance histórico; CI-01 es un requisito académico adicional, fuera de R01, **cumplido (run 48900311452 en ca7cc30)** |
| H-05 | Memoria y versiones documentales | R01-5 | Atendido documentalmente; SHA actualizados al cierre de `2026-12-11.2` |

**Resultado histórico:** 3/5 atendidos (H-03, H-04, H-05); 2/5 pendientes
(H-01, H-02). CI-01 no forma parte de los cinco hallazgos de R01 y no altera
este resultado; es un requisito académico adicional y sigue pendiente.

### CI-01 — requisito académico adicional (cumplido)

CI-01 no es uno de los cinco hallazgos históricos de R01 y no modifica el
resultado 3/5. Es un requisito académico adicional.

GitHub Actions debe ejecutarse en cada push y pull request, tanto para cambios
documentales como de implementación. El workflow se ejecutó con éxito en
**run 48900311452** (commit `ca7cc30`, rama `review/initial-governance-2026-12-11`,
fecha 2026-12-11). 11 pasos finalizaron correctamente: Markdown (MD001/009/010/
022/031/032/040/047), JSON, YAML, TOML, enlaces internos, espejo constitucional,
sintaxis Python. La excepción a `AGENTS.md` §13 fue autorizada el 2026-12-11 y se
limita a `.github/workflows/docs-ci.yml`. D12 sigue `propuesto` y decide
controles adicionales, no la obligación de CI. La opción "ninguno" de D12 es
incompatible con este requisito y debe resolverse por decisión humana; esta
revisión no modifica D12. Ejecución histórica previa: run 48896426896 en commit 24b7670.

El workflow actual valida documentación y sintaxis Python. **No ejecuta lint,
pruebas ni evaluación de comportamiento del código.** Antes de aceptar código
deben definirse lint y pruebas (D12).

## Verificación de coherencia

- El espejo `constitution.md` es byte-idéntico a `.specify/memory/constitution.md`; SHA-256 `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85`.
- El estándar conserva los cuatro ejes independientes y sus transiciones.
- `specs/README.md` usa los mismos valores y separa aprobación de autorización.
- D01–D18 se conservan sin resolver.
- Las rutas de `specs/000-arquitectura-base` existen como documentos; no se creó
  ningún directorio de implementación (`src/`, `tests/`, `configs/`, `data/`,
  `models/`, `artifacts/`).

**Pendiente:**

1. **Ratificación:** Constitución y AGENTS con acta, versión y aprobadores
   identificables; no se deriva del PR.
2. **Implementación/entrenamiento:** spec aprobada y autorización humana
   separada; no se deriva de la ratificación.
3. Resolver D01–D18.
4. Elegir la alternativa del ADR 0001; se recomienda A.
5. Definir proveedor, API y contrato de Maps; ver `docs/maps-pendiente.md`.

> **CI-01 cumplido:** run 48900311452 (commit ca7cc30) success; no bloquea el
> gate documental. Ejecución histórica: run 48896426896 en commit 24b7670.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
