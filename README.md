# RUTITAS ML

Componente de machine learning del proyecto RUTITAS. Este repositorio contiene
la base para el desarrollo, el entrenamiento local y la futura integración con
el Backend.

## Estado del proyecto

**Fase 1.9 — scaffolding inicial.** Todavía no hay modelos, API ni pipelines de
CI/CD. Las decisiones de datos, modelo y contrato de API se documentarán en la
Fase 2 (SDD).

## Requisitos

- Python **3.13.14** (ver `.python-version`)
- [uv](https://docs.astral.sh/uv/) para entorno y lockfile
- Git 2.55 o superior

## Estructura base

| Ruta | Propósito |
|---|---|
| `specs/` | Especificaciones SDD (fuente de verdad) |
| `docs/` | Documentación técnica y ADRs |
| `.github/` | Plantillas de issues y pull requests |
| `pyproject.toml` | Metadatos, Python objetivo y configuración de herramientas |

Las carpetas `src/`, `tests/`, `configs/`, `data/`, `models/` y `artifacts/` se
crearán cuando la especificación correspondiente las requiera.

## Flujo de trabajo (SDD)

1. Escribir o actualizar la especificación en `specs/`.
2. Documentar las decisiones relevantes como ADR en `docs/adr/`.
3. Implementar con pruebas.
4. Revisar seguridad y documentación antes del merge.

Ninguna funcionalidad se implementa sin una especificación aprobada.

## Seguridad

No se permiten secretos, credenciales, datos personales ni datasets en el
repositorio. Consulta [SECURITY.md](SECURITY.md).

## Presupuesto

El proyecto se desarrolla con presupuesto **$0 MXN**: entrenamiento local y
GitHub Free. No se utilizan servicios de pago ni Azure.

## Licencia

Pendiente de definición en la Fase 2.
