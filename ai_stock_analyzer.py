import yfinance as yf
import pandas as pd


# ------------------ DATA FETCH ------------------
def fetch_stock_data(symbol, period="6mo"):
    stock = yf.Ticker(symbol)
    df = stock.history(period=period)
    return df


# ------------------ FEATURE ENGINEERING ------------------
def compute_indicators(df):
    # Safety check
    if df is None or df.empty or len(df) < 50:
        return None

    df["MA20"] = df["Close"].rolling(20).mean()
    df["MA50"] = df["Close"].rolling(50).mean()

    latest = df.iloc[-1]

    trend = "Bullish" if latest["MA20"] > latest["MA50"] else "Bearish"

    return {
        "price": round(latest["Close"], 2),
        "ma20": round(latest["MA20"], 2),
        "ma50": round(latest["MA50"], 2),
        "volume": int(latest["Volume"]),
        "trend": trend
    }


# ------------------ SCORING ------------------
def score_stock(features):
    if features is None:
        return None

    score = 0
    if features["trend"] == "Bullish":
        score += 2
    if features["price"] > features["ma20"]:
        score += 1
    return score



# ------------------ LLM RECOMMENDATION ------------------
def llm_recommendation(symbol, company, features, score):
    return "AI analysis temporarily disabled (migrating to LangGraph agents)"




