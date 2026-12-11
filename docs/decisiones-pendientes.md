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

## Criterios de cierre

Una decisión pasa a `aprobado` sólo con: pregunta resuelta, opción elegida, fuente/autoridad identificable, fecha, aprobador humano, consecuencias aceptadas y evidencia registrada. El cambio se anota en `memoria.md` y, si afecta principios, en la Constitución y su espejo.

## Contexto que no constituye aprobación

- Las constituciones de Móvil y Backend siguen `PENDIENTE_RATIFICACION`; no son autoridad para ML.
- El contrato `openapi-recommendations-ml04-lab.yaml` del Backend es de laboratorio y no de producto.
- La duplicidad `Shaggy1789/RutitasBackend` no es el Backend oficial.
