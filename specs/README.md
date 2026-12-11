# Especificaciones (SDD)

`specs/` es la fuente de verdad del **comportamiento** del proyecto: qué se
quiere construir y cómo se aceptará. La Constitución prevalece en principios y
`AGENTS.md` en procedimiento. Ninguna funcionalidad se implementa sin una
especificación aprobada **y** una autorización humana de implementación.

## Estructura

```text
specs/
└── NNN-slug/
    ├── spec.md      # problema, requisitos y criterios de aceptación
    ├── plan.md      # enfoque técnico y fases
    └── tasks.md     # tareas verificables (convención propuesta, D04)
```

- `NNN`: número secuencial (`001`, `002`, ...).
- `slug`: nombre corto en minúsculas y guiones (`ingesta-datos`, `api-prediccion`).
- `specs/000-arquitectura-base/` contiene la arquitectura base propuesta:
  [`spec.md`](000-arquitectura-base/spec.md),
  [`plan.md`](000-arquitectura-base/plan.md) y
  [`tasks.md`](000-arquitectura-base/tasks.md).

## Estados canónicos

Toda spec, tarea, dataset, modelo, evaluación o reporte distingue **cuatro ejes
independientes**, definidos en
[`docs/standards/estados-y-transiciones.md`](../docs/standards/estados-y-transiciones.md):

| Eje | Valores |
|---|---|
| Decisión/aprobación | `propuesto`, `en_revision`, `aprobado`, `rechazado`, `supersedido` |
| Ejecución | `no_iniciado`, `en_curso`, `bloqueado`, `implementado`, `liberado` |
| Verificación | `no_ejecutada`, `aprobada`, `fallida`, `bloqueada`, `no_aplica` |
| Tipo | `real`, `experimental`, `simulada`; `—` sin comportamiento |

No se usan estados compuestos (`implementado-no-verificado`) ni se colapsan
ejes. Los cuatro ejes sustituyen cualquier tabla de ciclo de vida propia de
`specs/`.

## Ciclo de vida y autorización

```text
propuesto → en_revision → aprobado
                              │
                              ├─ plan y tasks
                              └─ autorización humana de implementación
                                       │
                                       └─ ejecución: no_iniciado → en_curso → implementado
```

- `decisión=aprobado` significa que la spec fue aceptada; **no** autoriza
  implementar, entrenar ni exponer un modelo.
- La autorización de implementación es un acto humano separado, registrado con
  alcance y evidencia (Constitución §3.1 y P01).
- `ejecución=liberado` exige decisión aprobada, verificación aprobada y
  aprobación de release.

## Contenido mínimo de `spec.md`

1. Problema y contexto.
2. Objetivos y no objetivos.
3. Requisitos funcionales.
4. Requisitos no funcionales (rendimiento, seguridad, privacidad).
5. Criterios de aceptación verificables.
6. Riesgos y dependencias.
7. Plan de pruebas.
8. Datos, métricas, baseline y consideraciones de leakage, cuando aplique.

## Reglas

- Sin código sin especificación aprobada y autorización de implementación.
- Todo cambio de alcance actualiza la especificación en el mismo PR.
- Las decisiones técnicas relevantes se enlazan a un ADR en `docs/adr/`.
- No incluir secretos, credenciales ni datos personales.
- Las especificaciones son documentos versionados; no se sobrescriben sin
  justificación.
- Registrar los cuatro estados en cada tarea o artefacto.

## Estado actual

Fase 2.2: existe la arquitectura base documental en
`specs/000-arquitectura-base/`; no existe ninguna spec funcional ni código. La
primera spec funcional requiere resolver D08–D10 y obtener autorización humana.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
