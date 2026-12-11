# Documentación — RUTITAS ML

Documentación técnica y de gobernanza del componente de machine learning.

## Gobernanza

- [Constitución candidata](../.specify/memory/constitution.md) — fuente canónica propuesta, `PENDIENTE_RATIFICACION`.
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

## Estado

**Fase 2.2 — núcleo de gobernanza.** Constitución y AGENTS propuestos, no
ratificados. Sin modelos, datos ni API. CI obligatorio: workflow creado,
**no ejecutado** (excepción a `AGENTS.md` §13 autorizada el 2026-12-11,
limitada a `.github/workflows/docs-ci.yml`). Valida documentación y sintaxis; no
lint ni pruebas. D01–D18 siguen abiertas.

Auditorías R01–R05; hallazgos H-01–H-05: 3/5 atendidos, 2/5 pendientes.
CI-01 (GitHub Actions) es un requisito académico adicional, no uno de los cinco
hallazgos, y sigue pendiente y bloqueante para el gate documental.

## Presupuesto

Desarrollo con **$0 MXN**: entrenamiento local y GitHub Free. Sin Azure ni
servicios de pago sin autorización humana expresa.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
