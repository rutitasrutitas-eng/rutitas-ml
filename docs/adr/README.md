# Registro de decisiones de arquitectura (ADR)

Un ADR documenta una decisión técnica relevante, su contexto y sus
consecuencias. Los ADRs son inmutables: si una decisión cambia, se crea uno
nuevo que reemplaza al anterior.

## Cuándo crear un ADR

- Cambios de arquitectura, dependencias relevantes o contrato con el Backend.
- Decisiones de datos, seguridad o privacidad.
- Cualquier elección difícil de revertir.

## Formato

Archivo: `NNNN-titulo-en-minusculas.md` (por ejemplo `0002-usar-fastapi.md`).

```markdown
# NNNN — Título

- Estado: Proposed | Accepted | Superseded | Deprecated
- Fecha: YYYY-MM-DD
- Decisores: ...

## Contexto
## Decisión
## Consecuencias
## Alternativas consideradas
```

## Estado de los ADR y los cuatro ejes

Los estados `Proposed | Accepted | Superseded | Deprecated` son un ciclo propio
del registro de ADR; no sustituyen los cuatro ejes canónicos de
`docs/standards/estados-y-transiciones.md`. Un ADR marcado `Accepted` sólo
acredita la declaración registrada en el archivo: no prueba aprobación humana
ni convierte por sí solo una decisión en `aprobado`.

El ADR 0001 declara `Accepted` y `Decisores: equipo RUTITAS ML` desde la Fase
1.9. No existe acta, PR ni registro de aprobación verificable. La declaración
no acredita aprobación humana y no se le atribuyen aprobadores.

Se presentan dos alternativas, sin elegir ni aplicar ninguna:

- **Alternativa A — conservar el documento y registrar la observación
  (recomendada provisionalmente):** el ADR 0001 permanece `Accepted`; la
  observación se registra aquí y en `memoria.md`. Respeta la inmutabilidad y no
  altera el histórico ni el conteo 15/8.
- **Alternativa B — corregir el estado preservando la historia:** el ADR 0001
  pasa a `Proposed` y añade un `Historial de estado` que conserva la
  declaración original `Accepted`. No se atribuyen aprobadores ni actas. Si se
  aplica, el ADR pasa de “sin cambios” a “modificado” y el conteo cambia a
  16/7.

La recomendación provisional es A; la decisión queda pendiente de autorización
humana.

## Índice

| ADR | Estado declarado | Decisión |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Accepted (sin acta; alternativa A recomendada) | Registrar decisiones con ADR |

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
