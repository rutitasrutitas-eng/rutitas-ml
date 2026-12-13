# RUTITAS ML

Componente de machine learning del proyecto RUTITAS. Este repositorio contiene
la gobernanza documental, la base para el desarrollo, el entrenamiento local,
y un **pipeline experimental de recomendación de rutas** reproducible.
La integración con el Backend sigue pendiente de contrato de producto (D08).

## Estado del proyecto

**Fase 2.2 — núcleo de gobernanza + implementación experimental.** La Constitución
de ML y AGENTS.md están propuestos y **pendientes de ratificación**.
Existe un **pipeline experimental completo** (commits 9b1a895 + 77bae1a) con:

- Código en src/rutitas_ml/ (data, features, training, evaluation, inference, registry, common)
- Pruebas unitarias e integración (90 pruebas pasan)
- Script de reproducción reproduce.py
- Artefactos generados: model.json, training_metadata.json, evaluation.json, checksums.json
- Métricas reproducibles: Test AUC 0.5620 | Heuristic AUC 0.5921 | Δ = -0.0301 (modelo pierde vs. baseline)

**Limitaciones metodológicas:**

- Dataset 100 % sintético, sin datos reales ni licencia (D09 abierta)
- Modelo: regresión logística binaria simple; sin selección de algoritmo (D10 abierta)
- Sin contrato ML–Backend de producto (D08 abierta); el laboratorio ML-04 no es contrato de producto
- Sin registro de modelos aprobado (D11/D16 abiertas); YAML con checksum usado experimentalmente
- Sin Azure ML runtime; tracking URI configurado por Azure pero sin compute, endpoints ni jobs
- CI valida documentación y sintaxis; no lint, pruebas ni evaluación de comportamiento (D12 abierta)

Decisiones D01–D18 siguen sin aprobar en docs/decisiones-pendientes.md.

Estado de publicación: rama feature/ml-pipeline-artifact-fix (base main en 24b7670).
Commits de implementación: 9b1a895 (pipeline experimental, 31 archivos, +4203 líneas)
y 77bae1a (formato tests/README.md). Rama limpia, actualizada con origen.

**CI obligatorio (requisito académico):** GitHub Actions debe ejecutarse en
cada push y pull request, tanto para cambios documentales como de
implementación. El workflow está creado en .github/workflows/docs-ci.yml y
se ejecutó con éxito en dos runs: 48896426896 (commit 24b7670) y
48900311452 (commit ca7cc30), 11 pasos, success. Valida Markdown (MD001/009/010/
022/031/032/040/047), JSON, YAML, TOML, enlaces internos, espejo constitucional
y sintaxis Python. No ejecuta lint, pruebas ni evaluación de comportamiento;
esos controles se definen en D12 antes de aceptar código. No se declara verde
de producto.

## Requisitos

Python 3.13.14 como objetivo declarado en pyproject.toml. La
compatibilidad con las librerías candidatas sigue pendiente (D15).
uv para entorno y lockfile; uv.lock no existe (D13 abierta).
Git.

python-version es un archivo local e ignorado por .gitignore; no se
versiona. El objetivo de Python se declara en pyproject.toml.

## Estructura

| Ruta | Propósito | Estado |
|---|---|---|
| .specify/memory/constitution.md | Constitución candidata (fuente canónica propuesta) | Vigente, PENDIENTE_RATIFICACION |
| constitution.md | Espejo byte-idéntico de la Constitución | SHA-256 34A32D0F... verificado |
| AGENTS.md | Procedimiento local y límites de agentes | PENDIENTE_RATIFICACION |
| opencode.json | Permisos de OpenCode (mínimo privilegio) | build ask/ask, plan deny/deny |
| memoria.md | Bitácora factual e índice de versiones documentales | Actualizada a 2026-12-11.2 |
| specs/ | Especificaciones SDD | Arquitectura base en 000- |
| docs/adr/ | Decisiones de arquitectura | ADR 0001 Accepted con observación |
| docs/standards/ | Estados canónicos y transiciones | Cuatro ejes canónicos |
| docs/decisiones-pendientes.md | Decisiones D01–D18 sin aprobar | Todas propuesto |
| docs/trazabilidad-constitucion.md | Principios P01–P13 → artefactos y controles | Vigente |
| docs/maps-pendiente.md | Maps: proveedor, API y contrato pendientes | Sin definir |
| specs/000-arquitectura-base/ | Arquitectura base (spec, plan, tasks) | propuesto; layout implementado en src/ |
| .github/ | Plantillas, workflow CI | CI ejecutado 2× success |
| pyproject.toml | Metadatos, Python 3.13, deps, tools | package=true (src layout) |
| src/rutitas_ml/ | Pipeline experimental implementado | 7 módulos, 90 tests pasan |
| tests/ | Pruebas unitarias e integración | 90 pruebas, reproducción verificada |
| configs/ | Configuraciones YAML | Presente |
| data/, models/, artifacts/ | Datos y artefactos locales (ignored by Git) | Generados por reproduce.py |
| reproduce.py | Script de reproducción completa | Determinista, seeds fijas |
| requirements.txt | Dependencias core + dev | Sincronizado con pyproject.toml |

## Gobernanza

La Constitución y AGENTS.md están en PENDIENTE_RATIFICACION; ninguna
decisión D01–D18 está aprobada. Cada artefacto registra cuatro ejes
independientes (decisión, ejecución, verificación y tipo), definidos en
docs/standards/estados-y-transiciones.md.

## Flujo de trabajo (SDD)

1. Necesidad o fuente aprobada.
2. Especificación en specs/ con alcance, criterios y riesgos.
3. Revisión de la especificación.
4. Plan y tareas pequeñas.
5. Autorización humana para implementar o entrenar.
6. Implementación, verificación y evidencia.
7. Aceptación humana y actualización de memoria.md.

Aprobar una especificación no autoriza por sí solo la implementación: la
autorización es un gate humano separado (Constitución §3.1).
El pipeline experimental actual se desarrolló bajo autorización técnica separada;
no ratifica la Constitución ni aprueba D01–D18.

## Seguridad

No se permiten secretos, credenciales, datos personales ni datasets en el
repositorio. Consulta SECURITY.md. El workflow de CI está creado
y ejecutado con éxito (runs 48896426896, 48900311452). Valida documentación
y sintaxis; no lint, pruebas ni comportamiento. D12 sigue abierta para
controles adicionales. Gate documental CI-01: cumplido.

## Presupuesto

El proyecto se desarrolla con presupuesto 0 MXN: entrenamiento local y
GitHub Free. No se consumen servicios de pago ni Azure sin autorización humana
expresa. MLflow tracking URI configurada por Azure (westus), pero sin
compute instances, clusters, endpoints ni jobs creados. La integración Azure ML
es de configuración, no de runtime.

## Licencia

Pendiente de decisión (D14). Sin licencia, el repositorio no concede permiso de
reutilización.

> Revisión documental: 2026-12-12.1 · Motivo: actualización a estado real del pipeline experimental · Ver memoria.md.
