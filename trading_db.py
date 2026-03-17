import sqlite3
import hashlib
import os

# ----------------------------------------
# FIX: Always create DB inside THIS folder
# ----------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_NAME = os.path.join(BASE_DIR, "trading_system.db")


# -------------------- INITIALIZE DATABASE ----------------------
def init_database():
    conn = sqlite3.connect(DATABASE_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Stocks (
            stock_id INTEGER PRIMARY KEY AUTOINCREMENT,
            symbol TEXT UNIQUE NOT NULL,
            company_name TEXT NOT NULL,
            sector TEXT
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Portfolios (
            portfolio_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            cash_balance REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES Users(user_id)
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS PortfolioHoldings (
            holding_id INTEGER PRIMARY KEY AUTOINCREMENT,
            portfolio_id INTEGER NOT NULL,
            stock_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL DEFAULT 0,
            average_buy_price REAL NOT NULL DEFAULT 0,
            FOREIGN KEY (portfolio_id) REFERENCES Portfolios(portfolio_id),
            FOREIGN KEY (stock_id) REFERENCES Stocks(stock_id),
            UNIQUE (portfolio_id, stock_id)
        );
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Transactions (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            portfolio_id INTEGER NOT NULL,
            stock_id INTEGER NOT NULL,
            transaction_type TEXT NOT NULL CHECK(transaction_type IN ('BUY','SELL')),
            quantity INTEGER NOT NULL,
            price_at_transaction REAL NOT NULL,
            total_amount REAL NOT NULL,
            transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (portfolio_id) REFERENCES Portfolios(portfolio_id),
            FOREIGN KEY (stock_id) REFERENCES Stocks(stock_id)
        );
    """)

    conn.commit()
    conn.close()


# Run DB initialization once
init_database()


# -------------------- DATABASE ACCESS CLASS ----------------------
class TradingDB:
    def __init__(self, db_name=DATABASE_NAME):
        self.db_name = db_name
        self.conn = None
        self.cursor = None

    def connect(self):
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_name, check_same_thread=False)
            self.cursor = self.conn.cursor()

    def execute(self, query, params=()):
        try:
            self.connect()
            self.cursor.execute(query, params)
            self.conn.commit()
            return True
        except Exception as e:
            print("DB ERROR:", e)
            return False

    def fetch_one(self, query, params=()):
        self.connect()
        self.cursor.execute(query, params)
        return self.cursor.fetchone()

    def fetch_all(self, query, params=()):
        self.connect()
        self.cursor.execute(query, params)
        return self.cursor.fetchall()

    # -------------------- USERS --------------------
    def register_user(self, username, password_hash, email):
        ok = self.execute(
            "INSERT INTO Users (username, password_hash, email) VALUES (?, ?, ?)",
            (username, password_hash, email)
        )
        if ok:
            user_id = self.cursor.lastrowid
            self.execute("INSERT INTO Portfolios (user_id) VALUES (?)", (user_id,))
            return user_id
        return None

    def login_user(self, username, password_hash):
        row = self.fetch_one(
            "SELECT user_id FROM Users WHERE username=? AND password_hash=?",
            (username, password_hash)
        )
        return row[0] if row else None

    # -------------------- STOCKS --------------------
    def add_stock(self, symbol, company, sector):
        return self.execute(
            "INSERT INTO Stocks (symbol, company_name, sector) VALUES (?, ?, ?)",
            (symbol.upper(), company, sector)
        )

    def get_stocks(self):
        return self.fetch_all(
            "SELECT stock_id, symbol, company_name, sector FROM Stocks ORDER BY symbol ASC"
        )

    # -------------------- PORTFOLIO --------------------
    def get_portfolio(self, user_id):
        return self.fetch_one(
            "SELECT portfolio_id, cash_balance FROM Portfolios WHERE user_id=?",
            (user_id,)
        )

    def update_cash(self, portfolio_id, amount):
        return self.execute(
            "UPDATE Portfolios SET cash_balance = cash_balance + ? WHERE portfolio_id=?",
            (amount, portfolio_id)
        )

    # -------------------- BUY / SELL --------------------
    def buy_stock(self, portfolio_id, stock_id, qty, price):
        total = qty * price

        # Check cash
        balance = self.fetch_one(
            "SELECT cash_balance FROM Portfolios WHERE portfolio_id=?",
            (portfolio_id,)
        )[0]

        if balance < total:
            return False, "Not enough cash!"

        # Deduct cash
        self.update_cash(portfolio_id, -total)

        # Update holdings
        self.execute("""
            INSERT INTO PortfolioHoldings (portfolio_id, stock_id, quantity, average_buy_price)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(portfolio_id, stock_id)
            DO UPDATE SET quantity = quantity + excluded.quantity
        """, (portfolio_id, stock_id, qty, price))

        # Record transaction
        self.execute("""
            INSERT INTO Transactions 
            (portfolio_id, stock_id, transaction_type, quantity, price_at_transaction, total_amount)
            VALUES (?, ?, 'BUY', ?, ?, ?)
        """, (portfolio_id, stock_id, qty, price, total))

        return True, "BUY SUCCESSFUL"

    def sell_stock(self, portfolio_id, stock_id, qty, price):
        holding = self.fetch_one("""
            SELECT quantity FROM PortfolioHoldings
            WHERE portfolio_id=? AND stock_id=?
        """, (portfolio_id, stock_id))

        if not holding or holding[0] < qty:
            return False, "Not enough stock!"

        new_qty = holding[0] - qty
        revenue = qty * price

        # Update holdings
        if new_qty == 0:
            self.execute("DELETE FROM PortfolioHoldings WHERE portfolio_id=? AND stock_id=?",
                         (portfolio_id, stock_id))
        else:
            self.execute("""
                UPDATE PortfolioHoldings 
                SET quantity=? 
                WHERE portfolio_id=? AND stock_id=?
            """, (new_qty, portfolio_id, stock_id))

        # Add cash
        self.update_cash(portfolio_id, revenue)

        # Record transaction
        self.execute("""
            INSERT INTO Transactions 
            (portfolio_id, stock_id, transaction_type, quantity, price_at_transaction, total_amount)
            VALUES (?, ?, 'SELL', ?, ?, ?)
        """, (portfolio_id, stock_id, qty, price, revenue))

        return True, "SELL SUCCESSFUL"

    # -------------------- HOLDINGS --------------------
    def get_holdings(self, portfolio_id):
        return self.fetch_all("""
            SELECT s.symbol, s.company_name, ph.quantity, ph.average_buy_price
            FROM PortfolioHoldings ph
            JOIN Stocks s ON ph.stock_id = s.stock_id
            WHERE ph.portfolio_id=?
        """, (portfolio_id,))

    # -------------------- TRANSACTIONS --------------------
    def get_transactions(self, portfolio_id):
        return self.fetch_all("""
            SELECT s.symbol, t.transaction_type, t.quantity, t.price_at_transaction, 
                   t.total_amount, t.transaction_date
            FROM Transactions t
            JOIN Stocks s ON t.stock_id = s.stock_id
            WHERE t.portfolio_id=?
            ORDER BY t.transaction_date DESC
        """, (portfolio_id,))
