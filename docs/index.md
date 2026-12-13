# Documentación — RUTITAS ML

Documentación técnica y de gobernanza del componente de machine learning.

## Gobernanza

- [Constitución candidata](../.specify/memory/constitution.md) — fuente canónica propuesta, PENDIENTE_RATIFICACION.
- [AGENTS.md](../AGENTS.md) — procedimiento local y límites de agentes.
- [Memoria](../memoria.md) — bitácora factual e índice de versiones documentales.
- [Estados y transiciones](standards/estados-y-transiciones.md) — cuatro ejes canónicos.
- [Decisiones pendientes](decisiones-pendientes.md) — D01–D18 sin aprobar.
- [Trazabilidad de la Constitución](trazabilidad-constitucion.md) — P01–P13 → artefactos y controles.

## Documentación

- [Especificaciones SDD](../specs/README.md) — comportamiento y criterios de aceptación.
- [Arquitectura base ML](../specs/000-arquitectura-base/spec.md) — arquitectura conceptual propuesta.
- [ADRs](adr/README.md) — decisiones de arquitectura.
- [Maps pendiente](maps-pendiente.md) — proveedor, API y contrato sin definir.
- [Contribuir](../CONTRIBUTING.md) — flujo de trabajo y Definition of Done.
- [Seguridad](../SECURITY.md) — reporte de vulnerabilidades y prácticas.

## Implementación experimental

- [Código fuente](../src/rutitas_ml/) — pipeline experimental: data, features, training, evaluation, inference, registry, common.
- [Pruebas](../tests/) — 90 pruebas unitarias e integración (pasan).
- [Reproducción](../reproduce.py) — script determinista, seeds fijas.
- **Artefactos** (generados localmente en output/, no versionados) — model.json, training_metadata.json, evaluation.json, checksums.json (generados localmente, no versionados).

## Estado

**Fase 2.2 — núcleo de gobernanza + implementación experimental.** Constitución y AGENTS propuestos, no ratificados.
Pipeline experimental completo en rama feature/ml-pipeline-artifact-fix (commits 9b1a895 + 77bae1a).
Métricas reproducibles: Test AUC 0.5620 | Heuristic AUC 0.5921 | Δ = -0.0301 (modelo pierde vs. baseline).
Limitaciones: dataset 100% sintético (D09), modelo simple sin selección (D10), sin contrato ML–Backend de producto (D08),
sin registro aprobado (D11/D16), Azure ML solo tracking URI configurada (sin compute/endpoints/jobs).
CI obligatorio: workflow creado y ejecutado con éxito (runs 48896426896, 48900311452, 11 pasos, success).
Valida documentación y sintaxis; no lint, pruebas ni comportamiento. D01–D18 siguen abiertas.

Auditorías R01–R05; hallazgos H-01–H-05: 3/5 atendidos, 2/5 pendientes.
CI-01 (GitHub Actions) requisito académico adicional: cumplido (workflow ejecutado).

## Presupuesto

Desarrollo con 0 MXN: entrenamiento local y GitHub Free. Sin Azure ni
servicios de pago sin autorización humana expresa. MLflow tracking URI
configurada por Azure (westus), sin compute instances, clusters, endpoints ni jobs creados.

> Revisión documental: 2026-12-12.1 · Motivo: actualización a estado real del pipeline experimental · Ver memoria.md.
