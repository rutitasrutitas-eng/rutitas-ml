# Contribuir a RUTITAS ML

## Principios

- **Spec-first (SDD):** ninguna funcionalidad se implementa sin una
  especificación aprobada en `specs/`.
- **Cambios pequeños:** PRs acotados, revisables y con propósito único.
- **Sin secretos:** nunca incluir credenciales, tokens, datos personales ni
  datasets en el repositorio.
- **Presupuesto $0 MXN:** entrenamiento local y GitHub Free; sin servicios de
  pago ni Azure.

## Flujo de trabajo

1. Abrir un issue con contexto y criterio de aceptación.
2. Crear una rama desde `main`.
3. Implementar con pruebas y documentación.
4. Abrir un pull request usando la plantilla.
5. Obtener al menos una aprobación antes del merge.

## Convención de ramas

| Prefijo | Uso |
|---|---|
| `feat/` | Nueva funcionalidad |
| `fix/` | Corrección de errores |
| `docs/` | Documentación |
| `test/` | Pruebas |
| `refactor/` | Refactorización sin cambio funcional |
| `chore/` | Mantenimiento |
| `security/` | Endurecimiento o corrección de seguridad |

## Commits

Formato: `tipo(alcance): descripción`

Tipos permitidos: `feat`, `fix`, `docs`, `test`, `refactor`, `chore`,
`security`, `ci`.

## Definition of Done

- [ ] Especificación aprobada (o justificación de que no aplica).
- [ ] Pruebas añadidas o actualizadas.
- [ ] Documentación actualizada.
- [ ] Sin secretos, credenciales ni datos personales.
- [ ] Sin datasets ni artefactos binarios versionados.
- [ ] Cambios en `.gitignore` justificados en el PR.
- [ ] Revisión de seguridad considerada.

## Entorno local

- Python **3.13.14** (ver `.python-version`).
- `uv sync` cuando existan dependencias declaradas (Fase 2).
- No se versionan `.venv/`, `data/`, `models/`, `artifacts/` ni `mlruns/`.

## Datos

No incluir datos personales, ubicaciones, identificadores de usuarios ni
cualquier información sensible. Las muestras de prueba deben ser sintéticas o
anonimizadas y vivir en `tests/fixtures/`.

## Seguridad

Para reportar vulnerabilidades, sigue [SECURITY.md](SECURITY.md). No abras
issues públicos con detalles de explotación.
