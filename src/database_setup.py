
import sqlite3
import pandas as pd
from pathlib import Path

# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

CSV_PATH = BASE_DIR / "data" / "expenses.csv"
DB_PATH = BASE_DIR / "database" / "ledgeriq.db"

DB_PATH.parent.mkdir(exist_ok=True)

# ==========================================
# 2. CHECK CSV FILE
# ==========================================

if not CSV_PATH.exists():
    raise FileNotFoundError(
        "expenses.csv not found. Run generate_data.py first."
    )

# ==========================================
# 3. LOAD CSV DATA
# ==========================================

df = pd.read_csv(CSV_PATH)

df["date"] = pd.to_datetime(
    df["date"]
).dt.strftime("%Y-%m-%d")

print("CSV loaded successfully.")
print("Total records:", len(df))

# ==========================================
# 4. CREATE SQLITE DATABASE
# ==========================================

connection = sqlite3.connect(DB_PATH)

# ==========================================
# 5. CREATE EXPENSE TABLE
# ==========================================

create_table_query = """
CREATE TABLE IF NOT EXISTS expenses (
    transaction_id TEXT PRIMARY KEY,
    date TEXT,
    vendor TEXT,
    department TEXT,
    employee TEXT,
    category TEXT,
    amount REAL,
    approval_limit REAL,
    approver TEXT,
    invoice_number TEXT,
    payment_mode TEXT,
    is_anomaly INTEGER,
    anomaly_type TEXT
);
"""

connection.execute(create_table_query)

# ==========================================
# 6. INSERT DATA INTO DATABASE
# ==========================================

df.to_sql(
    "expenses",
    connection,
    if_exists="replace",
    index=False
)

# ==========================================
# 7. CREATE INDEXES
# ==========================================

connection.execute("""
CREATE INDEX IF NOT EXISTS idx_vendor
ON expenses(vendor);
""")

connection.execute("""
CREATE INDEX IF NOT EXISTS idx_employee_date
ON expenses(employee, date);
""")

connection.execute("""
CREATE INDEX IF NOT EXISTS idx_invoice
ON expenses(invoice_number);
""")

connection.commit()

# ==========================================
# 8. VERIFY DATABASE
# ==========================================

cursor = connection.cursor()

cursor.execute("SELECT COUNT(*) FROM expenses")
total_records = cursor.fetchone()[0]

cursor.execute("""
SELECT COUNT(*)
FROM expenses
WHERE is_anomaly = 1
""")
anomaly_records = cursor.fetchone()[0]

# ==========================================
# 9. DISPLAY RESULTS
# ==========================================

print("\n" + "=" * 45)
print("LEDGERIQ DATABASE SETUP")
print("=" * 45)

print("Database created:", DB_PATH.name)
print("Total records:", total_records)
print("Anomalous records:", anomaly_records)

print("\nDatabase columns:")

cursor.execute("PRAGMA table_info(expenses)")

for column in cursor.fetchall():
    print("-", column[1])

print("\nDATABASE SETUP SUCCESSFUL")

connection.close()
