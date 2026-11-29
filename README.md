# LedgerIQ — Financial Audit & Anomaly Detection Platform

LedgerIQ is a Streamlit-based demonstration platform for reviewing financial records and surfacing potential control exceptions. It combines the existing expense-audit workflow, a trained transaction-risk model, and rule-based audit modules.

## Modules included

1. **Expense Audit** — rule-based and Isolation Forest anomaly detection, combined report, investigation queue.
2. **Fraud Detection** — trained Random Forest model, transaction scoring, risk grouping, investigation queue and CSV upload.
3. **Invoice Audit** — duplicate invoice numbers, tax and total mismatches, missing purchase orders, invalid amounts/dates, overdue invoices and payment-date inconsistencies.
4. **General Ledger Audit** — duplicate journal lines, invalid debit/credit values, missing references and unbalanced journals.
5. **Vendor / Procurement Audit** — duplicate tax IDs, shared bank accounts, vendor onboarding status, purchase-order and contract-limit checks.
6. **Payment Audit** — duplicate payment IDs/references, invalid amounts, missing references, invalid dates and unknown statuses.
7. **Payroll Audit** — duplicate employee-period records, amount validation, gross/net calculation checks, unusually high overtime, inactive employees and shared bank accounts.

## Technology

- Python, Pandas, NumPy, scikit-learn
- SQLite
- Streamlit and Plotly
- Joblib for model persistence

## Project setup (Windows)

Open PowerShell in the LedgerIQ project folder.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If PowerShell blocks activation, use:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the dashboard

```powershell
streamlit run app.py
```

The supplied project archive includes the existing expense and fraud reports/model, plus sample invoice, general-ledger, vendor/procurement, payment and payroll datasets. The fraud dashboard's default Kaggle report uses the precomputed `reports/fraud_predictions.csv`. The large raw Kaggle `fraudTrain.csv` and `fraudTest.csv` files are not bundled to keep the archive manageable; download them from the referenced Kaggle dataset into `data/kaggle_fraud/` only if you need to retrain or rerun the full evaluation.

## Regenerate sample datasets

Run these commands from the project root:

```powershell
python -m src.invoice_data_generator
python -m src.additional_audits
```

To regenerate the expense sample dataset and its audit pipeline:

```powershell
python src/generate_data.py
python src/rule_engine.py
python src/ml_anomaly_detector.py
python src/combined_detector.py
```

The fraud model training script requires the Kaggle training and test CSV files under `data/kaggle_fraud/`. Training is computationally intensive and is not required just to launch the dashboard when the saved model and prediction report are present.

## Important interpretation and data notes

- Included audit datasets are synthetic demonstration data; they are not actual company, bank, employee or vendor records.
- Model scores and audit flags are prioritization signals. They are not proof of fraud, misconduct, or wrongdoing.
- Review the source records and supporting documents before making a financial or employment decision.
- The fraud model is trained on the supplied Kaggle dataset and may not generalize to another institution, geography or transaction population without validation.
- The dashboard's risk bands are operational score groupings; they are not independently calibrated probabilities.
- Uploaded fraud files are processed for prediction in the app. Avoid uploading real personal or financial information unless you have authorization and an appropriate secure environment.

## Main folders

```text
LedgerIQ/
├── app.py
├── data/
├── database/
├── models/
├── reports/
├── src/
├── requirements.txt
└── README.md
```
