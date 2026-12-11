# Especificaciones (SDD)

`specs/` es la **fuente de verdad** del proyecto. Ninguna funcionalidad se
implementa sin una especificación aprobada.

## Estructura

```
specs/
└── NNN-slug/
    ├── spec.md      # problema, requisitos y criterios de aceptación
    ├── plan.md      # enfoque técnico y fases
    └── tasks.md     # tareas verificables
```

- `NNN`: número secuencial (`001`, `002`, ...).
- `slug`: nombre corto en minúsculas y guiones (`ingesta-datos`, `api-prediccion`).

## Ciclo de vida

| Estado | Significado |
|---|---|
| `draft` | En redacción; no habilita implementación |
| `review` | En revisión por el equipo |
| `approved` | Aprobada; habilita implementación |
| `implemented` | Implementada y verificada |

## Contenido mínimo de `spec.md`

1. Problema y contexto.
2. Objetivos y no objetivos.
3. Requisitos funcionales.
4. Requisitos no funcionales (rendimiento, seguridad, privacidad).
5. Criterios de aceptación verificables.
6. Riesgos y dependencias.
7. Plan de pruebas.

## Reglas

- Sin código sin especificación aprobada.
- Todo cambio de alcance actualiza la especificación en el mismo PR.
- Las decisiones técnicas relevantes se enlazan a un ADR en `docs/adr/`.
- No incluir secretos, credenciales ni datos personales.
- Las especificaciones son documentos versionados; no se sobrescriben sin
  justificación.

## Estado actual

Fase 1.9: solo se establece el proceso. Las especificaciones definitivas se
redactan en la Fase 2.
