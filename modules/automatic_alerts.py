
from sqlalchemy.orm import Session

from database.models import FinancialAlert

from modules.financial_alerts import create_financial_alert
from modules.risk_analysis import evaluate_financial_risk

from ml.predict_risk import predict_financial_risk


def generate_automatic_financial_alert(
    db: Session,
    business_id: int,
    financial_summary: dict
):
    """
    Analiza los indicadores financieros, consulta el modelo
    de Machine Learning y genera una alerta cuando corresponde.
    """

    required_fields = [
        "total_income",
        "total_expenses",
        "balance",
        "profit_margin"
    ]

    for field in required_fields:
        if field not in financial_summary:
            raise ValueError(
                f"Falta el indicador financiero: {field}"
            )

    # 1. Evaluación mediante reglas financieras

    rule_result = evaluate_financial_risk(
        financial_summary
    )

    # 2. Preparación de las cinco variables del modelo

    prediction_data = {
        "total_income": float(
            financial_summary["total_income"]
        ),
        "total_expenses": float(
            financial_summary["total_expenses"]
        ),
        "balance": float(
            financial_summary["balance"]
        ),
        "profit_margin": float(
            financial_summary["profit_margin"]
        ),
        "expense_ratio": float(
            rule_result["expense_ratio"]
        )
    }

    # 3. Predicción mediante Machine Learning

    prediction = predict_financial_risk(
        prediction_data
    )

    predicted_level = prediction["predicted_risk"]
    confidence = prediction["confidence"]

    # 4. Clasificación de gravedad de la alerta

    severity_mapping = {
        "bajo": None,
        "medio": "media",
        "alto": "alta",
        "critico": "critica"
    }

    severity = severity_mapping.get(
        predicted_level
    )

    if severity is None:
        return {
            "alert_created": False,
            "reason": (
                "No se requiere una alerta según la predicción."
            ),
            "predicted_level": predicted_level,
            "confidence": confidence
        }

    # 5. Evitar duplicar alertas pendientes equivalentes

    alert_title = "Riesgo financiero detectado"

    existing_alert = db.query(FinancialAlert).filter(
        FinancialAlert.business_id == business_id,
        FinancialAlert.alert_type == "riesgo_financiero",
        FinancialAlert.title == alert_title,
        FinancialAlert.status == "pendiente"
    ).first()

    if existing_alert is not None:
        return {
            "alert_created": False,
            "reason": (
                "Ya existe una alerta financiera pendiente."
            ),
            "alert_id": existing_alert.id,
            "predicted_level": predicted_level,
            "confidence": confidence
        }

    # 6. Construcción de la descripción

    description = (
        f"Se detectó un nivel de riesgo financiero: "
        f"{predicted_level}. "
        f"El motor de reglas clasificó el riesgo como "
        f"{rule_result['risk_level']}. "
        f"El modelo estima una confianza de "
        f"{confidence}%. "
        f"Se recomienda revisar los indicadores financieros."
    )

    extra_data = {
        "predicted_level": predicted_level,
        "rule_based_level": rule_result["risk_level"],
        "risk_score": rule_result["risk_score"],
        "confidence": confidence,
        "expense_ratio": prediction_data["expense_ratio"],
        "observations": rule_result["observations"],
        "class_probabilities": prediction.get(
            "class_probabilities", {}
        ),
        "model_type": prediction.get(
            "model_type",
            "RandomForestClassifier"
        ),
        "model_is_experimental": True
    }

    # 7. Registro de la alerta en PostgreSQL

    alert = create_financial_alert(
        db=db,
        business_id=business_id,
        alert_type="riesgo_financiero",
        severity=severity,
        title=alert_title,
        description=description,
        extra_data=extra_data
    )

    return {
        "alert_created": True,
        "alert_id": alert.id,
        "predicted_level": predicted_level,
        "severity": severity,
        "confidence": confidence
    }
