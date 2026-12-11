
from decimal import Decimal


def evaluate_financial_risk(financial_summary):
    """
    Evalua el riesgo financiero de un negocio
    utilizando sus indicadores financieros.
    """

    total_income = Decimal(
        str(financial_summary.get("total_income", 0))
    )

    total_expenses = Decimal(
        str(financial_summary.get("total_expenses", 0))
    )

    balance = Decimal(
        str(financial_summary.get("balance", 0))
    )

    profit_margin = Decimal(
        str(financial_summary.get("profit_margin", 0))
    )

    risk_score = 0
    observations = []

    # 1. Evaluacion del balance financiero

    if balance < 0:
        risk_score += 40
        observations.append(
            "El negocio presenta mas egresos que ingresos."
        )
    elif balance == 0:
        risk_score += 25
        observations.append(
            "El negocio no presenta utilidad en el periodo."
        )

    # 2. Evaluacion del margen de utilidad

    if total_income > 0:
        if profit_margin < 5:
            risk_score += 30
            observations.append(
                "El margen de utilidad es muy bajo."
            )
        elif profit_margin < 15:
            risk_score += 15
            observations.append(
                "El margen de utilidad requiere seguimiento."
            )
    else:
        risk_score += 30
        observations.append(
            "No se registran ingresos en el periodo."
        )

    # 3. Evaluacion de la relacion entre egresos e ingresos

    if total_income > 0:
        expense_ratio = (
            total_expenses / total_income
        ) * Decimal("100")

        if expense_ratio >= 100:
            risk_score += 30
            observations.append(
                "Los egresos igualan o superan los ingresos."
            )
        elif expense_ratio >= 85:
            risk_score += 15
            observations.append(
                "Los egresos representan una proporcion elevada."
            )
    else:
        expense_ratio = Decimal("0")

    # 4. Clasificacion del riesgo

    if risk_score >= 60:
        risk_level = "critico"
    elif risk_score >= 40:
        risk_level = "alto"
    elif risk_score >= 20:
        risk_level = "medio"
    else:
        risk_level = "bajo"

    return {
        "risk_score": min(risk_score, 100),
        "risk_level": risk_level,
        "expense_ratio": expense_ratio,
        "observations": observations
    }


def generate_financial_recommendations(risk_result):
    """
    Genera recomendaciones basadas en el resultado
    de la evaluacion financiera.
    """

    recommendations = []

    risk_level = risk_result["risk_level"]
    observations = risk_result["observations"]

    if risk_level == "critico":
        recommendations.append(
            "Revisar inmediatamente la estructura de gastos."
        )
        recommendations.append(
            "Establecer un plan de control financiero."
        )

    elif risk_level == "alto":
        recommendations.append(
            "Identificar los gastos que pueden reducirse."
        )
        recommendations.append(
            "Revisar los precios y la rentabilidad de los servicios."
        )

    elif risk_level == "medio":
        recommendations.append(
            "Monitorear los ingresos y egresos periodicamente."
        )
        recommendations.append(
            "Identificar oportunidades para mejorar el margen."
        )

    else:
        recommendations.append(
            "Mantener el seguimiento de los indicadores financieros."
        )
        recommendations.append(
            "Conservar un registro actualizado de los movimientos."
        )

    return {
        "risk_level": risk_level,
        "observations": observations,
        "recommendations": recommendations
    }
