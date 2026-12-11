# Trazabilidad de la Constitución — Rutitas ML

Este documento relaciona los principios P01–P13 de la Constitución candidata de ML con artefactos y controles verificables. **No acredita ratificación, implementación ni cumplimiento.** La Constitución sigue en `PENDIENTE_RATIFICACION` y varias rutas son propuestas o están pendientes de creación.

## Origen y alcance

La candidata adapta el patrón de gobernanza verificado en `Rutitas_App` y `Rutitas_BackEnd`: Constitución canónica con espejo exacto, `AGENTS.md`, cuatro ejes de estado, decisiones pendientes, memoria factual y límites de agentes. No copia decisiones técnicas de esos proyectos. La auditoría de Fase 2.1 se realizó en solo lectura.

- Fuente canónica propuesta: `../.specify/memory/constitution.md`.
- Espejo: `../constitution.md` (byte-idéntico; SHA-256 `34A32D0F29BED08EEF5F3093E5F6A0AA468DC3308AD81961CD968E2435C48D85`).
- Estado: `PENDIENTE_RATIFICACION` / decisión `propuesto`.

## Mapa principio → artefacto/control

| Principio | Artefacto o control verificable | Ubicación | Estado actual (2026-12-11) |
|---|---|---|---|
| P01 Especificar cambios | Proceso SDD y plantilla de spec | `specs/README.md`; `specs/NNN/spec.md` futuro | Documentado; no existe spec funcional ni arquitectura base creada |
| P02 Trazabilidad | Mapa de principios y criterios de aceptación | `docs/trazabilidad-constitucion.md`; specs futuras | Parcial: mapa de principios; trazabilidad requisito→prueba aún no existe |
| P03 Arquitectura proporcional | Registro ADR y plan de arquitectura | `docs/adr/`; `specs/000-arquitectura-base/plan.md` futuro | Parcial: registro ADR existe; no hay plan de arquitectura de ML |
| P04 Contratos | Contrato ML–Backend y contratos de datos | Spec/contrato futuro; `docs/decisiones-pendientes.md` D08 | No implementado; ML-04 es referencia de laboratorio, no contrato de producto |
| P05 Integridad y fuente de registro | Data card, splits y registro de artefactos | Spec/data card futuras; `docs/decisiones-pendientes.md` D09, D11, D16 | No implementado; no hay datasets ni artefactos |
| P06 Seguridad por diseño | Política de seguridad y permisos locales | `SECURITY.md`; `opencode.json` | Parcial: política y permisos; no hay CI ni escaneo de secretos |
| P07 Datos y privacidad | Data card y revisión de PII | Spec/data card futuras; D09 | No implementado; no hay datos ni data card |
| P08 Evaluación honesta y sin leakage | Protocolo de evaluación, baseline y split | Spec 001 futura; D10 | No implementado; no hay baseline, split ni evaluación ejecutada |
| P09 Verificación y evidencia | Proceso de evidencia y criterios de aceptación | `specs/README.md`; `memoria.md` | Parcial: proceso documentado; no hay pruebas ejecutadas |
| P10 Automatización de calidad | Configuración de ruff, mypy y pytest; CI futuro | `pyproject.toml`; `.github/workflows/` futuro | Parcial: configuración declarada; sin dependencias instaladas ni workflows |
| P11 Entornos y costo | Presupuesto $0 MXN y prohibición de Azure | `README.md`; `docs/index.md`; Constitución P11 | Documentado; no hay entorno operativo ni gasto ejecutado |
| P12 Agentes controlados | Límites y permisos de agentes | `AGENTS.md`; `opencode.json`; `.opencode/agents/` futuro | Parcial: reglas y permisos; no existen agentes ni skills |
| P13 Modelos y artefactos versionados | Registro de modelos y checksums | Constitución P13; D11, D16; `docs/adr/0001-record-architecture-decisions.md` | No implementado; no hay modelo ni registro de artefactos |

## Controles que no deben declararse implementados

- CI, Gitleaks, SBOM, auditoría de dependencias, pruebas y cobertura: **no existen** en ML.
- Dataset, data card, model card, baseline, métricas y registro de modelos: **no existen**.
- Contrato ML–Backend de producto: **no existe**; ML-04 es de laboratorio.
- Agentes y skills: **no existen**; sólo están previstos.
- Ratificación: **no existe**; la Constitución y AGENTS siguen propuestos.

## Verificación de coherencia

- El espejo `constitution.md` es byte-idéntico a `.specify/memory/constitution.md` al cierre de Fase 2.2.
- El estándar `docs/standards/estados-y-transiciones.md` conserva los cuatro ejes independientes y sus transiciones.
- Las decisiones D01–D18 se conservan en `docs/decisiones-pendientes.md` sin resolver.
- Las rutas de specs 000 se marcan como pendientes de creación; no se presentan como existentes.

**Pendiente:** ratificar la Constitución y AGENTS, designar autoridades humanas y resolver las decisiones bloqueantes antes de implementar.
