# Decisiones pendientes — Rutitas ML

Todas estas decisiones siguen **sin aprobación humana**. No impiden preparar la gobernanza documental; sí pueden bloquear especificación detallada, entrenamiento, integración o liberación futura.

| ID | Pregunta pendiente | Opciones sin seleccionar | Evidencia/autoridad requerida | Recomendación no vinculante | Consecuencia si permanece abierta | Aprobador | Estado |
|---|---|---|---|---|---|---|---|
| D01 | ¿Se ratifican la Constitución y AGENTS de ML? | Ratificar / ajustar / rechazar | Versión, fecha, aprobadores y acta o registro | No asumir ratificación | Bloquea la obligatoriedad normativa | PENDIENTE_DE_DESIGNAR | propuesto |
| D02 | ¿Quiénes cubren producto, técnica, datos/privacidad, seguridad y release? | Designar roles humanos / postergar | Asignación humana expresa | No asignar roles a agentes | Bloquea aprobaciones y liberación | PENDIENTE_DE_DESIGNAR | propuesto |
| D03 | ¿Fuente única de gobernanza o carpetas literales `constitution/`, `memory/`, `agents/`, `skills/`, `tasks/` y `ADR/`? | Fuente única / fuente única con alias / carpetas literales | Decisión humana y requisito de rúbrica | Mantener fuente única; alias sólo si se exige | Duplicidad y divergencia documental | PENDIENTE_DE_DESIGNAR | propuesto |
| D04 | ¿Se usa `tasks.md` plural o `task.md` singular? | `tasks.md` / `task.md` | Convención aprobada | Usar `tasks.md` en todas las specs | Inconsistencia de navegación y automatización | PENDIENTE_DE_DESIGNAR | propuesto |
| D05 | ¿El registro de ADR vive en `docs/adr/` o en `ADR/`? | `docs/adr/` / `ADR/` | Decisión registrada | Mantener `docs/adr/` | Doble registro y enlaces rotos | PENDIENTE_DE_DESIGNAR | propuesto |
| D06 | ¿La memoria vive en `memoria.md` o en `memory/`? | `memoria.md` / `memory/` / híbrido | Decisión registrada | Mantener `memoria.md`; histórico opcional | Duplicidad y memoria divergente | PENDIENTE_DE_DESIGNAR | propuesto |
| D07 | ¿Qué permisos tienen el agente primario y los revisores? | Revisores read-only y primario con `ask` / `deny` total / permisos amplios | Configuración aprobada y prueba | Revisores read-only; primario con `ask` | Bloquea trabajo o expone operaciones | PENDIENTE_DE_DESIGNAR | propuesto |
| D08 | ¿Se adopta el contrato de laboratorio ML-04 o se define un contrato de producto? | Adoptar ML-04 / definir contrato nuevo / modo batch | Acuerdo con Backend, esquema, auth, versión y latencia | No asumir ML-04 como contrato de producto | Bloquea integración ML–Backend | PENDIENTE_DE_DESIGNAR | propuesto |
| D09 | ¿Cuál es la fuente, licencia, clasificación de PII, retención y volumen de datos? | Datos sintéticos / datos reales anonimizados / datos públicos | Data card, licencia, revisión legal y minimización | Iniciar con datos sintéticos o anonimizados | Bloquea entrenamiento real y liberación | PENDIENTE_DE_DESIGNAR | propuesto |
| D10 | ¿Qué algoritmo, features, métricas, baseline y umbrales se aceptan? | Baseline heurístico / modelo simple / modelo complejo | Spec 001 aprobada y protocolo de evaluación | Baseline explícito y split temporal | No existe criterio de aceptación | PENDIENTE_DE_DESIGNAR | propuesto |
| D11 | ¿El registro de modelos usa MLflow local o YAML con checksum? | YAML con checksum / MLflow local / otro | ADR y prueba de reproducibilidad | YAML con checksum; MLflow sólo si se justifica | Artefactos sin trazabilidad | PENDIENTE_DE_DESIGNAR | propuesto |
| D12 | ¿Qué controles de CI se adoptan? | Gitleaks, pytest, ruff, mypy, pip-audit y SBOM / conjunto mínimo / ninguno | Workflows y resultados ejecutados | GitHub Actions Free; sin Azure | Controles no verificados | PENDIENTE_DE_DESIGNAR | propuesto |
| D13 | ¿Se adopta `uv.lock` y layout `src/`? | `uv` con `src/` / otro gestor / layout plano | Prueba de instalación y empaquetado | `uv`; `package=true` cuando exista código | Entorno no reproducible | PENDIENTE_DE_DESIGNAR | propuesto |
| D14 | ¿Qué licencia tiene el repositorio? | MIT / Apache-2.0 / propietaria / sin licencia | Decisión de titularidad | Decidir en Fase 2; sin licencia no hay permiso de reutilización | Restricciones de uso y contribución | PENDIENTE_DE_DESIGNAR | propuesto |
| D15 | ¿Python 3.13.14 es compatible con las librerías candidatas? | Mantener 3.13 / bajar a 3.12 | Matriz de compatibilidad y prueba | Validar; usar 3.12 si falla una dependencia crítica | Bloquea el stack | PENDIENTE_DE_DESIGNAR | propuesto |
| D16 | ¿Dónde viven los artefactos de modelo y qué límites aplican a Git? | Fuera de Git con checksum / Git LFS / repositorio de artefactos | ADR y presupuesto | Ignorar `models/` y `artifacts/`; registrar checksum | Repositorio inflado o artefactos perdidos | PENDIENTE_DE_DESIGNAR | propuesto |
| D17 | ¿Qué repositorio Backend es el canónico para la integración? | `rutitasrutitas-eng/Rutitas_BackEnd` / otro | Remoto verificado y acuerdo | Integrar sólo con el repositorio oficial | Integración contra un repositorio equivocado | PENDIENTE_DE_DESIGNAR | propuesto |
| D18 | ¿Cómo se integra la gobernanza que vive en ramas feature? | Integrar a `main` pronto / mantener ramas largas | PR, revisión y merge | Integrar la gobernanza a `main` pronto | Divergencia y gobernanza no vigente | PENDIENTE_DE_DESIGNAR | propuesto |

Ninguna fila está aprobada. Los IDs D01–D18 se conservan del informe de Fase 2.1; la recomendación es no vinculante y `PENDIENTE_DE_DESIGNAR` no identifica personas por inferencia.

## Propuesta de endurecimiento de permisos (no aprobada)

Vinculada a D07. **No aplicada y no aprobada.** Se propone que, cuando D07 se
resuelva, `opencode.json` deniegue en `bash` las operaciones de publicación y
reescritura de historia (`git commit`, `git push`, `git tag`, `gh pr`,
`gh release`), mantenga `external_directory: deny` y `plan` en solo lectura, y
defina a los revisores como subagentes con `edit`, `bash`,
`external_directory`, `webfetch`, `websearch` y `task` en `deny`. El detalle
está en `AGENTS.md` §10.2–10.3. Mientras D07 siga abierta, se aplica la
restricción de fase de `AGENTS.md` §13.

## Observaciones de la revisión `.2` (no cambian ninguna decisión)

- **D12:** el requisito académico exige GitHub Actions en cada push y pull
  request, tanto para cambios documentales como de implementación. La opción
  «ninguno» queda incompatibilizada con ese requisito. D12 sigue `propuesto` y
  debe elegir al menos el CI obligatorio; los controles adicionales (Gitleaks,
  pytest, ruff, mypy, pip-audit y SBOM) siguen sujetos a decisión humana. La
  obligación de CI no se difiere a D12. La cobertura actual del workflow es
  documentación y sintaxis; **no incluye lint ni pruebas**, que deben definirse
  antes de aceptar código.
- **Maps:** no forma parte de D01–D18. Se registra como pendiente en
  `docs/maps-pendiente.md`; crear un ID nuevo requiere decisión humana y no se
  hace por inferencia.
- **D07:** la propuesta de endurecimiento sigue sin aplicar. La autorización
  humana de publicación es un acto separado y no se deriva de D07.

## Excepción registrada a `AGENTS.md` §13 (2026-12-11)

Esta excepción no es una decisión D01–D18 y no altera sus estados.

- **Regla:** restricción de la Fase 2.2 que impide crear workflows, código,
  modelos, datasets, pipelines, agentes, skills, `LICENSE` y dependencias.
- **Alcance:** únicamente `.github/workflows/docs-ci.yml`.
- **Fecha:** 2026-12-11.
- **Autorización:** instrucción humana expresa de la persona responsable del
  proyecto; no se consigna nombre en el repositorio.
- **Estado:** concedida. El archivo existe, **está rastreado en commit 24b7670**
  y **se ejecutó con éxito** (run 48896426896 en 24b7670; run 48900311452 en ca7cc30, 11 pasos, success).
- **Límites:** no modifica `AGENTS.md` ni D01–D18; no autoriza workflows
  adicionales, código, datos, modelos, Azure, publicación, commit, push, PR,
  merge ni tag.
- **Revisión:** al ejecutar el workflow o al cambiar de fase, revisar si la
  excepción sigue vigente y registrarlo en `memoria.md`.



## Observaciones de la revisión 2026-12-12.1 (no cambian ninguna decisión)

- D08 (contrato ML-Backend): existe pipeline experimental con contrato de inferencia serializable (JSON) y predictor cargable, pero no hay contrato de producto aprobado. El laboratorio ML-04 del Backend sigue siendo solo referencia tecnica. La integracion runtime ML-Backend no existe. D08 sigue propuesto.
- D09 (datos y PII): el pipeline experimental usa dataset 100% sintetico generado por src/rutitas_ml/data/generator.py (seed 20261202). No hay data card, licencia, ni clasificacion de PII reales. D09 sigue propuesto.
- D10 (modelo, features, metricas, baseline): evidencia experimental: regresion logistica binaria (L2, C=500, lbfgs), 5 features numericas, baseline heuristico, Test AUC 0.5620, Heuristic AUC 0.5921, Delta = -0.0301. No hay spec funcional aprobada ni umbrales. D10 sigue propuesto.
- D11/D16 (registro y almacenamiento): registro YAML con checksums implementado experimentalmente (src/rutitas_ml/registry/model_registry.py, checksums.json distingue fileSha256/contentSha256/fingerprintSha256). Sin ADR ni decision aprobada. D11/D16 siguen propuesto.
- D12 (controles CI): workflow docs-ci.yml ejecutado con exito (2 runs, 11 pasos, success). Valida documentacion y sintaxis. No ejecuta lint (ruff), pruebas (pytest), tipado (mypy), auditoria deps (pip-audit), SBOM. Controles adicionales pendientes de decision humana. D12 sigue propuesto.
- D13 (uv.lock y layout src): layout src/ implementado experimentalmente (package=true en pyproject.toml). uv.lock no existe. Entorno no fijado reproducible. D13 sigue propuesto.
- D15 (Python 3.13.14 compatibilidad): usado en CI (ubuntu-latest) y local. Matriz de compatibilidad no validada exhaustivamente con todas las dependencias candidatas. D15 sigue propuesto.

Nota: todas las decisiones D01-D18 mantienen estado propuesto y aprobador PENDIENTE_DE_DESIGNAR. La implementacion experimental es evidencia tecnica; no constituye aprobacion ni ratificacion.

## Criterios de cierre

Una decisión pasa a `aprobado` sólo con: pregunta resuelta, opción elegida, fuente/autoridad identificable, fecha, aprobador humano, consecuencias aceptadas y evidencia registrada. El cambio se anota en `memoria.md` y, si afecta principios, en la Constitución y su espejo.

## Contexto que no constituye aprobación

- Las constituciones de Móvil y Backend siguen `PENDIENTE_RATIFICACION`; no son autoridad para ML.
- El contrato `openapi-recommendations-ml04-lab.yaml` del Backend es de laboratorio y no de producto.
- La duplicidad `Shaggy1789/RutitasBackend` no es el Backend oficial.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Estado: sin aprobación · Ver `memoria.md`.
