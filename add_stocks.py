import sqlite3

conn = sqlite3.connect("trading_system.db")
cursor = conn.cursor()

stocks = [
    ("AAPL", "Apple Inc.", "Technology"),
    ("GOOG", "Alphabet Inc.", "Technology"),
    ("MSFT", "Microsoft Corp", "Technology"),
    ("TSLA", "Tesla Inc.", "Automotive"),
    ("AMZN", "Amazon Inc.", "E-commerce"),
]

for s in stocks:
    cursor.execute("""
        INSERT OR IGNORE INTO Stocks (symbol, company_name, sector)
        VALUES (?, ?, ?)
    """, s)


conn.commit()
conn.close()

print("Stocks added successfully!")
