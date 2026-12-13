# 001 — Tareas: Azure ML Command Job reproducible

- **Decisión:** `propuesto`
- **Ejecución:** `no_iniciado`
- **Verificación:** `no_ejecutada`
- **Tipo:** `—`
- **Fecha:** 2026-12-13
- **Revisión documental:** `2026-12-13.1`

> Tareas para implementar el Azure ML Command Job reproducible. La arquitectura
> base (`specs/000-arquitectura-base/`) y la inferencia standalone son
> prerrequisitos. Cada tarea conserva los cuatro ejes de estado independientes.
> La arquitectura base y esta spec siguen `propuesto` pendientes de aprobación.

## Convención

| Campo | Valor |
|---|---|
| Decisión | `propuesto` |
| Ejecución | `no_iniciado` |
| Verificación | `no_ejecutada` |
| Tipo | `—` |

## Tareas

### T-001-01 — Aprobar la spec y plan del Azure ML Job

- **Propósito:** Revisar y aceptar `spec.md` y `plan.md`.
- **Dependencias:** Ninguna.
- **Prioridad:** Alta.
- **Entregable:** Registro de aprobación humana con fecha y alcance.
- **Comprobación futura:** Acta o registro verificable; no se infiere.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-02 — Resolver decisiones bloqueantes (D08, D09, D11/D16)

- **Propósito:** Definir contrato ML–Backend (D08), datos y licencia (D09), registro y almacenamiento (D11/D16).
- **Dependencias:** T-001-01; acuerdo con Backend, data card, ADR registro.
- **Prioridad:** Alta.
- **Entregable:** Decisiones registradas en `docs/decisiones-pendientes.md` con estado `aprobado`.
- **Comprobación futura:** Decisiones en `aprobado` con acta verificable.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-03 — Crear archivo de entorno Azure ML (inference-env.yml)

- **Propósito:** Definir entorno reproducible para el Command Job (Python 3.13, numpy, click).
- **Dependencias:** T-001-01; D13/D15 (Python 3.13 compatibilidad, lockfile).
- **Prioridad:** Media.
- **Entregable:** `.azureml/environments/inference-env.yml` válido.
- **Comprobación futura:** `az ml environment validate -f .azureml/environments/inference-env.yml` sin errores.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-04 — Crear Command Job YAML (inference-batch.yml)

- **Propósito:** Definir el Command Job reproducible (inputs, outputs, command, environment, compute).
- **Dependencias:** T-001-03; T-001-01.
- **Prioridad:** Alta.
- **Entregable:** `.azureml/jobs/inference-batch.yml` válido.
- **Comprobación futura:** `az ml job validate -f .azureml/jobs/inference-batch.yml` sin errores.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-05 — Preparar datos de prueba y validar hashes

- **Propósito:** Generar `test_data.json` con `reproduce.py`, verificar hashes contra `checksums.json`.
- **Dependencias:** T-001-01; `reproduce.py` funcional.
- **Prioridad:** Media.
- **Entregable:** `output/data/test_data.json` con hash `5bd7823d2dbbdff6f773bc9a35d54ea18b99648bcaaa02e82f365848c1cc3a94`.
- **Comprobación futura:** Hash contenido coincide; `checksums.json` válido.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-06 — Validar Command Job localmente (`azureml:local`)

- **Propósito:** Simular ejecución del job en local sin consumir recursos Azure.
- **Dependencias:** T-001-04; T-001-05; `az ml` CLI configurado.
- **Prioridad:** Alta.
- **Entregable:** Ejecución local exitosa (`az ml job create -f .azureml/jobs/inference-batch.yml --local`).
- **Comprobación futura:** Job completa sin errores; salidas generadas en `./outputs/`.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-07 — Verificar reproducibilidad numérica y hashes

- **Propósito:** Confirmar equivalencia numérica (max \|diff\| ≤ 1e-12) y hashes deterministas.
- **Dependencias:** T-001-06.
- **Prioridad:** Alta.
- **Entregable:** Informe de equivalencia (max \|diff\| ≤ 1e-12) + hashes de salidas reproducibles.
- **Comprobación futura:** `max |pipeline − artifact| ≤ 1e-12`; hashes `predictions.json` deterministas entre runs.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-08 — Autorización humana de implementación en Azure

- **Propósito:** Obtener autorización explícita para ejecutar en Azure ML (presupuesto, cuota, recursos).
- **Dependencias:** T-001-07; T-001-01; presupuesto y cuota confirmados.
- **Prioridad:** Alta (gate humano).
- **Entregable:** Registro de autorización con alcance, presupuesto, cuota, responsable, fecha.
- **Comprobación futura:** Acta o registro verificable; no se infiere.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-09 — Ejecutar Command Job en Azure ML (serverless)

- **Propósito:** Ejecutar el Command Job en Azure ML serverless (Standard_D2as_v4, 2 vCPUs).
- **Dependencias:** T-001-08; presupuesto y cuota confirmados; D08/D09/D11/D16 resueltos o documentados.
- **Prioridad:** Media.
- **Entregable:** Job completado en Azure ML; run ID, métricas, logs, salidas.
- **Comprobación futura:** Job `Completed`; métricas = locales; hashes salidas deterministas; < 10 min.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-10 — Verificar reproducibilidad entre runs Azure ML

- **Propósito:** Ejecutar job 2x en Azure ML y confirmar salidas bit-a-bit idénticas.
- **Dependencias:** T-001-09.
- **Prioridad:** Media.
- **Entregable:** 2 runs con `predictions.json` bit-a-bit idénticos; métricas idénticas.
- **Comprobación futura:** Hashes `predictions.json` idénticos; métricas idénticas; run IDs registrados.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

### T-001-11 — Documentar resultados y actualizar memoria.md

- **Propósito:** Registrar evidencias, runs, hashes, métricas, limitaciones en `memoria.md`.
- **Dependencias:** T-001-10.
- **Prioridad:** Media.
- **Entregable:** `memoria.md` actualizado con § para Azure ML Job (runs, hashes, métricas, limitaciones).
- **Comprobación futura:** `memoria.md` referencia runs, hashes, limitaciones; firma documental.
- **Estado:** decisión `propuesto`; ejecución `no_iniciado`; verificación `no_ejecutada`; tipo `—`.

## Criterios de cierre de la fase

- Spec y plan en `aprobado` con acta verificable.
- Decisiones D08, D09, D11/D16 resueltas o riesgos documentados y aceptados.
- Job YAML validado (`az ml job validate`), simulado localmente (`--local`), ejecutado 2x en Azure ML con resultados bit-a-bit idénticos.
- Hashes de salidas deterministas, equivalencia numérica verificada (max \|diff\| ≤ 1e-12).
- Presupuesto y cuota consumidos dentro de límites ($0 incremental, ≤ 6 vCPUs).
- `memoria.md` actualizado con evidencias y limitaciones.
- Sin approvals atribuidos por inferencia; solo actas humanas.
- Sin PASS declarado sin evidencia.

> Revisión documental: 2026-12-13.1 · Motivo: tareas Azure ML reproducible job · Estado: `propuesto` · Ver `memoria.md`.
