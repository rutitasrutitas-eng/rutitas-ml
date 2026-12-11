# RUTITAS ML

Componente de machine learning del proyecto RUTITAS. Este repositorio contiene
la gobernanza documental y la base para el desarrollo, el entrenamiento local y
la futura integración con el Backend.

## Estado del proyecto

**Fase 2.2 — núcleo de gobernanza.** La Constitución de ML y `AGENTS.md` están
propuestos y **pendientes de ratificación**. No hay modelos, datos, endpoints
ni código de ML. Las decisiones de datos, modelo y contrato con el Backend
siguen abiertas en `docs/decisiones-pendientes.md` (D01–D18).

Estado de publicación: rama `review/initial-governance-2026-12-11`, commit
`65ea9d5` (revisión, no fusionada). `main` no existe (ni local ni remota); la
publicación vive en la rama de revisión.

**CI obligatorio (requisito académico):** GitHub Actions debe ejecutarse en
cada push y pull request, tanto para cambios documentales como de
implementación. El workflow está creado en `.github/workflows/docs-ci.yml` y
**no se ha ejecutado**; la excepción a `AGENTS.md` §13 fue autorizada el
2026-12-11 y se limita a ese archivo. El workflow actual valida documentación y
sintaxis Python; no ejecuta lint ni pruebas. Antes de aceptar código deben
definirse ambos (D12). No se declara verde.

## Requisitos

- Python **3.13.14** como objetivo declarado en `pyproject.toml`. La
  compatibilidad con las librerías candidatas sigue pendiente (D15).
- [uv](https://docs.astral.sh/uv/) para entorno y lockfile, cuando existan
  dependencias.
- Git.

`.python-version` es un archivo local e ignorado por `.gitignore`; no se
versiona. El objetivo de Python se declara en `pyproject.toml`.

## Estructura

| Ruta | Propósito |
|---|---|
| `.specify/memory/constitution.md` | Constitución candidata (fuente canónica propuesta) |
| `constitution.md` | Espejo byte-idéntico de la Constitución |
| `AGENTS.md` | Procedimiento local y límites de agentes |
| `opencode.json` | Permisos de OpenCode (mínimo privilegio) |
| `memoria.md` | Bitácora factual e índice de versiones documentales |
| `specs/` | Especificaciones SDD |
| `docs/adr/` | Decisiones de arquitectura |
| `docs/standards/` | Estados canónicos y transiciones |
| `docs/decisiones-pendientes.md` | Decisiones D01–D18 sin aprobar |
| `docs/trazabilidad-constitucion.md` | Principios P01–P13 → artefactos y controles |
| `docs/maps-pendiente.md` | Maps: proveedor, API y contrato pendientes |
| `specs/000-arquitectura-base/` | Arquitectura base propuesta (spec, plan y tasks) |
| `.github/` | Plantillas de issues y pull requests; workflow de CI (no ejecutado) |
| `pyproject.toml` | Metadatos, Python objetivo y configuración de herramientas |

Las carpetas `src/`, `tests/`, `configs/`, `data/`, `models/` y `artifacts/` se
crearán cuando la especificación correspondiente las requiera.

## Gobernanza

La Constitución y `AGENTS.md` están en `PENDIENTE_RATIFICACION`; ninguna
decisión D01–D18 está aprobada. Cada artefacto registra cuatro ejes
independientes (decisión, ejecución, verificación y tipo), definidos en
`docs/standards/estados-y-transiciones.md`.

## Flujo de trabajo (SDD)

1. Necesidad o fuente aprobada.
2. Especificación en `specs/` con alcance, criterios y riesgos.
3. Revisión de la especificación.
4. Plan y tareas pequeñas.
5. **Autorización humana para implementar o entrenar.**
6. Implementación, verificación y evidencia.
7. Aceptación humana y actualización de `memoria.md`.

Aprobar una especificación **no** autoriza por sí solo la implementación: la
autorización es un gate humano separado (Constitución §3.1). Ninguna
funcionalidad se implementa sin spec aprobada y autorización registrada.

## Seguridad

No se permiten secretos, credenciales, datos personales ni datasets en el
repositorio. Consulta [SECURITY.md](SECURITY.md). El workflow de CI está creado
pero **no ejecutado**; su falta de ejecución bloquea el gate documental y se
registra en `docs/trazabilidad-constitucion.md`.

## Presupuesto

El proyecto se desarrolla con presupuesto **$0 MXN**: entrenamiento local y
GitHub Free. No se consumen servicios de pago ni Azure sin autorización humana
expresa.

## Licencia

Pendiente de decisión (D14). Sin licencia, el repositorio no concede permiso de
reutilización.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
