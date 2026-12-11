# 0001 — Registrar decisiones de arquitectura

- Estado: Accepted
- Fecha: 2026-12-11
- Decisores: equipo RUTITAS ML

## Contexto

El proyecto inicia con SDD y DevSecOps, con dos colaboradores y presupuesto
$0 MXN. Las decisiones técnicas necesitan trazabilidad para evitar cambios
implícitos y para que el Backend conozca los contratos acordados.

## Decisión

Toda decisión relevante de arquitectura, datos, seguridad o integración se
documenta como ADR en `docs/adr/`, siguiendo el formato de `README.md`.
Los ADRs se aprueban mediante pull request y no se reescriben: se reemplazan.

## Consecuencias

- Mayor contexto para nuevos colaboradores.
- Historial explícito de por qué se eligió cada solución.
- Coste bajo: un archivo Markdown por decisión.
- Requiere disciplina para registrar decisiones antes de implementarlas.

## Alternativas consideradas

- Documentar solo en el README: descartado por falta de trazabilidad.
- Usar una wiki externa: descartado para mantener todo versionado en Git.
