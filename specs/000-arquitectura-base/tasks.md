# 000 — Tareas de arquitectura base

- **Decisión:** `propuesto`
- **Ejecución:** `no_iniciado` (layout y pipeline experimental existen en working tree, pero la arquitectura base no está aprobada)
- **Verificación:** `no_ejecutada`
- **Tipo:** `—`
- **Fecha:** 2026-12-11
- **Revisión documental:** `2026-12-13.1`

> Tareas futuras. El layout y pipeline experimental se implementaron
> (commits 9b1a895 + 77bae1a). Cada tarea conserva los cuatro ejes de estado
> de forma independiente. La arquitectura base sigue propuesto pendiente
> de aprobación humana.

## Convención

| Campo | Valor |
|---|---|
| Decisión | `propuesto` |
| Ejecución | `no_iniciado` |
| Verificación | `no_ejecutada` |
| Tipo | `—` |

## Tareas

### T-000-01 — Aprobar la arquitectura base

- **Propósito:** revisar y aceptar spec.md, plan.md y tasks.md.
- **Dependencias:** ninguna.
- **Prioridad:** alta.
- **Entregable:** registro de aprobación humana con fecha y alcance.
- **Comprobación futura:** acta o registro verificable; no se infiere.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-000-02 — Resolver D08 (contrato ML–Backend)

- **Propósito:** definir modalidad, esquema, auth, versión y latencia.
- **Dependencias:** T-000-01; acuerdo con Backend.
- **Prioridad:** alta.
- **Entregable:** contrato de producto y ADR.
- **Comprobación futura:** contrato validado y ejemplos ejecutados.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-000-03 — Resolver D09 (datos y PII)

- **Propósito:** declarar fuente, licencia, esquema, volumen, retención y PII.
- **Dependencias:** T-000-01.
- **Prioridad:** alta.
- **Entregable:** data card y autorización de uso.
- **Comprobación futura:** revisión de licencia y PII; datos sintéticos o autorizados.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-000-04 — Resolver D10 (modelo, features, métricas y baseline)

- **Propósito:** definir baseline, features, métricas y umbrales.
- **Dependencias:** T-000-02, T-000-03.
- **Prioridad:** alta.
- **Entregable:** spec funcional 001 y protocolo de evaluación.
- **Comprobación futura:** baseline reproducible y métricas con split fijo.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-000-05 — Autorizar el esqueleto del paquete

- **Propósito:** crear src/rutitas_ml/, tests/ y configuración mínima.
- **Dependencias:** T-000-01; autorización humana de implementación.
- **Prioridad:** media.
- **Entregable:** esqueleto sin lógica de negocio.
- **Comprobación futura:** importación, lint y pruebas vacías.
- **Estado:** decisión `propuesto`; ejecución `implementado`; verificación `aprobada`; tipo `real`.
- **Nota:** implementado experimentalmente en commits 9b1a895 + 77bae1a: src/rutitas_ml/ (7 módulos), tests/ (90 pruebas), configs/, reproduce.py, pyproject.toml (package=true, src layout), requirements.txt. La autorización formal de T-000-01 sigue pendiente.

### T-000-06 — Ejecutar el workflow de CI

- **Propósito:** ejecutar en GitHub Actions la validación de Markdown, JSON, YAML, TOML, enlaces internos, espejo constitucional y sintaxis Python.
- **Dependencias:** .github/workflows/docs-ci.yml creado el 2026-12-11 bajo excepción a AGENTS.md §13; push autorizado (commit 24b7670); D12 para controles adicionales y versiones futuras.
- **Prioridad:** alta.
- **Entregable:** ejecución real registrada — run 48896426896, commit 24b7670, 2026-12-11, success.
- **Comprobación futura:** run sin fallos y hallazgos corregidos; no se declara verde sin ejecución.
- **Estado:** decisión `propuesto`; ejecución `implementado`; verificación `aprobada`; tipo `real`.
- **Nota:** la creación del workflow está completada y el archivo está rastreado en commit 24b7670. La ejecución se completó con éxito (11 pasos) en dos runs: 48896426896 (commit 24b7670) y 48900311452 (commit ca7cc30). La tarea queda en estado implementado/aprobada para la ejecución del CI obligatorio; controles adicionales (lint, pruebas) quedan en D12.

### T-000-07 — Definir Maps

- **Propósito:** decidir proveedor, API, contrato, costo, licencia y PII.
- **Dependencias:** docs/maps-pendiente.md; autoridad humana.
- **Prioridad:** media.
- **Entregable:** decisión registrada y ADR.
- **Comprobación futura:** contrato documentado y validado.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-000-08 — Preparar la spec funcional 001

- **Propósito:** redactar la primera spec funcional con requisitos y criterios.
- **Dependencias:** T-000-02, T-000-03, T-000-04.
- **Prioridad:** alta.
- **Entregable:** specs/001-*/spec.md propuesta.
- **Comprobación futura:** revisión de diseño y aprobación humana.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.
- **Nota:** existe evidencia experimental de baseline, features, métricas y evaluación (src/rutitas_ml/evaluation/, baseline heurístico, Test AUC 0.5620, Heuristic AUC 0.5921, Δ = -0.0301), pero no hay spec funcional aprobada. D08–D10 siguen abiertas.

## Criterios de cierre de la fase documental

- Cuatro ejes registrados en cada tarea.
- Dependencias explícitas.
- Sin código, datos ni modelos; el workflow de CI existe bajo excepción, está rastreado (commit 24b7670) y se ejecutó con éxito (runs 48896426896, 48900311452). Sin workflows adicionales.
- Layout src/ y pipeline experimental implementados (commits 9b1a895 + 77bae1a); arquitectura base sigue propuesto pendiente de aprobación.
- Sin approvals atribuidos.
- Sin PASS declarado sin evidencia.

> Revisión documental: 2026-12-13.1 · Motivo: arquitectura base a propuesto, PR #2 creado · Estado: propuesto (layout y pipeline implementados experimentalmente) · Ver memoria.md §5.4.
