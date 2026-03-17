import streamlit as st
import hashlib
from trading_db import TradingDB
from workflow.trading_graph import build_graph
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
db = TradingDB()
graph = build_graph()


# ---------------------- Helpers --------------------------
def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


# ---------------------- Login Page ------------------------
def login_page():
    st.title("Login / Register")

    col1, col2 = st.columns(2)

    with col1:
        st.header("Login")
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            hashed = hash_password(password)
            user_id = db.login_user(username, hashed)

            if user_id:
                st.session_state.logged_in = True
                st.session_state.user_id = user_id
                st.session_state.username = username
                st.success("Logged in successfully!")
                st.rerun()
            else:
                st.error("Invalid login details.")

    with col2:
        st.header("Register")
        r_user = st.text_input("New Username")
        r_email = st.text_input("Email")
        r_pass = st.text_input("New Password", type="password")

        if st.button("Register"):
            if r_user and r_email and r_pass:
                hashed = hash_password(r_pass)
                uid = db.register_user(r_user, hashed, r_email)
                if uid:
                    st.success("Registered successfully! Now login.")
                else:
                    st.error("User already exists.")
            else:
                st.warning("Please enter all fields.")

def plot_stock_chart(symbol, decision=None):

    import yfinance as yf
    import plotly.graph_objects as go

    data = yf.download(symbol, period="6mo", interval="1d")

    if data.empty:
        return None

    # Fix MultiIndex columns if present
    if isinstance(data.columns, pd.MultiIndex):
        data.columns = data.columns.get_level_values(0)

    # Ensure numeric values
    data["Close"] = data["Close"].astype(float)

    # Moving averages
    data["MA20"] = data["Close"].rolling(20).mean()
    data["MA50"] = data["Close"].rolling(50).mean()

    fig = go.Figure()

    # Price line
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["Close"],
            mode="lines",
            name="Price",
            line=dict(color="cyan", width=2)
        )
    )

    # MA20
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["MA20"],
            mode="lines",
            name="MA20",
            line=dict(color="orange")
        )
    )

    # MA50
    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["MA50"],
            mode="lines",
            name="MA50",
            line=dict(color="yellow")
        )
    )

    # AI Signal Marker
    if decision:

        latest_price = float(data["Close"].iloc[-1])
        latest_date = data.index[-1]

        color = "gray"
        if decision == "BUY":
            color = "green"
        elif decision == "SELL":
            color = "red"

        fig.add_trace(
            go.Scatter(
                x=[latest_date],
                y=[latest_price],
                mode="markers+text",
                marker=dict(size=18, color=color),
                text=[decision],
                textposition="top center",
                name="AI Signal"
            )
        )

    fig.update_layout(
        title=f"{symbol} Price Chart",
        template="plotly_dark",
        height=500,
        xaxis_title="Date",
        yaxis_title="Price",
        showlegend=True
    )

    return fig
# ---------------------- Main App -------------------------
def main_app():

    st.sidebar.title(f"Welcome {st.session_state.username}")

    if st.sidebar.button("Logout"):
        st.session_state.clear()
        st.rerun()

    menu = st.sidebar.radio(
        "Menu",
        ["Stock Market", "AI Recommendations", "Place Order", "Portfolio", "Transactions"]
    )

    portfolio_id, cash_balance = db.get_portfolio(st.session_state.user_id)

    # -------- STOCK MARKET ----------
    if menu == "Stock Market":
        st.header("Available Stocks")

        stocks = db.get_stocks()

        if len(stocks) > 0:
            st.table(stocks)
        else:
            st.info("No stocks available. Add some below.")

        st.subheader("Add a Stock (Admin / Demo)")
        s1 = st.text_input("Symbol")
        s2 = st.text_input("Company Name")
        s3 = st.text_input("Sector")

        if st.button("Add Stock"):
            ok = db.add_stock(s1, s2, s3)
            if ok:
                st.success("Stock added successfully!")
                st.rerun()
            else:
                st.error("Error adding stock.")

    # -------- PLACE ORDER ----------
    if menu == "Place Order":
        st.header("Buy / Sell Stocks")
        st.write(f"Your Cash Balance: **₹{cash_balance:.2f}**")

        stocks = db.get_stocks()
        if not stocks:
            st.warning("No stocks available!")
            return

        stock_dict = {f"{s[1]} - {s[2]}": s[0] for s in stocks}
        selected = st.selectbox("Select Stock", list(stock_dict.keys()))
        stock_id = stock_dict[selected]

        order_type = st.radio("Order Type", ["BUY", "SELL"])
        qty = st.number_input("Quantity", min_value=1)
        price = st.number_input("Price", min_value=1.0)

        if st.button("Execute Order"):
            if order_type == "BUY":
                ok, msg = db.buy_stock(portfolio_id, stock_id, qty, price)
            else:
                ok, msg = db.sell_stock(portfolio_id, stock_id, qty, price)

            if ok:
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)

    # -------- PORTFOLIO ----------
    if menu == "Portfolio":
        st.header("Your Portfolio")
        st.write(f"Cash Balance: **₹{cash_balance:.2f}**")

        holdings = db.get_holdings(portfolio_id)

        if holdings:
            st.table(holdings)
        else:
            st.info("You have no holdings.")

    # -------- TRANSACTIONS ----------
    if menu == "Transactions":
        st.header("Transaction History")

        tx = db.get_transactions(portfolio_id)

        if tx:
            st.table(tx)
        else:
            st.info("No transactions recorded yet.")

    # -------- AI RECOMMENDATIONS ----------
    if menu == "AI Recommendations":

        st.header("🤖 Multi-Agent AI Stock Analysis")

        stocks = db.get_stocks()

        if not stocks:
            st.warning("No stocks available.")
            return

        symbols = {s[1]: (s[2], s[0]) for s in stocks}

        selected_symbol = st.selectbox("Select Stock", symbols.keys())

        if st.button("Analyze Stock"):

            result = graph.invoke({"symbol": selected_symbol})
            st.divider()

            st.subheader("Stock Price Chart")

            chart = plot_stock_chart(
                selected_symbol,
                result["llm_analysis"]["final_recommendation"]
            )

            if chart:
                st.plotly_chart(chart, use_container_width=True)
            else:
                st.warning("No price data available.")

            st.divider()

            st.subheader("Agent Signals")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Technical Agent",
                    result["technical_result"]["decision"]
                )

            with col2:
                st.metric(
                    "News Agent",
                    result["news_result"]["decision"]
                )

            with col3:
                st.metric(
                    "Financial Agent",
                    result["financial_result"]["decision"]
                )

            st.divider()

            st.subheader("Rule-Based Aggregated Decision")

            st.success(result["final_decision"])

            st.divider()

            st.subheader("AI Analyst Final Decision")

            llm = result["llm_analysis"]

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Recommendation",
                    llm["final_recommendation"]
                )

            with col2:
                st.metric(
                    "Confidence",
                    llm["confidence"]
                )

            st.write("### Reasoning")

            st.info(llm["reasoning"])


# ---------------------- ROUTER -----------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if st.session_state.logged_in:
    main_app()
else:
    login_page()