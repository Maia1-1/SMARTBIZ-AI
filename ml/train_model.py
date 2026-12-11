
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

from core.config import DATA_DIR


MODEL_DIR = Path(__file__).resolve().parent / "models"

DATASET_PATH = DATA_DIR / "training_dataset.csv"

MODEL_PATH = MODEL_DIR / "financial_risk_model.pkl"

ENCODER_PATH = MODEL_DIR / "risk_label_encoder.pkl"


FEATURE_COLUMNS = [
    "total_income",
    "total_expenses",
    "balance",
    "profit_margin",
    "expense_ratio"
]

TARGET_COLUMN = "risk_level"


def train_financial_model():
    """
    Entrena y evalúa el modelo de clasificación de riesgo financiero.

    Utiliza datos sintéticos preparados previamente.
    """

    # 1. Comprobar que existe el conjunto de datos

    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"No se encontró el conjunto de datos: {DATASET_PATH}. "
            "Ejecuta primero python -m ml.data_preparation"
        )

    # 2. Cargar los datos

    dataset = pd.read_csv(DATASET_PATH)

    required_columns = FEATURE_COLUMNS + [TARGET_COLUMN]

    missing_columns = [
        column
        for column in required_columns
        if column not in dataset.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Faltan columnas en el conjunto de datos: "
            f"{missing_columns}"
        )

    dataset = dataset[required_columns].copy()

    if len(dataset) < 40:
        raise ValueError(
            "Se necesitan al menos 40 registros para entrenar "
            "y evaluar el modelo."
        )

    # 3. Validar los datos

    dataset[FEATURE_COLUMNS] = dataset[
        FEATURE_COLUMNS
    ].apply(pd.to_numeric, errors="coerce")

    if dataset[required_columns].isnull().any().any():
        raise ValueError(
            "El conjunto de datos contiene valores vacíos "
            "o no numéricos."
        )

    if not np.isfinite(
        dataset[FEATURE_COLUMNS].to_numpy(dtype=float)
    ).all():
        raise ValueError(
            "El conjunto de datos contiene valores infinitos."
        )

    if (dataset[["total_income", "total_expenses"]] < 0).any().any():
        raise ValueError(
            "Los ingresos y egresos no pueden ser negativos."
        )

    dataset[TARGET_COLUMN] = (
        dataset[TARGET_COLUMN]
        .astype(str)
        .str.strip()
        .str.lower()
    )

    if dataset[TARGET_COLUMN].nunique() < 2:
        raise ValueError(
            "Se necesitan al menos dos niveles de riesgo "
            "diferentes para entrenar."
        )

    class_counts = dataset[TARGET_COLUMN].value_counts()

    if (class_counts < 2).any():
        raise ValueError(
            "Cada nivel de riesgo necesita al menos dos registros."
        )

    # 4. Separar variables de entrada y etiquetas

    X = dataset[FEATURE_COLUMNS]

    y = dataset[TARGET_COLUMN]

    label_encoder = LabelEncoder()

    y_encoded = label_encoder.fit_transform(y)

    # 5. Dividir datos para entrenamiento y evaluación

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y_encoded,
        test_size=0.25,
        random_state=42,
        stratify=y_encoded
    )

    # 6. Crear y entrenar el modelo

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=4,
        min_samples_leaf=2,
        random_state=42,
        class_weight="balanced"
    )

    model.fit(X_train, y_train)

    # 7. Evaluar el modelo con datos separados

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    weighted_f1 = f1_score(
        y_test,
        predictions,
        average="weighted",
        zero_division=0
    )

    report = classification_report(
        y_test,
        predictions,
        labels=np.arange(len(label_encoder.classes_)),
        target_names=label_encoder.classes_,
        zero_division=0
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=np.arange(len(label_encoder.classes_))
    )

    # 8. Guardar el modelo y el codificador

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        model,
        MODEL_PATH
    )

    joblib.dump(
        label_encoder,
        ENCODER_PATH
    )

    # 9. Mostrar resultados

    print("\nENTRENAMIENTO COMPLETADO")
    print("------------------------")

    print(f"Registros totales: {len(dataset)}")
    print(f"Registros de entrenamiento: {len(X_train)}")
    print(f"Registros de evaluación: {len(X_test)}")

    print("\nDistribución de clases:")
    print(class_counts.to_string())

    print("\nExactitud (Accuracy):")
    print(f"{accuracy * 100:.2f}%")

    print("\nF1 ponderado:")
    print(f"{weighted_f1 * 100:.2f}%")

    print("\nInforme de clasificación:")
    print(report)

    print("\nMatriz de confusión:")
    print(matrix)

    print("\nArchivos guardados:")
    print(MODEL_PATH)
    print(ENCODER_PATH)

    return (
        model,
        label_encoder,
        len(dataset),
        list(label_encoder.classes_),
        str(MODEL_PATH)
    )


if __name__ == "__main__":

    train_financial_model()

