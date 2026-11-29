## 🚀 Live Demo

**[Open LedgerIQ Application](https://ledgeriq-2msrshkmsdmps2kbw64acn.streamlit.app/)**

# LedgerIQ — Financial Audit & Anomaly Detection Platform

LedgerIQ is a Streamlit-based financial audit and anomaly detection demonstration platform. It combines rule-based audit checks, machine learning-based anomaly detection, and a trained transaction-risk model to identify unusual financial records for further investigation.

## Modules Included

1. **Expense Audit** — Rule-based checks, Isolation Forest anomaly detection, combined audit reports and investigation queue.
2. **Fraud Detection** — Trained Random Forest model, transaction scoring, risk grouping and CSV upload.
3. **Invoice Audit** — Duplicate invoice numbers, tax and total mismatches, missing purchase orders and payment irregularities.
4. **General Ledger Audit** — Duplicate journal entries, debit-credit validation, missing references and unbalanced journals.
5. **Vendor / Procurement Audit** — Duplicate tax IDs, shared bank accounts, vendor onboarding and purchase-order checks.
6. **Payment Audit** — Duplicate payment references, invalid amounts, missing references and payment-status checks.
7. **Payroll Audit** — Duplicate employee-period records, gross/net validation, overtime checks and shared bank-account detection.
8. **Audit History** — Stores audit execution history using SQLite.

## Technology Stack

- Python
- Pandas and NumPy
- Scikit-learn
- Streamlit
- Plotly
- SQLite
- Joblib

## Installation (Windows)

### 1. Clone the Repository

```powershell
git clone https://github.com/adityadeshwa/LedgerIQ.git
cd LedgerIQ
```

### 2. Create a Virtual Environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks virtual environment activation, use:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Download the Fraud Detection Model

The trained model is distributed separately because of GitHub's regular file-size limit.

Download:

[LedgerIQ Fraud Detection Model — v1
