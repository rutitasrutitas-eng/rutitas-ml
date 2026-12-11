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

## Índice

| ADR | Estado | Decisión |
|---|---|---|
| [0001](0001-record-architecture-decisions.md) | Accepted | Registrar decisiones con ADR |
