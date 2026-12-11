# Changelog

Todos los cambios relevantes de este proyecto se documentan aquí.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).
El proyecto no tiene todavía una versión publicada; `pyproject.toml` declara
`0.1.0` como objetivo.

## [Unreleased]

### Added

- Fase 1.9: scaffolding documental (`README.md`, `CONTRIBUTING.md`,
  `SECURITY.md`, `CHANGELOG.md`, `pyproject.toml`, `.gitattributes`,
  `docs/index.md`, `docs/adr/`, `specs/README.md`, plantillas de GitHub).
- Fase 2.2: Constitución ML candidata `1.0.0-ml` y espejo, `AGENTS.md`,
  `opencode.json`, estándar de estados, decisiones D01–D18, trazabilidad y
  `memoria.md`.
- Publicación inicial en la rama `review/initial-governance-2026-12-11`
  (commit `65ea9d5`), no fusionada.
- Workflow de CI `.github/workflows/docs-ci.yml` (creado bajo excepción
  autorizada a `AGENTS.md` §13; no ejecutado): valida Markdown, JSON, YAML,
  TOML, enlaces internos y espejo constitucional, con acciones, Python, Node y
  PyYAML fijados por versión o SHA.

### Changed

- Correcciones de la auditoría independiente R02–R05 (revisión documental
  `2026-12-11.1`): permisos y límites de agentes documentados, revisores de
  solo lectura definidos como propuesta, coherencia de README e índice,
  aclaración de que aprobar una spec no autoriza implementar, controles
  existentes frente a inexistentes y registro de versiones documentales.
- Correcciones de la segunda revisión documental `2026-12-11.2` (auditorías
  R01–R05; hallazgos H-01–H-05): R01 con 3/5 atendidos y 2/5 pendientes,
  separación de escaneo de secretos, información personal y auditoría del
  historial, D07 y D12 sin cambio formal, alternativa A recomendada para el
  ADR 0001 y requisito académico de GitHub Actions para cambios documentales y
  de implementación.
- `README.md` y `docs/index.md` actualizados a Fase 2.2.
- Arquitectura base ML documentada en `specs/000-arquitectura-base/` (spec,
  plan y tasks) y Maps documentado como pendiente en
  `docs/maps-pendiente.md`.
- Observaciones registradas en `docs/decisiones-pendientes.md` sin cambiar el
  estado de ninguna decisión: D12 sigue abierta y la opción «ninguno» no es
  compatible con el requisito académico de CI; Maps no recibe ID por
  inferencia.
- Corrección de la revisión `2026-12-11.2` tras revisión independiente:
  R01-1–R01-5 conservados y mapeados 1:1 por tema a H-01–H-05, MD001 marcado
  como no verificado, excepción de §13 registrada, T-000-06 y secuencia del plan
  ajustadas al workflow existente, conteos separados por alcance, cobertura real
  de CI aclarada y escaneo de PII repetido sobre los 5 archivos nuevos.

### Fixed

- `specs/README.md` alineado con los cuatro ejes canónicos; se eliminó la
  afirmación de que `approved` habilita implementación por sí solo.
- Referencias a `.python-version` aclaradas: es local e ignorado.

### Notes

- Sin modelos, endpoints, datos ni dependencias instaladas. Sin CI ejecutado:
  el workflow está creado y requiere un push o PR autorizado para ejecutarse.
- Constitución y AGENTS siguen `PENDIENTE_RATIFICACION`; D01–D18 sin aprobar.
  D07 y D12 no se modifican.
- `LICENSE` pendiente (D14).
- La corrección del ADR 0001 queda pendiente de elección; se recomienda la
  alternativa A (conservar el documento y registrar la observación).
- Workflow de CI creado: valida Markdown, JSON, YAML, TOML, enlaces internos,
  espejo constitucional y sintaxis Python; no ejecuta lint ni pruebas y no ha
  sido ejecutado.
- Los cambios de esta revisión no tienen commit.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
