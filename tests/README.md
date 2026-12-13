# Tests

## Structure

```text
tests/
├── unit/           # Unit tests for individual modules
│   ├── test_generator.py
│   ├── test_features.py
│   ├── test_training.py
│   ├── test_inference.py
│   ├── test_evaluation.py
│   ├── test_registry.py
│   └── test_artifact_equivalence.py
├── integration/    # Integration tests for full pipeline
│   └── test_pipeline.py
├── conftest.py     # Shared pytest configuration
└── README.md       # This file
```

## Running Tests

```bash
# Run all tests
pytest

# Run only unit tests
pytest tests/unit -v

# Run only integration tests
pytest tests/integration -v

# Run with coverage
pytest --cov=src/rutitas_ml --cov-report=html

# Run specific test file
pytest tests/unit/test_generator.py -v

# Run with markers
pytest -m unit
pytest -m integration
pytest -m "not slow"
```

## Test Coverage

Run with coverage to see coverage report:

```bash
pytest --cov=src/rutitas_ml --cov-report=term-missing
```

## Test Markers

- `unit`: Unit tests for individual modules
- `integration`: Integration tests for full pipeline
- `slow`: Tests that take longer to run

## Test Data

Tests use synthetic data generated with fixed seeds for reproducibility.
No real data is used in tests.

