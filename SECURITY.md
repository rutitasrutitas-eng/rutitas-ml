# Política de seguridad

## Versiones soportadas

| Versión | Soporte |
|---|---|
| `0.1.x` (pre-release) | Desarrollo activo |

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

- Sin secretos en el repositorio ni en el historial de Git.
- Mínimo privilegio en credenciales y automatizaciones.
- Revisión de dependencias antes de incorporarlas.
- Datos anonimizados o sintéticos para desarrollo y pruebas.
- Escaneo de secretos y dependencias en CI (Fase 2).

## Tiempos de respuesta

- Acuse de recibo: 72 horas.
- Triaje inicial: 7 días.
- Divulgación coordinada tras la corrección.

## Fuera de alcance

- Problemas del entorno local del desarrollador.
- Ingeniería social.
- Servicios de terceros sin impacto en este repositorio.
