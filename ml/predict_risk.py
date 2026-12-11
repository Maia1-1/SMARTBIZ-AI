
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from ml.train_model import FEATURE_COLUMNS


MODEL_DIR = Path(__file__).resolve().parent / "models"

MODEL_PATH = MODEL_DIR / "financial_risk_model.pkl"

ENCODER_PATH = MODEL_DIR / "risk_label_encoder.pkl"


def load_financial_risk_model():
    """
    Carga el modelo de Machine Learning y su codificador.
    """

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "No se encontró el modelo financiero. "
            "Ejecuta primero: python -m ml.train_model"
        )

    if not ENCODER_PATH.exists():
        raise FileNotFoundError(
            "No se encontró el codificador de riesgos. "
            "Ejecuta primero: python -m ml.train_model"
        )

    model = joblib.load(MODEL_PATH)
    label_encoder = joblib.load(ENCODER_PATH)

    return model, label_encoder


def predict_financial_risk(financial_data: dict):
    """
    Predice el nivel de riesgo financiero de un negocio.

    Variables utilizadas:
    - total_income
    - total_expenses
    - balance
    - profit_margin
    - expense_ratio

    risk_score se excluye del modelo para evitar que
    dependa directamente del puntaje generado por reglas.
    """

    if not isinstance(financial_data, dict):
        raise ValueError(
            "Los datos financieros deben proporcionarse "
            "en formato de diccionario."
        )

    # 1. Validar los campos requeridos

    missing_fields = [
        field
        for field in FEATURE_COLUMNS
        if field not in financial_data
    ]

    if missing_fields:
        raise ValueError(
            f"Faltan variables para la predicción: "
            f"{missing_fields}"
        )

    # 2. Validar y convertir los valores

    values = {}

    for field in FEATURE_COLUMNS:

        try:
            value = float(financial_data[field])
        except (TypeError, ValueError):
            raise ValueError(
                f"El indicador {field} debe ser numérico."
            )

        if not np.isfinite(value):
            raise ValueError(
                f"El indicador {field} debe ser un número finito."
            )

        values[field] = value

    if values["total_income"] < 0:
        raise ValueError(
            "Los ingresos no pueden ser negativos."
        )

    if values["total_expenses"] < 0:
        raise ValueError(
            "Los egresos no pueden ser negativos."
        )

    # 3. Construir la entrada del modelo

    input_data = pd.DataFrame(
        [values],
        columns=FEATURE_COLUMNS
    )

    # 4. Cargar el modelo entrenado

    model, label_encoder = load_financial_risk_model()

    # 5. Ejecutar la predicción

    prediction_encoded = model.predict(input_data)

    predicted_risk = label_encoder.inverse_transform(
        prediction_encoded
    )[0]

    # 6. Calcular el nivel de confianza estimado

    probabilities = model.predict_proba(input_data)[0]

    confidence = float(
        np.max(probabilities) * 100
    )

    class_probabilities = {
        str(label_encoder.classes_[index]): round(
            float(probability) * 100,
            2
        )
        for index, probability in enumerate(probabilities)
    }

    return {
        "predicted_risk": str(predicted_risk),
        "confidence": round(confidence, 2),
        "class_probabilities": class_probabilities,
        "model_type": "RandomForestClassifier",
        "model_is_experimental": True
    }


if __name__ == "__main__":

    example_data = {
        "total_income": 5000000,
        "total_expenses": 2000000,
        "balance": 3000000,
        "profit_margin": 60,
        "expense_ratio": 40
    }

    result = predict_financial_risk(example_data)

    print("\nPREDICCIÓN DE RIESGO FINANCIERO")
    print("--------------------------------")

    print(
        f"Nivel de riesgo: {result['predicted_risk']}"
    )

    print(
        f"Confianza estimada: {result['confidence']}%"
    )

    print("\nProbabilidades por clasificación:")

    for level, probability in result[
        "class_probabilities"
    ].items():
        print(f"{level}: {probability}%")
