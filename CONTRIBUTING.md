# Contribuir a RUTITAS ML

## Principios

- **Spec-first (SDD):** ninguna funcionalidad se implementa sin una
  especificación aprobada en `specs/` **y** una autorización humana de
  implementación registrada.
- **Cambios pequeños:** PRs acotados, revisables y con propósito único.
- **Sin secretos:** nunca incluir credenciales, tokens, datos personales ni
  datasets en el repositorio.
- **Presupuesto $0 MXN:** entrenamiento local y GitHub Free; sin servicios de
  pago ni Azure sin autorización humana expresa.
- **Estados separados:** cada entrega registra decisión, ejecución,
  verificación y tipo según `docs/standards/estados-y-transiciones.md`.

## Flujo de trabajo

1. Abrir un issue con contexto y criterio de aceptación.
2. Crear una rama desde `main` (cuando exista `main` con commits; hoy la
   publicación inicial vive en `review/initial-governance-2026-12-11`, D18).
3. Escribir o actualizar la especificación y el plan.
4. Obtener aprobación de la especificación.
5. **Obtener autorización humana para implementar o entrenar.**
6. Implementar con pruebas y documentación.
7. Abrir un pull request usando la plantilla.
8. Obtener al menos una aprobación antes del merge.

Ninguno de estos pasos se ejecuta en la Fase 2.2, que es documental.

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
- [ ] Autorización humana de implementación registrada, cuando aplique.
- [ ] Cuatro estados registrados (decisión, ejecución, verificación, tipo).
- [ ] Pruebas añadidas o actualizadas.
- [ ] Documentación actualizada.
- [ ] Sin secretos, credenciales ni datos personales.
- [ ] Sin datasets ni artefactos binarios versionados.
- [ ] Cambios en `.gitignore` justificados en el PR.
- [ ] Revisión de seguridad considerada.
- [ ] CI obligatorio (GitHub Actions) ejecutado sin fallos. La cobertura actual
      es documentación y sintaxis; no valida lint, pruebas ni comportamiento.
      Antes de aceptar código deben definirse lint y pruebas (D12). Mientras el
      workflow no se haya ejecutado con éxito, el PR queda bloqueado; no se
      declara verde sin ejecución real.

## Entorno local

- Python **3.13.14** como objetivo declarado en `pyproject.toml`; la
  compatibilidad con las librerías candidatas sigue pendiente (D15).
- `.python-version` es local e ignorado por `.gitignore`; no se versiona.
- `uv sync` cuando existan dependencias declaradas (Fase 2).
- No se versionan `.venv/`, `data/`, `models/`, `artifacts/` ni `mlruns/`.

## Datos

No incluir datos personales, ubicaciones, identificadores de usuarios ni
cualquier información sensible. Las muestras de prueba deben ser sintéticas o
anonimizadas y vivir en `tests/fixtures/`.

## Seguridad

Para reportar vulnerabilidades, sigue [SECURITY.md](SECURITY.md). No abras
issues públicos con detalles de explotación.

> Revisión documental: 2026-12-11.2 · Motivo: auditorías R01–R05 y preparación técnica · Ver `memoria.md`.
