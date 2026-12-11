
from pathlib import Path

import numpy as np
import pandas as pd

from core.config import DATA_DIR
from modules.risk_analysis import evaluate_financial_risk


FEATURE_COLUMNS = [
    "total_income",
    "total_expenses",
    "balance",
    "profit_margin",
    "expense_ratio"
]

TARGET_COLUMN = "risk_level"


def prepare_training_data(records):
    """
    Prepara registros financieros y obtiene su clasificación
    mediante el motor de reglas financieras existente.

    risk_score no se utiliza como variable de entrada del modelo.
    """

    if not records:
        raise ValueError(
            "No hay registros financieros para preparar."
        )

    prepared_records = []

    for record in records:
        if "total_income" not in record:
            raise ValueError("Falta el campo total_income.")

        if "total_expenses" not in record:
            raise ValueError("Falta el campo total_expenses.")

        total_income = float(record["total_income"])
        total_expenses = float(record["total_expenses"])

        if not np.isfinite(total_income) or not np.isfinite(total_expenses):
            raise ValueError(
                "Los valores financieros deben ser números finitos."
            )

        if total_income < 0 or total_expenses < 0:
            raise ValueError(
                "Los valores financieros no pueden ser negativos."
            )

        balance = total_income - total_expenses

        if total_income > 0:
            profit_margin = (
                balance / total_income
            ) * 100
        else:
            profit_margin = 0.0

        financial_summary = {
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": balance,
            "profit_margin": profit_margin
        }

        risk_result = evaluate_financial_risk(
            financial_summary
        )

        prepared_records.append({
            "total_income": total_income,
            "total_expenses": total_expenses,
            "balance": balance,
            "profit_margin": profit_margin,
            "expense_ratio": float(
                risk_result["expense_ratio"]
            ),
            "risk_level": risk_result["risk_level"]
        })

    dataset = pd.DataFrame(prepared_records)

    dataset = dataset[FEATURE_COLUMNS + [TARGET_COLUMN]]

    if dataset.isnull().any().any():
        raise ValueError(
            "El conjunto de datos contiene valores vacíos."
        )

    return dataset


def generate_synthetic_records(
    records_per_scenario: int = 250,
    random_state: int = 42
):
    """
    Genera escenarios financieros sintéticos para probar
    el clasificador.

    Los escenarios se distribuyen en cuatro rangos:
    bajo, medio, alto y crítico.

    Las etiquetas finales las asigna evaluate_financial_risk.
    """

    if records_per_scenario < 10:
        raise ValueError(
            "Se necesitan al menos 10 registros por escenario."
        )

    rng = np.random.default_rng(random_state)

    expense_ratio_ranges = [
        (20.0, 80.0),
        (86.0, 94.5),
        (96.0, 99.5),
        (105.0, 180.0)
    ]

    records = []

    for minimum_ratio, maximum_ratio in expense_ratio_ranges:
        for _ in range(records_per_scenario):

            total_income = float(
                rng.uniform(500000, 10000000)
            )

            expense_ratio = float(
                rng.uniform(
                    minimum_ratio,
                    maximum_ratio
                )
            )

            total_expenses = (
                total_income * expense_ratio / 100
            )

            records.append({
                "total_income": round(total_income, 2),
                "total_expenses": round(total_expenses, 2)
            })

    rng.shuffle(records)

    return records


def save_training_data(
    dataset: pd.DataFrame,
    filename: str = "training_dataset.csv"
):
    """
    Guarda el conjunto de datos preparado en la carpeta data.
    """

    if dataset.empty:
        raise ValueError(
            "No se puede guardar un conjunto de datos vacío."
        )

    if Path(filename).name != filename:
        raise ValueError(
            "El nombre del archivo no puede incluir rutas."
        )

    if not filename.lower().endswith(".csv"):
        raise ValueError(
            "El archivo debe tener extensión CSV."
        )

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    file_path = DATA_DIR / filename

    dataset.to_csv(
        file_path,
        index=False,
        encoding="utf-8-sig"
    )

    return file_path


def generate_and_save_training_data(
    records_per_scenario: int = 250,
    random_state: int = 42
):
    """
    Genera, prepara y guarda los datos sintéticos.
    """

    records = generate_synthetic_records(
        records_per_scenario=records_per_scenario,
        random_state=random_state
    )

    dataset = prepare_training_data(records)

    file_path = save_training_data(dataset)

    return dataset, file_path


if __name__ == "__main__":

    dataset, file_path = generate_and_save_training_data()

    print("\nCONJUNTO DE DATOS GENERADO")
    print("--------------------------")
    print(f"Archivo: {file_path}")
    print(f"Total de registros: {len(dataset)}")

    print("\nDistribución de niveles de riesgo:")
    print(dataset[TARGET_COLUMN].value_counts())

    print("\nPrimeros registros:")
    print(dataset.head())
