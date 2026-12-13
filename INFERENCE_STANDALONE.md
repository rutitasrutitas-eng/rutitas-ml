# Rutitas ML — Inferencia Standalone

Guía para usar el modelo `synthetic-logreg-v1` como herramienta independiente de inferencia, sin dependencias de entrenamiento.

---

## Instalación


### Mínima (solo inferencia)

```bash
python -m pip install -e ".[inference]"

```

**Dependencias:** `numpy>=1.26.0`, `click>=8.0.0` (+ stdlib)

**NO instala:** `scikit-learn`, `pandas`, `joblib`, `scipy`, `pyarrow`, `pyyaml`


### Completa (entrenamiento + inferencia)

```bash
python -m pip install -e ".[training]"

```

**Dependencias:** `scikit-learn>=1.3.0`, `pandas>=2.1.0`, `pyarrow>=14.0`, `joblib>=1.3.0`, `pyyaml>=6.0`, `scipy>=1.11.0` (+ base + numpy)


### Desarrollo

```bash
python -m pip install -e ".[dev]"

```

Incluye: `pytest`, `pytest-cov`, `ruff`, `mypy`

---

## Uso de la CLI

Después de instalar con `[inference]`, el comando `rutitas-ml-inference` está disponible.

```bash

# Ver ayuda

rutitas-ml-inference --help

# Ver versión

rutitas-ml-inference --version

```


### Predicción individual

```bash
rutitas-ml-inference -m model.json -f '{"originCloseness":0.8,"destinationCloseness":0.7,"timeCloseness":0.6,"directionSimilarity":0.5,"seatCushion":0.9}'

```

**Salida (JSON):**

```json
{
  "score": 67.069,
  "probability": 0.6706878154977158,
  "features": {
    "originCloseness": 0.8,
    "destinationCloseness": 0.7,
    "timeCloseness": 0.6,
    "directionSimilarity": 0.5,
    "seatCushion": 0.9
  }
}

```


### Predicción por lotes

**Archivo de entrada `batch.json`:**

```json
[
  {"originCloseness":0.8,"destinationCloseness":0.7,"timeCloseness":0.6,"directionSimilarity":0.5,"seatCushion":0.9},
  {"originCloseness":0.2,"destinationCloseness":0.3,"timeCloseness":0.4,"directionSimilarity":0.5,"seatCushion":0.6}
]

```

**Comando:**

```bash
rutitas-ml-inference -m model.json -b batch.json -o results.json

```

**Salida (archivo `results.json`):**

```json
[
  {
    "score": 67.069,
    "probability": 0.6706878154977158,
    "features": {
      "originCloseness": 0.8,
      "destinationCloseness": 0.7,
      "timeCloseness": 0.6,
      "directionSimilarity": 0.5,
      "seatCushion": 0.9
    }
  },
  {
    "score": 50.066,
    "probability": 0.5006610291730117,
    "features": {
      "originCloseness": 0.2,
      "destinationCloseness": 0.3,
      "timeCloseness": 0.4,
      "directionSimilarity": 0.5,
      "seatCushion": 0.6
    }
  }
]

```


### Solo validación (sin predicción)

```bash
rutitas-ml-inference -m model.json -f '{"originCloseness":0.8}' --validate-only

```

- **Éxito:** `Validation passed` (stderr), exit code 0
- **Fallo:** Error descriptivo, exit code 7

---

## Formato de entrada JSON

El CLI acepta un objeto JSON con **exactamente** estas 5 claves (orden indiferente):

| Clave | Tipo | Rango | Descripción |
|-------|------|-------|-------------|
| `originCloseness` | float | [0, 1] | Proximidad al origen normalizada |
| `destinationCloseness` | float | [0, 1] | Proximidad al destino normalizada |
| `timeCloseness` | float | [0, 1] | Proximidad temporal normalizada |
| `directionSimilarity` | float | [0, 1] | Similitud direccional (coseno) |
| `seatCushion` | float | [0, 1] | Holgura de asientos normalizada |

**Reglas:**

- Todas las claves son **obligatorias**
- Valores deben ser números en `[0, 1]`
- Claves extra: **permitidas e ignoradas**
- `NaN`, `Inf`, strings: **rechazados**

---

## Formato de salida JSON


### Predicción individual

```json
{
  "score": 67.069,
  "probability": 0.6706878154977158,
  "features": {
    "originCloseness": 0.8,
    "destinationCloseness": 0.7,
    "timeCloseness": 0.6,
    "directionSimilarity": 0.5,
    "seatCushion": 0.9
  }
}

```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `score` | float | Probabilidad × 100, redondeado a 3 decimales |
| `probability` | float | Probabilidad bruta en [0, 1] |
| `features` | object | Eco de las features de entrada (redondeadas a 6 decimales) |


### Predicción por lotes

Array de objetos con la misma estructura.

---

## Códigos de error

| Código | Significado |
|--------|-------------|
| 0 | Éxito |
| 1 | Error genérico no capturado |
| 2 | Archivo no encontrado (modelo o batch) |
| 3 | JSON inválido en archivo de modelo |
| 4 | Versión de modelo incompatible |
| 5 | Error cargando modelo |
| 6 | JSON inválido en features o batch |
| 7 | Validación de features fallida (faltantes, fuera de rango, NaN) |
| 8 | Argumentos inválidos (sin input, ambos inputs, batch vacío, etc.) |
| 99 | Error inesperado |

---

## Uso programático (API)

```python
from rutitas_ml.inference import LogisticRegressionPredictor, validate_input_features

# Cargar modelo

predictor = LogisticRegressionPredictor.from_json("model.json")

# Predicción individual

features = {
    "originCloseness": 0.8,
    "destinationCloseness": 0.7,
    "timeCloseness": 0.6,
    "directionSimilarity": 0.5,
    "seatCushion": 0.9
}
prob = predictor.predict_proba(features)      # float en [0, 1]
score = predictor.predict_score(features)     # float en [0, 100]
result = predictor.predict(features)          # PredictionResult

# Lote

results = predictor.batch_predict([features1, features2])

# Validación previa

valid, errors = validate_input_features(features)

```

**Dependencias en tiempo de importación:** solo `numpy` + stdlib.

---

## Modelo compatible

El CLI espera un `model.json` con:

```json
{
  "algorithmVersion": "synthetic-logreg-v1",
  "coefficientsSpace": "raw_features",
  "features": ["originCloseness", "destinationCloseness", "timeCloseness", "directionSimilarity", "seatCushion"],
  "intercept": -0.9787260217493204,
  "weights": [0.0651213355858429, 0.587318284973613, 0.516534062790022, -0.15431263566970682, 1.104488466819095],
  "preprocessing": {
    "type": "StandardScaler",
    "mean": [...],
    "scale": [...]
  }
}

```

El campo `coefficientsSpace` debe ser `"raw_features"` (o `"scaled_features"` con `preprocessing`).

---

## Equivalencia numérica

El predictor standalone reproduce **exactamente** el pipeline de entrenamiento:

```text
max |pipeline − artifact| = 1.11e-16 (en 94 muestras de test)

```

---

## Limitaciones conocidas

1. **PowerShell**: Usar archivos JSON o `python -c` para pasar JSON (quoting complejo).
2. `from_training_artifact()` requiere `joblib` (instalar con `[training]`).
3. `batch_predict` solo acepta `list[dict]` (no arrays numpy).
4. Validación de versión: comparación exacta de string (no semver).
5. Modelo experimental: AUC 0.562 vs heurístico 0.592 (no supera baseline).

---

## Verificación de instalación aislada

```bash

# Crear entorno limpio

python -m venv .venv-inference
.venv-inference\Scripts\activate

# Instalar solo inferencia

pip install -e ".[inference]"

# Verificar que NO están instalados

pip list | findstr /i "sklearn pandas joblib scipy pyarrow pyyaml"

# (debe mostrar nada)

# Verificar que SÍ están instalados

pip list | findstr /i "numpy click"

# Ejecutar CLI

rutitas-ml-inference -m path/to/model.json -f '{"originCloseness":0.8,"destinationCloseness":0.7,"timeCloseness":0.6,"directionSimilarity":0.5,"seatCushion":0.9}'

```
