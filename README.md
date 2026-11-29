# LedgerIQ — Financial Audit & Anomaly Detection Platform

LedgerIQ is a Python and Streamlit-based financial audit demonstration platform designed to identify potential anomalies, transaction risks, and financial control exceptions.

It combines rule-based audit checks, machine learning techniques, and interactive dashboards to support financial record reviews.

## Modules

1. **Expense Audit** — Rule-based checks, Isolation Forest anomaly detection, combined audit reports, and investigation queues.
2. **Fraud Detection** — Random Forest-based transaction risk scoring, risk grouping, and investigation workflows.
3. **Invoice Audit** — Duplicate invoice detection, tax and total mismatches, missing purchase orders, invalid amounts, and overdue invoices.
4. **General Ledger Audit** — Duplicate journal entries, debit-credit validation, missing references, and unbalanced journals.
5. **Vendor / Procurement Audit** — Duplicate tax IDs, shared bank accounts, vendor onboarding checks, and purchase-order validation.
6. **Payment Audit** — Duplicate payment references, invalid amounts, missing references, and payment status checks.
7. **Payroll Audit** — Duplicate employee-period records, salary validation, overtime checks, and payroll inconsistencies.

## Technology Stack

- **Programming Language:** Python
- **Data Processing:** Pandas, NumPy
- **Machine Learning:** Scikit-learn
- **Database:** SQLite
- **Dashboard:** Streamlit
## Download Trained Fraud Detection Model

The trained Random Forest model is available separately because of GitHub's file-size limit.

[Download fraud_detection_model.pkl (103 MB)](https://github.com/adityadeshwa/LedgerIQ/releases/download/v1.0.0/fraud_detection_model.pkl)

After downloading, place the file inside the project's `models` folder.

Expected location:

```text
LedgerIQ/
└── models/
    └── fraud_detection_model.pkl
```

## Installation and Run

```powershell
git clone https://github.com/adityadeshwa/LedgerIQ.git
cd LedgerIQ
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

Download the model before using the Fraud Detection module.
