from ai_stock_analyzer import fetch_stock_data, compute_indicators, score_stock
from database.postgres_db import log_agent_interaction

def technical_analysis_agent(symbol: str):
    df = fetch_stock_data(symbol)

    features = compute_indicators(df)

    if features is None:
        return {
            "agent": "technical_agent",
            "decision": "HOLD",
            "confidence": 0,
            "reason": "Insufficient data"
        }

    score = score_stock(features)

    if score >= 2:
        decision = "BUY"
    elif score <= 0:
        decision = "SELL"
    else:
        decision = "HOLD"

    log_agent_interaction(
        symbol,
        "technical_agent",
        decision,
        score,
        features
    )

    return {
        "agent": "technical_agent",
        "symbol": symbol,
        "decision": decision,
        "confidence": score,
        "features": features
    }