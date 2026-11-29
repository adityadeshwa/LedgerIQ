
import sqlite3
from pathlib import Path

# ==========================================
# 1. DATABASE CONNECTION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "ledgeriq.db"

connection = sqlite3.connect(DB_PATH)
cursor = connection.cursor()

# ==========================================
# 2. DUPLICATE INVOICE DETECTION
# ==========================================

print("\n" + "=" * 55)
print("1. DUPLICATE INVOICE DETECTION")
print("=" * 55)

duplicate_query = """
SELECT
    vendor,
    invoice_number,
    COUNT(*) AS invoice_count,
    SUM(amount) AS total_amount
FROM expenses
GROUP BY vendor, invoice_number
HAVING COUNT(*) > 1
ORDER BY invoice_count DESC;
"""

cursor.execute(duplicate_query)

duplicates = cursor.fetchall()

for row in duplicates[:10]:
    print(row)

print("Duplicate groups found:", len(duplicates))


# ==========================================
# 3. HIGH-VALUE EXPENSE DETECTION
# ==========================================

print("\n" + "=" * 55)
print("2. HIGH-VALUE EXPENSE DETECTION")
print("=" * 55)

high_value_query = """
SELECT
    transaction_id,
    employee,
    vendor,
    amount,
    approval_limit
FROM expenses
WHERE amount > approval_limit
ORDER BY amount DESC;
"""

cursor.execute(high_value_query)

high_value = cursor.fetchall()

print("High-value transactions:", len(high_value))

for row in high_value[:10]:
    print(row)


# ==========================================
# 4. VENDOR SPENDING ANALYSIS
# ==========================================

print("\n" + "=" * 55)
print("3. VENDOR SPENDING ANALYSIS")
print("=" * 55)

vendor_query = """
SELECT
    vendor,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount), 2) AS total_spending,
    ROUND(AVG(amount), 2) AS average_spending
FROM expenses
GROUP BY vendor
ORDER BY total_spending DESC
LIMIT 10;
"""

cursor.execute(vendor_query)

vendor_results = cursor.fetchall()

for row in vendor_results:
    print(row)


# ==========================================
# 5. EMPLOYEE BILL SPLITTING DETECTION
# ==========================================

print("\n" + "=" * 55)
print("4. EMPLOYEE BILL SPLITTING DETECTION")
print("=" * 55)

bill_splitting_query = """
SELECT
    employee,
    date,
    vendor,
    category,
    COUNT(*) AS bill_count,
    ROUND(SUM(amount), 2) AS combined_amount,
    MAX(approval_limit) AS approval_limit
FROM expenses
GROUP BY
    employee,
    date,
    vendor,
    category
HAVING
    COUNT(*) > 1
    AND SUM(amount) > MAX(approval_limit)
ORDER BY combined_amount DESC;
"""

cursor.execute(bill_splitting_query)

splitting_results = cursor.fetchall()

print("Potential bill-splitting groups:", len(splitting_results))

for row in splitting_results[:10]:
    print(row)


# ==========================================
# 6. MONTHLY EXPENSE SUMMARY
# ==========================================

print("\n" + "=" * 55)
print("5. MONTHLY EXPENSE SUMMARY")
print("=" * 55)

monthly_query = """
SELECT
    SUBSTR(date, 1, 7) AS month,
    COUNT(*) AS transaction_count,
    ROUND(SUM(amount), 2) AS total_expenses
FROM expenses
GROUP BY SUBSTR(date, 1, 7)
ORDER BY month;
"""

cursor.execute(monthly_query)

monthly_results = cursor.fetchall()

for row in monthly_results:
    print(row)


# ==========================================
# 7. CLOSE DATABASE
# ==========================================

connection.close()

print("\n" + "=" * 55)
print("SQL AUDIT ANALYSIS COMPLETED")
print("=" * 55)
