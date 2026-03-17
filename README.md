# 🤖 AI Trading Multi-Agent System

A modern AI-powered stock analysis system where multiple specialized agents analyze stocks independently, and a reasoning model combines their outputs to produce a final investment decision.

---

## 🚀 Overview

| Component | Technology |
|-----------|------------|
| 🧠 Multi-agent analysis | LangGraph |
| 🗄️ Memory & Logs | PostgreSQL |
| 🤖 LLM Reasoning | Ollama (phi3) |
| 📡 Observability | Langfuse |
| 📊 Dashboard | Streamlit |

---

## 🧩 Architecture
```
Streamlit UI
     ↓
LangGraph Workflow
     ↓
[Technical Agent | News Agent | Financial Agent]
     ↓
PostgreSQL (Agent Logs / Memory)
     ↓
Decision Aggregator
     ↓
LLM Reasoner (Ollama - phi3)
     ↓
Langfuse (Observability)
     ↓
Final Recommendation
```

---

## 🧠 How It Works

1. User selects a stock in the Streamlit dashboard
2. LangGraph triggers the multi-agent workflow
3. Each agent independently analyzes the stock
4. Agent outputs are stored in PostgreSQL
5. Aggregator combines all signals
6. LLM reasons over signals + historical context
7. Langfuse logs the full reasoning trace
8. Final recommendation is displayed in the UI

---

## 🤖 AI Agents

### 📊 Technical Agent
- Uses moving averages (MA20, MA50)
- Detects bullish / bearish trends
- Outputs: `BUY` / `SELL` / `HOLD`

### 📰 News Agent
- Analyzes sentiment from stock-related news
- Detects positive / negative market signals

### 💰 Financial Agent
Evaluates company fundamentals:
- Revenue growth
- Profit margin
- Debt-to-equity ratio
- Return on Equity (ROE)

---

## 🧠 LLM Reasoning

- **Model:** `phi3` via Ollama
- **Inputs:** Agent outputs + aggregated decision + historical logs
- **Output:**
```json
{
  "final_recommendation": "BUY",
  "confidence": 7,
  "reasoning": "Strong technical momentum supported by positive news sentiment and healthy fundamentals..."
}
```

---

## 📡 Observability (Langfuse)

Tracks:
- LLM prompts & responses
- Metadata and decision flow
- Full agent reasoning traces

Helps monitor and debug AI behavior across all runs.

---

## 🗄️ Database Schema (PostgreSQL)

**Table:** `agent_interactions`

| Column | Type |
|--------|------|
| `id` | SERIAL PRIMARY KEY |
| `symbol` | TEXT |
| `agent_name` | TEXT |
| `decision` | TEXT |
| `confidence` | FLOAT |
| `data_json` | JSONB |
| `created_at` | TIMESTAMP |

Used for storing agent outputs, historical memory, and LLM context.

---

## 🛠️ Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/ai-trading-multi-agent-system.git
cd ai-trading-multi-agent-system
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file in the root directory:
```env
LANGFUSE_PUBLIC_KEY=your_public_key
LANGFUSE_SECRET_KEY=your_secret_key
LANGFUSE_HOST=https://cloud.langfuse.com
DATABASE_URL=postgresql://username:password@localhost:5432/trading_ai
```

### 4. Setup PostgreSQL Database
```sql
CREATE DATABASE trading_ai;

CREATE TABLE agent_interactions (
    id SERIAL PRIMARY KEY,
    symbol TEXT,
    agent_name TEXT,
    decision TEXT,
    confidence FLOAT,
    data_json JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 5. Run the Application
```bash
streamlit run app.py
```

---

## 📊 Features

- 🔍 AI-powered stock recommendations
- 📈 Price charts with technical indicators
- 💼 Portfolio tracking
- 💳 Buy / Sell simulation
- 🧾 Transaction history
- 📡 LLM observability via Langfuse

---

## ⚠️ Current Limitations

- Simple aggregation logic
- Limited number of agents
- No real-time data streaming
- Basic sentiment analysis

---

## 🚀 Future Improvements

- Reinforcement learning agents
- Portfolio optimization engine
- Real-time market data streaming
- Cloud deployment (Docker / Kubernetes)
- Advanced risk modeling

---

## 🧰 Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)
![LangChain](https://img.shields.io/badge/LangGraph-000000?style=for-the-badge&logo=chainlink&logoColor=white)

| Library | Purpose |
|---------|---------|
| `streamlit` | Dashboard UI |
| `langgraph` | Agent orchestration |
| `postgresql` | Memory & storage |
| `ollama` | Local LLM (phi3) |
| `langfuse` | Observability |
| `plotly` | Charts & visualization |
| `yfinance` | Market data |

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

> ⚠️ **Disclaimer:** This project is for educational purposes only. It does not constitute financial advice. Always do your own research before making investment decisions.
