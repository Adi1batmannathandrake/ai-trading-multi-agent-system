from sqlalchemy import create_engine, text
import json
import datetime

DATABASE_URL = "postgresql://postgres:Meera%40123@localhost:5432/trading_ai"

engine = create_engine(DATABASE_URL)


def log_agent_interaction(symbol, agent_name, decision, confidence, data):

    query = text("""
        INSERT INTO agent_interactions
        (symbol, agent_name, decision, confidence, data_json, created_at)
        VALUES (:symbol, :agent, :decision, :confidence, :data, :time)
    """)

    with engine.begin() as conn:
        conn.execute(
            query,
            {
                "symbol": symbol,
                "agent": agent_name,
                "decision": decision,
                "confidence": confidence,
                "data": json.dumps(data),
                "time": datetime.datetime.utcnow()
            }
        )
def get_recent_agent_logs(symbol, limit=10):

    query = text("""
        SELECT agent_name, decision, confidence, created_at
        FROM agent_interactions
        WHERE symbol = :symbol
        ORDER BY created_at DESC
        LIMIT :limit
    """)

    with engine.begin() as conn:
        rows = conn.execute(query, {"symbol": symbol, "limit": limit}).fetchall()

    history = []

    for r in rows:
        history.append({
            "agent": r[0],
            "decision": r[1],
            "confidence": r[2],
            "time": str(r[3])
        })

    return history