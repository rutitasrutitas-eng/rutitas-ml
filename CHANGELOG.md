# Changelog

Todos los cambios relevantes de este proyecto se documentan aquí.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/).
El proyecto no tiene todavía una versión publicada; pyproject.toml declara
0.1.0 como objetivo.

## [Unreleased]

### Added

- Fase 1.9: scaffolding documental (README.md, CONTRIBUTING.md,
  SECURITY.md, CHANGELOG.md, pyproject.toml, .gitattributes,
  docs/index.md, docs/adr/, specs/README.md, plantillas de GitHub).
- Fase 2.2: Constitución ML candidata 1.0.0-ml y espejo, AGENTS.md,
  opencode.json, estándar de estados, decisiones D01–D18, trazabilidad y
  memoria.md.
- Publicación inicial en la rama review/initial-governance-2026-12-11
  (commit 65ea9d5), no fusionada.
- Workflow de CI .github/workflows/docs-ci.yml (creado bajo excepción
  autorizada a AGENTS.md §13; ejecutado con éxito en runs 48896426896 y
  48900311452): valida Markdown, JSON, YAML, TOML, enlaces internos y
  espejo constitucional, con acciones, Python, Node y PyYAML fijados por
  versión o SHA.
- Pipeline experimental de recomendación de rutas (commits 9b1a895 +
  77bae1a): código en src/rutitas_ml/ (7 módulos), tests/ (90 pruebas),
  reproduce.py, requirements.txt, pyproject.toml actualizado (package=true,
  src layout). Artefactos: model.json, training_metadata.json,
  evaluation.json, checksums.json. Métricas: Test AUC 0.5620, Heuristic
  AUC 0.5921, Δ = -0.0301.

### Changed

- Correcciones de la auditoría independiente R02–R05 (revisión documental
  2026-12-11.1): permisos y límites de agentes documentados, revisores de
  solo lectura definidos como propuesta, coherencia de README e índice,
  aclaración de que aprobar una spec no autoriza implementar, controles
  existentes frente a inexistentes y registro de versiones documentales.
- Correcciones de la segunda revisión documental 2026-12-11.2 (auditorías
  R01–R05; hallazgos H-01–H-05): R01 con 3/5 atendidos y 2/5 pendientes,
  separación de escaneo de secretos, información personal y auditoría del
  historial, D07 y D12 sin cambio formal, alternativa A recomendada para el
  ADR 0001 y requisito académico de GitHub Actions para cambios documentales
  y de implementación.
- README.md y docs/index.md actualizados a Fase 2.2.
- Arquitectura base ML documentada en specs/000-arquitectura-base/ (spec,
  plan y tasks) y Maps documentado como pendiente en
  docs/maps-pendiente.md.
- Observaciones registradas en docs/decisiones-pendientes.md sin cambiar el
  estado de ninguna decisión: D12 sigue abierta y la opción «ninguno» no es
  compatible con el requisito académico de CI; Maps no recibe ID por
  inferencia.
- Corrección de la revisión 2026-12-11.2 tras revisión independiente:
  R01-1–R01-5 conservados y mapeados 1:1 por tema a H-01–H-05, MD001 marcado
  como no verificado, excepción de §13 registrada, T-000-06 y secuencia del
  plan ajustadas al workflow existente, conteos separados por alcance,
  cobertura real de CI aclarada y escaneo de PII repetido sobre los 5
  archivos nuevos.
- Actualización documental 2026-12-12.1: README.md, CHANGELOG.md,
  docs/index.md, memoria.md, specs/000-arquitectura-base/ y
  docs/decisiones-pendientes.md reflejan el estado real del pipeline
  experimental (métricas, limitaciones, falta de integración runtime con
  Backend, Azure ML solo configuración). No se modifican Constitución ni
  AGENTS.md (PENDIENTE_RATIFICACION).

### Fixed

- specs/README.md alineado con los cuatro ejes canónicos; se eliminó la
  afirmación de que approved habilita implementación por sí solo.
- Referencias a .python-version aclaradas: es local e ignorado.

### Notes

- Pipeline experimental implementado con dataset 100% sintético, modelo
  regresión logística simple, 90 pruebas pasando, reproducción determinista.
- Sin datos reales, sin licencia de datos (D09), sin contrato ML–Backend de
  producto (D08), sin registro de modelos aprobado (D11/D16), sin Azure ML
  runtime (solo tracking URI configurada).
- CI ejecutado con éxito (runs 48896426896, 48900311452, 49045103436): valida
  documentación y sintaxis; no lint, pruebas ni evaluación de comportamiento.
- Constitución y AGENTS siguen PENDIENTE_RATIFICACION; D01–D18 sin aprobar.
  D07 y D12 no se modifican.
- LICENSE pendiente (D14).
- La corrección del ADR 0001 queda pendiente de elección; se recomienda la
  alternativa A (conservar el documento y registrar la observación).
- Workflow de CI creado y ejecutado: valida Markdown, JSON, YAML, TOML,
  enlaces internos, espejo constitucional y sintaxis Python; no ejecuta
  lint ni pruebas.
- Los cambios de la revisión 2026-12-12.1 no tienen commit (working tree).
- Corrección documental 2026-12-13.1: arquitectura base corregida a `propuesto`,
  PR #2 creado (Draft), CI verde.

> Revisión documental: 2026-12-13.1 · Motivo: arquitectura base a propuesto, PR #2 creado · Ver memoria.md §5.4.
