from langgraph.graph import StateGraph, END
from typing import TypedDict

# import agents
from agents.technical_agent import technical_analysis_agent
from agents.news_agent import news_sentiment_agent
from agents.financial_agent import financial_analysis_agent
from services.llm_reasoner import llm_trade_decision

# -----------------------------
# Graph State
# -----------------------------
class TradingState(TypedDict):
    symbol: str
    technical_result: dict
    news_result: dict
    financial_result: dict
    final_decision: str
    llm_analysis: dict


# -----------------------------
# Technical Agent Node
# -----------------------------
def run_technical_agent(state: TradingState):

    symbol = state["symbol"]

    result = technical_analysis_agent(symbol)

    return {
        "technical_result": result
    }
# -----------------------------
# News Agent Node
# -----------------------------
def run_news_agent(state: TradingState):

    symbol = state["symbol"]

    result = news_sentiment_agent(symbol)

    return {
        "news_result": result
    }

# -----------------------------
# Financial Agent Node
# -----------------------------
def run_financial_agent(state: TradingState):

    symbol = state["symbol"]

    result = financial_analysis_agent(symbol)

    return {
        "financial_result": result
    }


# -----------------------------
# Decision Aggregator
# -----------------------------
def aggregate_decision(state):

    tech = state["technical_result"]
    news = state["news_result"]
    financial = state["financial_result"]

    tech_dec = tech["decision"]
    news_dec = news["decision"]
    fin_dec = financial["decision"]

    decisions = [tech_dec, news_dec, fin_dec]

    buy_count = decisions.count("BUY")
    sell_count = decisions.count("SELL")

    if buy_count > sell_count:
        rule_decision = "BUY"
    elif sell_count > buy_count:
        rule_decision = "SELL"
    else:
        rule_decision = "HOLD"

    state["final_decision"] = rule_decision

    # LLM reasoning layer
    llm_output = llm_trade_decision(
        state["symbol"],
        tech,
        news,
        financial,
        rule_decision
    )

    state["llm_analysis"] = llm_output

    return state

# -----------------------------
# Build LangGraph Workflow
# -----------------------------
def build_graph():

    graph = StateGraph(TradingState)

    # add nodes
    graph.add_node("technical_agent", run_technical_agent)
    graph.add_node("news_agent", run_news_agent)
    graph.add_node("financial_agent", run_financial_agent)

    graph.add_node("aggregator", aggregate_decision)

    # entry points (parallel agents)
    graph.set_entry_point("technical_agent")
    graph.set_entry_point("news_agent")
    graph.set_entry_point("financial_agent")

    # edges → aggregator
    graph.add_edge("technical_agent", "aggregator")
    graph.add_edge("news_agent", "aggregator")
    graph.add_edge("financial_agent", "aggregator")

    # final step
    graph.add_edge("aggregator", END)

    return graph.compile()