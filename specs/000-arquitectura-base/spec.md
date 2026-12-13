# 000 — Arquitectura base del componente ML

- **Decisión:** `propuesto`
- **Ejecución:** `no_iniciado` (layout y pipeline experimental existen en working tree, pero la arquitectura base no está aprobada)
- **Verificación:** `no_ejecutada`
- **Tipo:** `—`
- **Fecha:** 2026-12-11
- **Revisión documental:** `2026-12-12.1`

> Documento conceptual. La arquitectura base se propuso y su layout se implementó
> experimentalmente (commits 9b1a895 + 77bae1a). No autoriza entrenamiento con datos
> reales, despliegue ni consumo de Azure. No selecciona algoritmo, proveedor de mapas
> ni contrato de producto. Decisiones D08–D18 siguen propuestas.

## 1. Problema y contexto

El componente ML de Rutitas necesita una estructura técnica y documental común
antes de escribir código funcional. Hoy existen gobernanza, decisiones
pendientes y documentación, pero no una arquitectura base aprobada ni una
especificación funcional.

Esta spec define los límites, componentes conceptuales, interfaces y criterios
documentales mínimos para iniciar trabajo funcional en una fase autorizada. No
define el comportamiento del producto ni los requisitos de negocio del Backend.

## 2. Objetivos

- Delimitar responsabilidades del componente ML frente a Móvil y Backend.
- Definir un pipeline conceptual: ingesta, validación, features, entrenamiento,
  evaluación, empaquetado, inferencia y registro.
- Establecer contratos mínimos y sus dependencias de decisión.
- Fijar una estrategia de reproducibilidad, seguridad y evidencia proporcional
  al presupuesto $0 MXN.
- Preparar la primera spec funcional sin inventar requisitos.

## 3. No objetivos

- Seleccionar algoritmo, features, métricas, baseline o umbrales (D10).
- Usar datos reales o personales (D09).
- Definir el contrato ML–Backend de producto (D08).
- Definir proveedor, API o contrato de Maps.
- Crear código, modelos, datasets, pipelines o servicios. Esta spec no autoriza
  workflows adicionales; el workflow de CI existente se creó bajo excepción y no
  se ha ejecutado.
- Ratificar la Constitución o `AGENTS.md`.
- Designar autoridades humanas.

## 4. Actores y fronteras

| Actor | Responsabilidad |
|---|---|
| Componente ML | Ingesta y validación de datos, features, entrenamiento, evaluación, empaquetado, contrato de inferencia, registro y evidencia. |
| Backend | Reglas de negocio, autenticación, exposición de producto y consumo del contrato acordado. |
| Móvil | Interfaz y consumo de servicios; no define el contrato ML. |
| Autoridad humana | Ratificación, decisiones D01–D18, autorización de implementación y liberación. |

Ningún documento de Móvil o Backend sustituye las normas de ML. El contrato de
laboratorio `openapi-recommendations-ml04-lab.yaml` es referencia técnica, no
contrato de producto.

## 5. Fuentes

- `.specify/memory/constitution.md` y espejo `constitution.md`.
- `AGENTS.md`, `docs/standards/estados-y-transiciones.md`.
- `docs/decisiones-pendientes.md` (D01–D18).
- `docs/maps-pendiente.md`.
- `specs/README.md`.
- Evidencia verificable del repositorio; no se asume nada no registrado.

## 6. Requisitos conceptuales

### 6.1 Datos

- La ingesta debe declarar fuente, licencia, esquema, volumen, calidad y
  clasificación de PII antes de usar datos (D09).
- Datos crudos inmutables; procesados regenerables.
- Splits reproducibles y sin fuga entre entrenamiento y evaluación.
- Datos sintéticos o anonimizados por defecto en desarrollo y pruebas.

### 6.2 Features y modelo

- Features documentadas con tipo, unidad, nulabilidad, rango y versión.
- Baseline explícito antes de comparar modelos (D10).
- Protocolo de evaluación con split, métricas, incertidumbre y análisis de
  errores.
- Sin selección de algoritmo en esta spec.

### 6.3 Empaquetado e inferencia

- Artefactos inmutables, versionados y con checksum (D11, D16).
- Contrato de inferencia con entradas, salidas, validación, errores, versión y
  compatibilidad (D08).
- Modo REST, batch u otro sin decidir.

### 6.4 Registro y evidencia

- Cada modelo promovido registra versión, checksum, métricas, datos, commit,
  entorno, fecha, propietario y etapa.
- Los binarios y artefactos pesados viven fuera de Git.
- La evidencia distingue ejecución de verificación y tipo.

### 6.5 Seguridad y costo

- Mínimo privilegio, denegación por defecto y validación en límites.
- Sin secretos, credenciales, datos personales ni rutas sensibles en el
  repositorio.
- Presupuesto $0 MXN; entrenamiento local y GitHub Free.
- Sin Azure ni servicios de pago sin autorización humana expresa.

### 6.6 CI

- GitHub Actions es obligatorio para cambios documentales y de implementación.
- El workflow mínimo valida Markdown, JSON, YAML, TOML, enlaces internos, espejo
  constitucional y sintaxis Python.
- El workflow fue creado bajo una excepción autorizada a `AGENTS.md` §13,
  limitada a `.github/workflows/docs-ci.yml`; **se ejecutó con éxito** en
  run 48896426896 (commit 24b7670, 11 pasos, success).
- El workflow actual **no valida lint, pruebas ni comportamiento del código**.
  Lint y pruebas deben definirse antes de aceptar código (D12).
- Los controles adicionales se deciden en D12.

## 7. Interfaces y contratos

| Interfaz | Estado | Dependencia |
|---|---|---|
| ML → Backend | No definida | D08; acuerdo, esquema, auth, versión y latencia |
| Datos → ML | No definida | D09; data card, licencia y PII |
| Modelo → artefacto | No definida | D11, D16; registro y checksum |
| ML → Maps | No definida | `docs/maps-pendiente.md`; proveedor, API y contrato |
| CI → repositorio | **Ejecutada** (documentación y sintaxis; run 48896426896 success) | Excepción autorizada a `AGENTS.md` §13; D12 |

## 8. Datos, métricas y baseline

**Evidencia experimental (no aprobada):**

- Dataset sintético generado por src/rutitas_ml/data/generator.py (seed 20261202)
- Modelo: regresión logística binaria (L2, C=500, solver=lbfgs, max_iter=1000)
- Baseline heurístico: 5 features numéricas, regla de decisión simple
- Métricas reproducibles: Test AUC 0.5620 | Heuristic AUC 0.5921 | Δ = -0.0301
- Split por escenario (train_ratio=0.8, split_seed=1809); sin leakage detectado

No hay dataset, baseline, métrica ni umbral **aprobados**. D09 y D10 siguen
abiertas. Esta spec no declara resultados ni calidad de modelo **aprobados**.
La evidencia experimental sirve para validar la arquitectura, no para liberación.

## 9. Criterios de aceptación documentales

- [ ] La spec, el plan y las tareas usan los cuatro ejes canónicos.
- [ ] Las fronteras ML/Móvil/Backend son explícitas.
- [ ] Las decisiones D08–D16 relevantes se referencian sin resolverlas.
- [ ] Maps se documenta como pendiente sin proveedor ni contrato inventados.
- [ ] No se declara implementación, entrenamiento, CI ejecutado ni release.
- [ ] La aprobación humana de esta spec se registra antes de implementar.

## 10. Riesgos y preguntas abiertas

- D08: contrato ML–Backend sin definir.
- D09: fuente, licencia y PII de datos sin definir.
- D10: algoritmo, features, métricas y baseline sin definir.
- D11/D16: registro y almacenamiento de artefactos sin definir.
- D12: controles de CI adicionales sin definir.
- D13/D15: lockfile, layout y compatibilidad de Python sin validar.
- Maps: proveedor, API, costo, licencia y contrato sin definir.
- La restricción de fase de `AGENTS.md` §13 exigió una excepción humana para
  crear el workflow de CI; fue concedida el 2026-12-11 y limitada a
  `.github/workflows/docs-ci.yml`. **Se ejecutó con éxito** (run 48896426896)
  y no se autorizan workflows adicionales.

## 11. Estado de aprobación

`propuesto`. No hay aprobación humana verificable. No autoriza implementación.

> Revisión documental: 2026-12-12.1 · Motivo: arquitectura base y corrección tras revisión independiente · Estado: `propuesto` · Ver `memoria.md`.
