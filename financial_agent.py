import yfinance as yf
from database.postgres_db import log_agent_interaction

def financial_analysis_agent(symbol: str):

    ticker = yf.Ticker(symbol)
    info = ticker.info

    if not info:
        return {
            "agent": "financial_agent",
            "symbol": symbol,
            "decision": "HOLD",
            "confidence": 0,
            "reason": "No financial data"
        }

    # Extract financial metrics
    revenue_growth = info.get("revenueGrowth", 0)
    profit_margin = info.get("profitMargins", 0)
    debt_to_equity = info.get("debtToEquity", 0)
    roe = info.get("returnOnEquity", 0)
    forward_pe = info.get("forwardPE", 0)
    free_cashflow = info.get("freeCashflow", 0)

    score = 0

    # -------- Revenue Growth --------
    if revenue_growth:
        if revenue_growth > 0.15:
            score += 2
        elif revenue_growth > 0.05:
            score += 1
        elif revenue_growth < -0.05:
            score -= 2

    # -------- Profit Margin --------
    if profit_margin:
        if profit_margin > 0.20:
            score += 2
        elif profit_margin > 0.10:
            score += 1
        elif profit_margin < 0.05:
            score -= 1

    # -------- Debt Level --------
    if debt_to_equity:
        if debt_to_equity < 50:
            score += 1
        elif debt_to_equity > 200:
            score -= 2

    # -------- Return on Equity --------
    if roe:
        if roe > 0.20:
            score += 2
        elif roe > 0.10:
            score += 1
        elif roe < 0.05:
            score -= 1

    # -------- Valuation (Forward PE) --------
    if forward_pe:
        if forward_pe < 20:
            score += 1
        elif forward_pe > 50:
            score -= 1

    # -------- Cash Flow --------
    if free_cashflow and free_cashflow > 0:
        score += 1

    # -------- Final Decision --------
    if score >= 6:
        decision = "BUY"
    elif score <= -2:
        decision = "SELL"
    else:
        decision = "HOLD"
    log_agent_interaction(
        symbol,
        "financial_agent",
        decision,
        score,
        {
            "revenue_growth": revenue_growth,
            "profit_margin": profit_margin,
            "debt_to_equity": debt_to_equity,
            "roe": roe,
            "forward_pe": forward_pe,
            "free_cashflow": free_cashflow
        }
    )
    return {
        "agent": "financial_agent",
        "symbol": symbol,
        "decision": decision,
        "confidence": score,
        "metrics": {
            "revenue_growth": revenue_growth,
            "profit_margin": profit_margin,
            "debt_to_equity": debt_to_equity,
            "roe": roe,
            "forward_pe": forward_pe,
            "free_cashflow": free_cashflow
        }
    }