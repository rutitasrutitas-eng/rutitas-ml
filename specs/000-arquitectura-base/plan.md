# 000 — Plan de arquitectura base

- **Decisión:** `propuesto`
- **Ejecución:** `no_iniciado`
- **Verificación:** `no_ejecutada`
- **Tipo:** `—`
- **Fecha:** 2026-12-11
- **Revisión documental:** `2026-12-11.2`

> Plan conceptual. El layout propuesto se implementó experimentalmente en
> src/rutitas_ml/ (commits 9b1a895 + 77bae1a). No autoriza entrenamiento con
> datos reales, despliegue ni consumo de Azure. Las rutas existen en el working
> tree pero la arquitectura base sigue propuesto pendiente de aprobación.

## 1. Organización propuesta

```text
src/rutitas_ml/
  data/          # ingesta y validación
  features/      # transformaciones y contratos de features
  training/      # entrenamiento y configuración
  evaluation/    # métricas, baseline y análisis de errores
  inference/     # contrato y adaptadores de inferencia
  registry/      # versiones, checksums y metadatos
  common/        # configuración, logging y utilidades
tests/
  unit/
  integration/
  contract/
  fixtures/
configs/
data/
models/
artifacts/
```

Ninguna de estas rutas se crea en esta revisión. `data/`, `models/` y
`artifacts/` están ignorados por `.gitignore`.

## 2. Componentes y responsabilidades

| Componente | Responsabilidad | Dependencia |
|---|---|---|
| `data` | Ingesta, validación, esquema y splits | D09 |
| `features` | Transformaciones reproducibles y contrato de features | D10 |
| `training` | Entrenamiento local y configuración | D10, D13, D15 |
| `evaluation` | Baseline, métricas, segmentos y leakage | D10 |
| `inference` | Contrato, validación y errores | D08 |
| `registry` | Versión, checksum y metadatos | D11, D16 |
| `common` | Configuración, logging y rutas | D13 |

## 3. Stack y dependencias

- Python objetivo: **3.13.14**, sujeto a D15.
- Gestor: `uv`, sujeto a D13; `uv.lock` no existe.
- `pyproject.toml` declara `package=false`; el paquete instalable se habilita
  solo cuando exista código autorizado.
- No se agregan dependencias en esta revisión.
- Cualquier dependencia requiere justificación, licencia, mantenimiento,
  seguridad y costo $0.

## 4. Datos y artefactos

- Datos crudos inmutables; procesados regenerables.
- Sin datos reales ni personales hasta D09 y autorización.
- Splits reproducibles con semilla y versión.
- Artefactos fuera de Git; metadatos y checksums en el repositorio.
- Sin dataset, modelo ni artefacto en esta revisión.

## 5. Evaluación

- Baseline explícito antes de comparar modelos.
- Split de evaluación fijo y documentado.
- Métricas globales y por segmento; incertidumbre y errores.
- Verificación de duplicados, leakage de objetivo, leakage de features y
  contaminación train/validation/test.
- Sin métricas ni resultados declarados en esta revisión.

## 6. Contratos

- ML–Backend: pendiente D08. No se adopta ML-04 como contrato de producto.
- Datos: pendiente D09. Tipos, rangos, unidades, nulabilidad y versión.
- Maps: pendiente `docs/maps-pendiente.md`. Sin proveedor, API ni contrato.
- Inferencia: pendiente D08; entradas, salidas, errores y compatibilidad.

## 7. Pruebas y CI

- Pruebas unitarias, de integración, de contrato y de reproducibilidad cuando
  exista código.
- Validación de datos y leakage antes de aceptar un modelo.
- GitHub Actions obligatorio para cambios documentales y de implementación.
- Workflow mínimo **ejecutado con éxito**: Markdown, JSON, YAML, TOML, enlaces,
  espejo constitucional y sintaxis Python (run 48896426896, commit 24b7670,
  11 pasos, success).
- La cobertura actual es documentación y sintaxis; **no incluye lint, pruebas ni
  comportamiento del código**. Lint y pruebas deben definirse antes de aceptar
  código (D12).
- Creación autorizada como excepción a `AGENTS.md` §13 el 2026-12-11, limitada a
  `.github/workflows/docs-ci.yml`; **ejecución completada**. Esta revisión no
  autoriza workflows adicionales.
- Controles adicionales dependen de D12.

## 8. Entornos

| Entorno | Uso | Estado |
|---|---|---|
| Local | Desarrollo y entrenamiento local | **Implementado experimentalmente** (src/, tests/, reproduce.py) |
| CI | Validación automática | **Ejecutado** (runs 48896426896, 48900311452, success) |
| Producción | Inferencia o batch | No definido; D08 y presupuesto |

Sin Azure, sin servicios de pago y sin datos reales sin autorización.

## 9. Alternativas consideradas

- **Monolito modular vs microservicios:** se propone monolito modular; no hay
  escala ni necesidad que justifique microservicios.
- **Feature store vs features en código:** se propone features versionadas en
  código y datos; feature store no justificado.
- **REST vs batch:** sin decidir; D08.
- **MLflow vs YAML con checksum:** sin decidir; D11.
- **GitHub Actions vs otro CI:** GitHub Actions Free es la referencia por el
  requisito académico y el presupuesto $0; D12 decide controles adicionales.

## 10. Secuencia propuesta

1. Aprobar esta arquitectura base y resolver decisiones bloqueantes.
2. **Layout del paquete ya implementado experimentalmente** (src/rutitas_ml/,
   tests/, configs/, reproduce.py, pyproject.toml package=true).
3. **Workflow de CI ya creado y ejecutado** (docs-ci.yml, 2 runs success).
4. **Validación de datos y contrato de features implementado experimentalmente**
   (src/rutitas_ml/data/, features/).
5. **Baseline y protocolo de evaluación implementados experimentalmente**
   (src/rutitas_ml/evaluation/, baseline heurístico).
6. **Entrenamiento y registro de artefactos implementados experimentalmente**
   (src/rutitas_ml/training/, registry/, artifacts/).
7. Definir contrato de inferencia con Backend (D08 — pendiente).
8. Evaluar, documentar y liberar solo con evidencia y aprobación humana
   (spec funcional aprobada + autorización separada).

## 11. Riesgos

- D08–D16 abiertas bloquean implementación funcional.
- La falta de datos y licencia impide entrenamiento real.
- La restricción de fase exigió una excepción para crear el workflow; fue
  concedida el 2026-12-11 y **se ejecutó con éxito** (runs 48896426896,
  48900311452).
- El presupuesto $0 limita servicios gestionados y cómputo.
- Maps sin proveedor puede afectar features y contrato de producto.

## 12. Estado de aprobación

`propuesto`. No autoriza implementación ni creación de archivos de código.

> Revisión documental: 2026-12-11.2 · Motivo: arquitectura base y corrección tras revisión independiente · Estado: `propuesto` · Ver `memoria.md`.
