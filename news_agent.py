import datetime
import requests
import os
from database.postgres_db import log_agent_interaction
from dotenv import load_dotenv

load_dotenv()

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")


def news_sentiment_agent(symbol: str):
    today = datetime.date.today()
    week_ago = today - datetime.timedelta(days=7)

    from_date = week_ago.strftime("%Y-%m-%d")
    to_date = today.strftime("%Y-%m-%d")
    url = f"https://finnhub.io/api/v1/company-news?symbol={symbol}&from={from_date}&to={to_date}&token={FINNHUB_API_KEY}"

    response = requests.get(url)

    if response.status_code != 200:
        return {
            "agent": "news_agent",
            "decision": "HOLD",
            "confidence": 0,
            "reason": "News API failed"
        }

    articles = response.json()

    if not articles:
        return {
            "agent": "news_agent",
            "decision": "HOLD",
            "confidence": 0,
            "reason": "No news found"
        }

    positive_keywords = [
        "rise", "rises", "surge", "surges", "growth", "beat",
        "upgrade", "strong", "record", "profit", "bullish",
        "gain", "gains", "expansion"
    ]

    negative_keywords = [
        "fall", "falls", "drop", "drops", "decline", "loss",
        "downgrade", "weak", "lawsuit", "investigation",
        "bearish", "cut", "miss"
    ]


    score = 0

    for article in articles[:20]:

        title = article["headline"].lower()

        for word in positive_keywords:
            if word in title:
                score += 1

        for word in negative_keywords:
            if word in title:
                score -= 1

    if score >= 5:
        decision = "BUY"
    elif score <= -5:
        decision = "SELL"
    else:
        decision = "HOLD"
    print("Fetched articles:", len(articles))
    log_agent_interaction(
        symbol,
        "news_agent",
        decision,
        score,
        {"articles_analyzed": len(articles)}
    )
    return {
        "agent": "news_agent",
        "symbol": symbol,
        "decision": decision,
        "confidence": score
    }