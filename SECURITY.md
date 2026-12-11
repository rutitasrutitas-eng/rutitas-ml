# Política de seguridad

## Versiones soportadas

| Versión | Soporte |
|---|---|
| `0.1.x` (pre-release) | Desarrollo activo; sin artefacto publicado |

## Reportar una vulnerabilidad

Usa **GitHub Security Advisories** (reporte privado):

https://github.com/rutitasrutitas-eng/rutitas-ml/security/advisories/new

No abras issues públicos con detalles de explotación. No incluyas secretos,
credenciales ni datos personales en el reporte; describe el impacto y los pasos
de reproducción con datos sintéticos.

## Alcance

- Código y configuración del repositorio.
- Dependencias declaradas.
- Manejo de datos y artefactos del pipeline.
- Configuración de integración con el Backend (cuando exista).

## Prácticas esperadas

- Sin secretos en el repositorio. El historial de Git no se ha auditado de forma
  exhaustiva; no se afirma que esté libre de secretos.
- Mínimo privilegio en credenciales y automatizaciones.
- Revisión de dependencias antes de incorporarlas.
- Datos anonimizados o sintéticos para desarrollo y pruebas.
- CI obligatorio para cambios documentales y de implementación; controles
  adicionales según D12.

## Controles actuales (2026-12-11)

- `.gitignore` con patrones de secretos, entornos virtuales, datos y artefactos.
- `opencode.json` con mínimo privilegio y `external_directory: deny`.
- **Escaneo de secretos:** patrones de alta señal (claves AWS, tokens de
  GitHub/Google/Slack y claves privadas) sobre los 23 archivos rastreados, en el
  commit `65ea9d5` y en el working tree: 0 coincidencias. No es exhaustivo ni
  cubre todo el historial.
- **Revisión de información personal:** en el commit `65ea9d5`, `memoria.md`
  líneas 81 y 85 contienen un nombre personal; el working tree ya no lo
  contiene. El 2026-12-11 se examinaron además los 5 archivos nuevos
  (`.github/workflows/docs-ci.yml`, `docs/maps-pendiente.md`,
  `specs/000-arquitectura-base/spec.md`, `plan.md` y `tasks.md`) con patrones de
  correo, teléfono, CURP, RFC, claves AWS, tokens y claves privadas: 0
  coincidencias. El alcance se limita a esos archivos; no se afirma ausencia
  total ni cobertura de todo el historial.
- **Auditoría del historial Git:** no exhaustiva. Solo se examinó el commit raíz
  `65ea9d5`; no se concluye que todo el historial esté libre de secretos ni de
  información personal.
- Sin dependencias del proyecto instaladas ni datos: todavía no hay superficie
  de datos.

**No existe todavía un workflow de CI ejecutado ni resultados de:** escaneo
automatizado de secretos, auditoría de dependencias, SBOM, pruebas o cobertura.
El workflow está creado en `.github/workflows/docs-ci.yml` pero no ejecutado; no
debe declararse como presente ni verde. Su cobertura actual es documentación y
sintaxis Python; no ejecuta lint ni pruebas.

## Tiempos de respuesta

Objetivo de respuesta (no es un SLA):

- Acuse de recibo: 72 horas.
- Triaje inicial: 7 días.
- Divulgación coordinada tras la corrección.

## Fuera de alcance

- Problemas del entorno local del desarrollador.
- Ingeniería social.
- Servicios de terceros sin impacto en este repositorio.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
