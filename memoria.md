# Memoria de trabajo — Rutitas ML

**Estado:** Fase 2.2 — núcleo de gobernanza. Constitución y AGENTS propuestos, **no ratificados**.

**Alcance:** componente ML únicamente. No rige Móvil ni Backend.

**Fuente canónica propuesta:** `.specify/memory/constitution.md`; espejo `constitution.md`.

## 1. Antecedentes: Fase 1.9 — scaffolding

- Se creó el scaffolding documental del repositorio: `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `pyproject.toml`, `.python-version`, `.gitattributes`, `docs/index.md`, `docs/adr/README.md`, `docs/adr/0001-record-architecture-decisions.md`, `specs/README.md`, plantillas de issues y pull request. `.gitignore` ya existía.
- El repositorio no tiene commits; `main` no tiene HEAD. Los archivos permanecen sin versionar.
- No se instalaron dependencias, no se creó código, modelos, datasets, pipelines, workflows ni `LICENSE`.
- Python objetivo: 3.13.14; `uv` disponible; `.venv` aislado sólo con `pip`; sin `uv.lock`.

## 2. Fase 2.1 — auditoría comparativa (solo lectura)

### Repositorios verificados por remoto

| Proyecto | Ruta | Remoto | Rama auditada | HEAD | Archivos versionados |
|---|---|---|---|---|---|
| Android | `C:\Repositorios\Rutitas_App` | `rutitasrutitas-eng/Rutitas_App` | `feature/android-push001-simulated` | `4a4134c` | 222 |
| Backend | `C:\Repositorios\Rutitas_BackEnd` | `rutitasrutitas-eng/Rutitas_BackEnd` | `feature/backend-recurring-functional-01` | `24c678c` | 468 |
| ML | `C:\Repositorios\RutitasML` | `rutitasrutitas-eng/rutitas-ml` | `main` | sin commits | 0 |

### Hallazgos de gobernanza

- Convención real: `constitution.md` + `.specify/memory/constitution.md` (espejo exacto); `AGENTS.md`; `opencode.json`; `memoria.md`; `.opencode/agents/` (5); `.opencode/skills/` (5); `specs/000-arquitectura-base/{spec,plan,task}.md`; `docs/standards/estados-y-transiciones.md`; `docs/decisiones-pendientes.md`; `docs/trazabilidad-constitucion.md`.
- Las constituciones de Móvil y Backend siguen `PENDIENTE_RATIFICACION` tanto en la rama de trabajo como en `main`.
- `opencode.json` es byte-idéntico entre Móvil y Backend (SHA-256 `49D886F11FD7D3506A1CCDC261C61DAF29A8D7E149BE20AE4F55EF0B7BC13601`); el estándar de estados también (`6F1A2DC5161D9EDFB93FB8C79B1C1046BCE9430B7E5A150CE4C9094890EDB2E2`).
- No existen en Móvil/Backend: `constitution/`, `memory/`, `agents/`, `tasks/`, `ADR/`, `qa/`, `docs/adr/`. `skills/` y `subagentes/` son índices README.
- Móvil: 4 paquetes de specs, 17 archivos; Backend: 25 carpetas, 175 archivos. Inconsistencia `task.md` vs `tasks.md`.
- QA: Móvil 81 coincidencias; Backend 281. No se ejecutaron pruebas en esta auditoría.
- Backend tiene contrato ML-04 de laboratorio (`POST /api/v1/recommendations/routes`, `recommendRoutesMl04Lab`, fixture `ML04_PUBLIC_FIXTURE_V1`); no es contrato de producto.
- No hay ADR central, roadmap formal, Dependabot, CodeQL ni SBOM en Móvil/Backend. ML ya tiene `docs/adr/`, `CONTRIBUTING.md`, `SECURITY.md` y `CHANGELOG.md`.
- Duplicidad de Backend detectada: `C:\Repositorios\RutitasBackend` pertenece a `Shaggy1789/RutitasBackend`; el oficial es `rutitasrutitas-eng/Rutitas_BackEnd`.

### Evidencia de no modificación

- Móvil y Backend: `git status --porcelain` sin entradas al cierre de la auditoría.
- No se instalaron dependencias, no se ejecutó Azure, no se accedió a secretos, no se hicieron commits ni push.

## 3. Fase 2.2 — núcleo de gobernanza

### Archivos creados (autorizados)

- `.specify/memory/constitution.md` (fuente canónica candidata)
- `constitution.md` (espejo byte-idéntico)
- `AGENTS.md`
- `opencode.json`
- `memoria.md`
- `docs/standards/estados-y-transiciones.md`
- `docs/decisiones-pendientes.md`
- `docs/trazabilidad-constitucion.md`

### Contenido y decisiones de la fase

- Constitución `1.0.0-ml`, estado `PENDIENTE_RATIFICACION`, decisión `propuesto`. Adapta P01–P13 a ML: SDD, trazabilidad, datos, privacidad, reproducibilidad, baseline y leakage, versionado de modelos, seguridad, agentes, costo $0 MXN y prohibición de Azure sin autorización.
- `AGENTS.md` conserva las 14 secciones del patrón compartido, adaptadas a ML. Usa `tasks.md` plural como convención propuesta (D04 sigue abierta); no impone la restricción académica de Móvil/Backend.
- `opencode.json`: agente primario `build` con `edit`/`bash` en `ask`; `plan` de solo lectura; `external_directory` en `deny`; `webfetch`, `websearch` y `task` en `ask`. No se crearon agentes ni skills.
- Estándar de estados: cuatro ejes independientes, mismos valores y transiciones que el estándar compartido.
- Decisiones pendientes: D01–D18 conservadas, todas `propuesto`, aprobador `PENDIENTE_DE_DESIGNAR`.
- Trazabilidad: P01–P13 mapeados a archivos/controles; se declara lo que no existe.

### Verificación de cierre

- Espejo byte-idéntico: SHA-256 `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85` para ambos.
- `opencode.json`: sintaxis JSON válida (verificada con parser).
- Archivos nuevos: UTF-8 sin BOM.
- En esta fase sólo se crearon los ocho archivos autorizados; los archivos de Fase 1.9 permanecen sin cambios.
- Android/Backend: sin cambios; no se modificó ningún archivo fuera de ML.
- No se creó código, modelos, datasets, pipelines, agentes, skills, workflows ni LICENSE.
- No se instalaron dependencias, no se consumió Azure, no se accedió a secretos, no se hicieron commits ni push.
- No se ratificó la Constitución.

## 4. Decisiones, pendientes y propuestas

- **Decisiones aprobadas:** ninguna.
- **Decisiones pendientes:** D01–D18 en `docs/decisiones-pendientes.md`.
- **Propuestas no vinculantes:** las recomendaciones de la tabla de decisiones y el diseño de gobernanza de Fase 2.1.
- **Pendiente inmediato:** revisión y aprobación de Byron. No avanzar a agentes, skills ni fases posteriores.

## 5. Próximo paso

Byron revisa la Constitución, AGENTS, configuración y documentos de la Fase 2.2. Si aprueba, se registra la ratificación con versión, fecha, aprobadores y acta. Si solicita cambios, se ajustan los archivos autorizados y se actualiza esta memoria.
