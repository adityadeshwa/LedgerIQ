from src.additional_audits import load_and_audit

from src.audit_history import (
    save_audit_run,
    get_audit_history
)
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from pathlib import Path
from html import escape
import hashlib
import io

from src.invoice_audit_engine import audit_invoices, load_invoices
from src.invoice_analytics import (
    generate_overall_summary,
    generate_vendor_analysis,
    generate_issue_analysis
)
from src.additional_audits import load_and_audit


# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="LedgerIQ | Financial Audit Intelligence",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent

REPORT_PATH = BASE_DIR / "reports" / "combined_audit_results.csv"
FRAUD_REPORT_PATH = BASE_DIR / "reports" / "fraud_predictions.csv"

BLUE = "#4778E8"
GREEN = "#20B99A"
RED = "#E66C78"
ORANGE = "#F2A65A"


# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #101b30;
    --navy-light: #203653;
    --blue: #4778e8;
    --green: #1f8b24;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f4f6fb;
    color: #17243b;
}

.block-container {
    max-width: 1550px;
    padding-top: 1.6rem;
    padding-bottom: 2.5rem;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #101b30 0%, #172944 100%);
    border-right: 1px solid #263954;
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.5rem 1.1rem;
}

.brand-wrap {
    padding: 8px 4px 23px;
}

.brand-symbol {
    display: inline-flex;
    width: 40px;
    height: 40px;
    border-radius: 12px;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #4778e8, #20b99a);
    color: white;
    font-size: 23px;
    font-weight: 800;
    margin-right: 9px;
    vertical-align: middle;
}

.brand-name {
    display: inline-block;
    vertical-align: middle;
    color: white;
    font-family: Manrope, sans-serif;
    font-size: 25px;
    font-weight: 800;
    letter-spacing: -1px;
}

.brand-tag {
    color: #91a1ba;
    font-size: 9px;
    letter-spacing: 2px;
    margin-top: 8px;
    font-weight: 700;
}

.side-label {
    color: #8295b1;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.8px;
    margin: 20px 0 10px;
}

.nav-active {
    background: linear-gradient(90deg, #294d83, #203b64);
    border: 1px solid #3b5e91;
    border-radius: 10px;
    padding: 13px;
    color: white;
    font-size: 13px;
    font-weight: 700;
    margin-bottom: 8px;
}

.side-note {
    margin-top: 28px;
    border-top: 1px solid #2b3a52;
    padding-top: 17px;
    color: #91a1ba;
    font-size: 11px;
    line-height: 1.9;
}

/* SIDEBAR DROPDOWNS */

[data-testid="stSidebar"] [data-testid="stSelectbox"] label {
    color: #e5eefc !important;
    font-size: 13px !important;
    font-weight: 700 !important;
    margin-bottom: 8px !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background: #ffffff !important;
    border: 1.5px solid #1F8B24 !important;
    border-radius: 10px !important;
    min-height: 48px !important;
    box-shadow: 0 2px 5px rgba(0,0,0,.12) !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] input {
    color: #17243b !important;
    -webkit-text-fill-color: #17243b !important;
    font-weight: 600 !important;
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] [data-baseweb="select"] svg {
    fill: #616161 !important;
    color: #616161 !important;
}

[data-baseweb="popover"] {
    background: #616161 !important;
    border: 1px solid #777777 !important;
    border-radius: 10px !important;
    overflow: hidden !important;
    box-shadow: 0 10px 25px rgba(0,0,0,.25) !important;
}

[data-baseweb="popover"] [role="listbox"] {
    background: #616161 !important;
    padding: 5px !important;
}

[data-baseweb="popover"] [role="option"] {
    background: #616161 !important;
    color: white !important;
    border-radius: 6px !important;
    min-height: 38px !important;
}

[data-baseweb="popover"] [role="option"] * {
    background: transparent !important;
    color: white !important;
    -webkit-text-fill-color: white !important;
}

[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="popover"] [role="option"][aria-selected="true"] {
    background: #818181 !important;
}

/* HEADER */

.eyebrow {
    color: #4778e8;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.page-title {
    color: #15233a;
    font-family: Manrope, sans-serif;
    font-size: 35px;
    font-weight: 800;
    letter-spacing: -1.3px;
}

.page-subtitle {
    color: #7d899c;
    font-size: 13px;
    margin-top: 6px;
}

/* HERO */

.hero {
    background: linear-gradient(115deg, #142440 0%, #203e70 65%, #315d9c 100%);
    border-radius: 17px;
    padding: 25px 27px;
    margin: 23px 0;
    box-shadow: 0 9px 24px rgba(28,57,99,.13);
}

.hero-kicker {
    color: #b9ccef;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero-title {
    color: white;
    font-family: Manrope, sans-serif;
    font-size: 23px;
    font-weight: 800;
    margin-top: 8px;
}

.hero-copy {
    color: #d2def2;
    font-size: 12px;
    margin-top: 6px;
}

.hero-pill {
    display: inline-block;
    margin-top: 15px;
    background: rgba(32,185,154,.17);
    border: 1px solid rgba(90,220,191,.35);
    color: #a2f0d9;
    border-radius: 30px;
    padding: 6px 11px;
    font-size: 10px;
    font-weight: 700;
}

/* KPI CARDS */

.kpi-card {
    background: white;
    border: 1px solid #e8edf4;
    border-radius: 15px;
    padding: 18px;
    min-height: 135px;
    box-shadow: 0 5px 17px rgba(22,40,70,.035);
}

.kpi-top {
    display: flex;
    justify-content: space-between;
    align-items: center;
}

.kpi-label {
    color: #7d899b;
    font-size: 11px;
    font-weight: 700;
}

.kpi-icon {
    width: 34px;
    height: 34px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 17px;
}

.kpi-value {
    color: #17243b;
    font-family: Manrope, sans-serif;
    font-size: 26px;
    font-weight: 800;
    margin-top: 12px;
    letter-spacing: -.7px;
}

.kpi-foot {
    color: #929caf;
    font-size: 10px;
    margin-top: 4px;
}

/* SECTIONS */

.section-head {
    color: #17243b;
    font-family: Manrope, sans-serif;
    font-size: 19px;
    font-weight: 800;
}

.section-sub {
    color: #8995a8;
    font-size: 11px;
    margin-top: 4px;
    margin-bottom: 14px;
}

.panel-title {
    color: #25344d;
    font-size: 13px;
    font-weight: 800;
}

/* CHARTS */

div[data-testid="stPlotlyChart"] {
    background: white;
    border: 1px solid #e9edf4;
    border-radius: 14px;
    padding: 8px;
    box-shadow: 0 4px 15px rgba(22,40,70,.025);
}

/* TABLE */

div[data-testid="stDataFrame"] {
    background: white;
    border: 1px solid #e5eaf2;
    border-radius: 12px;
    overflow: hidden;
}

/* DETAILS */

.detail-card {
    background: white;
    border: 1px solid #e7ecf3;
    border-radius: 13px;
    padding: 17px;
    min-height: 82px;
}

.detail-label {
    color: #8591a3;
    font-size: 10px;
    font-weight: 700;
}

.detail-value {
    color: #17243b;
    font-size: 15px;
    font-weight: 800;
    margin-top: 8px;
    overflow-wrap: anywhere;
}

/* BUTTONS */

.stDownloadButton button {
    background: #172e50 !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
}

.stDownloadButton button:hover {
    background: #31598c !important;
    color: white !important;
}

[data-testid="stSidebar"] .stButton button {
    background: linear-gradient(135deg, #4778e8, #315ca8) !important;
    color: white !important;
    border: 1px solid #638de0 !important;
    border-radius: 11px !important;
    min-height: 48px !important;
    font-weight: 700 !important;
    box-shadow: 0 5px 14px rgba(35,80,155,.25) !important;
}

/* FOOTER */

.footer {
    border-top: 1px solid #e5eaf1;
    margin-top: 35px;
    padding-top: 18px;
    text-align: center;
    color: #97a1b1;
    font-size: 10px;
}

hr {
    border-color: #e6ebf2 !important;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# COMMON FUNCTIONS
# =====================================================

def create_kpi(label, value, icon, color, footer):
    return f"""
    <div class="kpi-card">
        <div class="kpi-top">
            <div class="kpi-label">{label}</div>
            <div class="kpi-icon" style="background:{color}18;color:{color}">
                {icon}
            </div>
        </div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-foot">{footer}</div>
    </div>
    """


def page_header(eyebrow, title, subtitle):
    st.markdown(
        f'<div class="eyebrow">{eyebrow}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="page-title">{title}</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def show_footer():
    st.markdown("""
    <div class="footer">
        <b>LedgerIQ</b> · Financial Audit Intelligence Platform<br>
        Built with Python · Pandas · Scikit-learn · Plotly · Streamlit
    </div>
    """, unsafe_allow_html=True)


def show_hero(kicker, title, copy, pill):
    st.markdown(f"""
    <div class="hero">
        <div class="hero-kicker">{kicker}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-copy">{copy}</div>
        <div class="hero-pill">● &nbsp; {pill}</div>
    </div>
    """, unsafe_allow_html=True)


def show_detail_card(label, value):
    st.markdown(
        f"""
        <div class="detail-card">
            <div class="detail-label">{escape(str(label))}</div>
            <div class="detail-value">{escape(str(value))}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# DATA LOADING
# =====================================================

@st.cache_data
def load_expense_report(path, modified):

    data = pd.read_csv(path)

    if "date" in data.columns:
        data["date"] = pd.to_datetime(
            data["date"], errors="coerce"
        )

    for col in ["amount", "approval_limit", "anomaly_score"]:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col], errors="coerce"
            )

    for col in ["rule_flag", "ml_prediction", "combined_flag"]:
        if col in data.columns:
            data[col] = (
                data[col].astype(str).str.lower().str.strip()
                .map({
                    "true": True,
                    "false": False,
                    "1": True,
                    "0": False
                })
                .fillna(False)
                .astype(bool)
            )

    return data


@st.cache_data
def load_fraud_report(path, modified):

    data = pd.read_csv(path)

    if "transaction_date" in data.columns:
        data["transaction_date"] = pd.to_datetime(
            data["transaction_date"], errors="coerce"
        )

    for col in ["amount", "fraud_probability", "fraud_prediction"]:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col], errors="coerce"
            )

    if "fraud_prediction" in data.columns:
        data["fraud_prediction"] = (
            data["fraud_prediction"].fillna(0).astype(int)
        )

    return data


# =====================================================
# UPLOADED FRAUD FILE PROCESSING
# =====================================================

def process_uploaded_fraud_file(file_bytes, file_name):

    # ---------------------------------------------
    # 1. READ UPLOADED FILE
    # ---------------------------------------------

    extension = Path(file_name).suffix.lower()

    try:
        if extension == ".csv":
            uploaded_data = pd.read_csv(
                io.BytesIO(file_bytes)
            )

        elif extension == ".xlsx":
            uploaded_data = pd.read_excel(
                io.BytesIO(file_bytes),
                engine="openpyxl"
            )

        else:
            raise ValueError(
                "Unsupported file format. Upload CSV or XLSX."
            )

    except ValueError:
        raise

    except Exception as error:
        raise ValueError(
            f"Unable to read uploaded file. Check that it is a valid "
            f"CSV or XLSX file. Details: {error}"
        )

    # ---------------------------------------------
    # 2. CHECK EMPTY FILE
    # ---------------------------------------------

    if uploaded_data.empty:
        raise ValueError(
            "Uploaded file contains no transactions."
        )

    # Work on a copy to preserve the original DataFrame.
    uploaded_data = uploaded_data.copy()

    # ---------------------------------------------
    # 3. CHECK REQUIRED COLUMNS
    # ---------------------------------------------

    required_columns = [
        "trans_date_trans_time",
        "amt",
        "city_pop",
        "lat",
        "long",
        "merch_lat",
        "merch_long"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in uploaded_data.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    # ---------------------------------------------
    # 4. VALIDATE MISSING VALUES
    # ---------------------------------------------

    missing_counts = (
        uploaded_data[required_columns]
        .isna()
        .sum()
    )

    missing_counts = missing_counts[
        missing_counts > 0
    ]

    if not missing_counts.empty:

        details = ", ".join(
            f"{col}: {count}"
            for col, count in missing_counts.items()
        )

        raise ValueError(
            "Missing values detected in required columns. "
            "Please correct the file and upload again. "
            + details
        )

    # ---------------------------------------------
    # 5. VALIDATE DATE VALUES
    # ---------------------------------------------

    parsed_dates = pd.to_datetime(
        uploaded_data["trans_date_trans_time"],
        errors="coerce"
    )

    invalid_dates = parsed_dates.isna()

    if invalid_dates.any():
        raise ValueError(
            f"{int(invalid_dates.sum()):,} invalid transaction dates "
            "found. Please check the trans_date_trans_time column."
        )

    # ---------------------------------------------
    # 6. VALIDATE NUMERIC VALUES
    # ---------------------------------------------

    numeric_columns = [
        "amt",
        "city_pop",
        "lat",
        "long",
        "merch_lat",
        "merch_long"
    ]

    for col in numeric_columns:

        uploaded_data[col] = pd.to_numeric(
            uploaded_data[col],
            errors="coerce"
        )

        invalid_count = int(
            uploaded_data[col].isna().sum()
        )

        if invalid_count > 0:
            raise ValueError(
                f"{invalid_count:,} invalid or non-numeric values "
                f"found in column '{col}'."
            )

        if not uploaded_data[col].map(
            lambda value: pd.notna(value) and abs(value) != float("inf")
        ).all():
            raise ValueError(
                f"Column '{col}' contains infinite or invalid values."
            )

    # ---------------------------------------------
    # 7. VALIDATE AMOUNT AND POPULATION
    # ---------------------------------------------

    if (uploaded_data["amt"] < 0).any():
        raise ValueError(
            "Negative transaction amounts are not supported."
        )

    if (uploaded_data["city_pop"] < 0).any():
        raise ValueError(
            "City population cannot contain negative values."
        )

    # ---------------------------------------------
    # 8. VALIDATE GEOGRAPHIC COORDINATES
    # ---------------------------------------------

    latitude_columns = ["lat", "merch_lat"]
    longitude_columns = ["long", "merch_long"]

    for col in latitude_columns:

        invalid = ~uploaded_data[col].between(-90, 90)

        if invalid.any():
            raise ValueError(
                f"{int(invalid.sum()):,} invalid latitude values "
                f"found in '{col}'. Valid range: -90 to 90."
            )

    for col in longitude_columns:

        invalid = ~uploaded_data[col].between(-180, 180)

        if invalid.any():
            raise ValueError(
                f"{int(invalid.sum()):,} invalid longitude values "
                f"found in '{col}'. Valid range: -180 to 180."
            )

    # ---------------------------------------------
    # 9. HANDLE OPTIONAL DISPLAY COLUMNS
    # ---------------------------------------------

    if "merchant" not in uploaded_data.columns:
        uploaded_data["merchant"] = "Unknown Merchant"

    if "category" not in uploaded_data.columns:
        uploaded_data["category"] = "Unknown Category"

    uploaded_data["merchant"] = (
        uploaded_data["merchant"]
        .fillna("Unknown Merchant")
        .astype(str)
    )

    uploaded_data["category"] = (
        uploaded_data["category"]
        .fillna("Unknown Category")
        .astype(str)
    )

    # ---------------------------------------------
    # 10. SHOW PRIVACY-FRIENDLY PREVIEW
    # ---------------------------------------------

    safe_preview_columns = [
        "trans_date_trans_time",
        "merchant",
        "category",
        "amt"
    ]

    st.markdown(
        '<div class="section-head">Uploaded File Preview</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"{len(uploaded_data):,} transactions loaded. "
        "Required data validation passed."
    )

    st.dataframe(
        uploaded_data[safe_preview_columns].head(10),
        use_container_width=True,
        hide_index=True
    )

    st.success(
        "File validation successful. No invalid required values found."
    )

    # ---------------------------------------------
    # 11. RUN FRAUD PREDICTION
    # ---------------------------------------------

    from src.fraud_predict import predict_fraud_data

    predictions = predict_fraud_data(uploaded_data)

    if predictions.empty:
        raise ValueError(
            "The model returned an empty prediction report."
        )

    return predictions



# =====================================================
# SIDEBAR - MODULE SELECTOR
# =====================================================

with st.sidebar:

    st.markdown("""
    <div class="brand-wrap">
        <span class="brand-symbol">L</span>
        <span class="brand-name">LedgerIQ</span>
        <div class="brand-tag">FINANCIAL AUDIT INTELLIGENCE</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="side-label">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    selected_module = st.selectbox(
        "Select Module",
        [
            "Expense Audit",
            "Fraud Detection",
            "Invoice Audit",
            "General Ledger Audit",
            "Vendor / Procurement Audit",
            "Payment Audit",
            "Payroll Audit",
            "Audit History"
        ],
        key="selected_module"
    )

    st.markdown(
        f'<div class="nav-active">◈ &nbsp; {escape(selected_module)}</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    if st.button("↻ Refresh Dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("""
    <div class="side-note">
        <b>LEDGERIQ v1.0</b><br>
        AI-assisted financial auditing<br>
        Python · Machine Learning · Streamlit
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# MODULE 1 - EXPENSE AUDIT
# =====================================================

if selected_module == "Expense Audit":

    # LOAD EXPENSE REPORT

    if not REPORT_PATH.exists():
        st.error("Combined audit report not found.")
        st.code("python src/combined_detector.py")
        st.stop()

    try:
        df = load_expense_report(
            str(REPORT_PATH),
            REPORT_PATH.stat().st_mtime
        )
    except Exception as error:
        st.error(f"Unable to load report: {error}")
        st.stop()

    required_columns = [
        "transaction_id", "date", "vendor", "department",
        "employee", "category", "amount", "approval_limit",
        "invoice_number", "payment_mode", "rule_flag",
        "ml_prediction", "anomaly_score", "combined_flag",
        "detection_method", "risk_status"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        st.error(f"Missing columns in report: {missing}")
        st.stop()

    # EXPENSE FILTERS

    with st.sidebar:

        st.markdown(
            '<div class="side-label">DATA FILTERS</div>',
            unsafe_allow_html=True
        )

        vendors = sorted(
            df["vendor"].dropna().astype(str).unique().tolist()
        )

        categories = sorted(
            df["category"].dropna().astype(str).unique().tolist()
        )

        methods = sorted(
            df["detection_method"].dropna().astype(str).unique().tolist()
        )

        vendor_choice = st.selectbox(
            "Vendor",
            ["All Vendors"] + vendors,
            key="vendor_choice"
        )

        category_choice = st.selectbox(
            "Category",
            ["All Categories"] + categories,
            key="category_choice"
        )

        method_choice = st.selectbox(
            "Detection Method",
            ["All Methods"] + methods,
            key="method_choice"
        )

    # APPLY FILTERS

    view = df.copy()

    if vendor_choice != "All Vendors":
        view = view[
            view["vendor"].astype(str) == vendor_choice
        ]

    if category_choice != "All Categories":
        view = view[
            view["category"].astype(str) == category_choice
        ]

    if method_choice != "All Methods":
        view = view[
            view["detection_method"].astype(str) == method_choice
        ]

    # HEADER

    page_header(
        "INTELLIGENT FINANCIAL OPERATIONS",
        "Audit Overview",
        "Your financial activity, risk signals and audit insights — all in one place."
    )

    show_hero(
        "LEDGERIQ INTELLIGENCE CENTER",
        "Your financial audit command center.",
        "Monitor transactions, review unusual patterns and prioritize financial investigations.",
        "EXPENSE AUDIT MODULE ACTIVE"
    )

    # KPI CARDS

    total = len(view)
    flagged = int(view["combined_flag"].sum())
    normal = total - flagged

    risk_percentage = flagged / total * 100 if total else 0
    expense = view["amount"].sum()

    st.markdown(
        '<div class="section-head">Performance Snapshot</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">A quick overview of the selected transaction records.</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(
            create_kpi(
                "Total Transactions", f"{total:,}", "▤", BLUE,
                "Records in current view"
            ),
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            create_kpi(
                "Flagged Transactions", f"{flagged:,}", "⚑", RED,
                f"{risk_percentage:.2f}% of records"
            ),
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            create_kpi(
                "No Flag", f"{normal:,}", "✓", GREEN,
                "Transactions not flagged"
            ),
            unsafe_allow_html=True
        )

    with c4:
        st.markdown(
            create_kpi(
                "Total Expense Value", f"₹{expense:,.0f}", "₹", ORANGE,
                "Combined expense amount"
            ),
            unsafe_allow_html=True
        )

    # FINANCIAL ANALYTICS

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-head">Financial Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Understand risk distribution and detection activity.</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1, 1.35])

    with left:

        st.markdown(
            '<div class="panel-title">Risk Distribution</div>',
            unsafe_allow_html=True
        )

        fig = go.Figure(
            data=[
                go.Pie(
                    labels=["No Flag", "Needs Investigation"],
                    values=[normal, flagged],
                    hole=0.74,
                    marker=dict(
                        colors=["#20B99A", "#E66C78"],
                        line=dict(color="white", width=4)
                    ),
                    textinfo="percent",
                    hovertemplate=(
                        "%{label}<br>%{value:,} transactions"
                        "<extra></extra>"
                    )
                )
            ]
        )

        fig.update_layout(
            height=330,
            margin=dict(t=25, b=20, l=10, r=10),
            paper_bgcolor="white",
            legend=dict(
                orientation="h",
                y=-0.05,
                x=0.5,
                xanchor="center",
                font=dict(size=10, color="#526078")
            ),
            annotations=[
                dict(
                    text=(
                        f"<b>{flagged:,}</b><br>"
                        "<span style='font-size:10px'>FLAGGED</span>"
                    ),
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=21, color="#17243B")
                )
            ]
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        st.markdown(
            '<div class="panel-title">Detection Breakdown</div>',
            unsafe_allow_html=True
        )

        method_data = (
            view["detection_method"]
            .value_counts()
            .rename_axis("Method")
            .reset_index(name="Transactions")
            .sort_values("Transactions")
        )

        fig2 = px.bar(
            method_data,
            x="Transactions",
            y="Method",
            orientation="h",
            color="Method",
            color_discrete_sequence=[
                "#4778E8", "#20B99A", "#F2A65A", "#8C78C8"
            ]
        )

        fig2.update_layout(
            height=330,
            margin=dict(t=25, b=20, l=5, r=15),
            paper_bgcolor="white",
            plot_bgcolor="white",
            showlegend=False,
            xaxis_title="Number of transactions",
            yaxis_title="",
            font=dict(color="#65738A", size=10),
            xaxis=dict(gridcolor="#edf0f5"),
            yaxis=dict(gridcolor="rgba(0,0,0,0)")
        )

        st.plotly_chart(fig2, use_container_width=True)

    # MONTHLY EXPENSE TREND

    st.markdown(
        '<div class="section-head">Monthly Expense Trend</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Track expense movement across the selected records.</div>',
        unsafe_allow_html=True
    )

    trend = view.dropna(subset=["date"]).copy()

    if not trend.empty:

        trend["Month"] = (
            trend["date"].dt.to_period("M").astype(str)
        )

        monthly = (
            trend.groupby("Month", as_index=False)
            .agg(Expense=("amount", "sum"))
        )

        fig3 = go.Figure()

        fig3.add_trace(
            go.Scatter(
                x=monthly["Month"],
                y=monthly["Expense"],
                mode="lines+markers",
                line=dict(
                    color="#4778E8", width=3, shape="spline"
                ),
                marker=dict(size=7, color="#4778E8"),
                fill="tozeroy",
                fillcolor="rgba(71,120,232,.10)",
                hovertemplate=(
                    "%{x}<br>₹%{y:,.0f}<extra></extra>"
                )
            )
        )

        fig3.update_layout(
            height=280,
            margin=dict(t=20, b=20, l=10, r=10),
            paper_bgcolor="white",
            plot_bgcolor="white",
            xaxis_title="",
            yaxis_title="Expense Amount (₹)",
            font=dict(color="#718097", size=10),
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="#edf0f5")
        )

        st.plotly_chart(fig3, use_container_width=True)

    else:
        st.info("No date data available.")

    # INVESTIGATION QUEUE

    st.markdown(
        '<div class="section-head">Investigation Queue</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Prioritize flagged transactions for human review.</div>',
        unsafe_allow_html=True
    )

    flagged_view = view[
        view["combined_flag"]
    ].copy()

    search_col, sort_col = st.columns([2, 1])

    with search_col:
        search = st.text_input(
            "Search transactions",
            placeholder="Search transaction ID, vendor or employee..."
        )

    with sort_col:
        sort_by = st.selectbox(
            "Sort by",
            [
                "Highest Anomaly Score",
                "Highest Amount",
                "Latest Date"
            ]
        )

    if search.strip():

        query = search.strip()

        mask = (
            flagged_view["transaction_id"].astype(str).str.contains(
                query, case=False, na=False
            )
            |
            flagged_view["vendor"].astype(str).str.contains(
                query, case=False, na=False
            )
            |
            flagged_view["employee"].astype(str).str.contains(
                query, case=False, na=False
            )
        )

        flagged_view = flagged_view[mask]

    if sort_by == "Highest Anomaly Score":
        flagged_view = flagged_view.sort_values(
            "anomaly_score",
            ascending=False,
            na_position="last"
        )

    elif sort_by == "Highest Amount":
        flagged_view = flagged_view.sort_values(
            "amount", ascending=False
        )

    else:
        flagged_view = flagged_view.sort_values(
            "date", ascending=False
        )

    st.caption(
        f"{len(flagged_view):,} flagged transactions in current view."
    )

    # INVESTIGATION TABLE

    if not flagged_view.empty:

        display_columns = [
            "transaction_id", "date", "vendor", "employee",
            "category", "amount", "detection_method",
            "anomaly_score", "risk_status"
        ]

        table = flagged_view[display_columns].copy()

        table["date"] = table["date"].dt.strftime("%d %b %Y")

        table["amount"] = table["amount"].map(
            lambda x: f"₹{x:,.2f}" if pd.notna(x) else "N/A"
        )

        table["anomaly_score"] = table[
            "anomaly_score"
        ].round(4)

        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True,
            height=400
        )

    else:
        st.info("No flagged transactions match your search.")

    # TRANSACTION INSPECTOR

    st.markdown(
        '<div class="section-head">Transaction Inspector</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Inspect an individual flagged transaction.</div>',
        unsafe_allow_html=True
    )

    if not flagged_view.empty:

        selected_id = st.selectbox(
            "Select Transaction",
            flagged_view["transaction_id"].astype(str).tolist()
        )

        record = flagged_view[
            flagged_view["transaction_id"].astype(str) == selected_id
        ].iloc[0]

        d1, d2, d3 = st.columns(3)

        with d1:
            show_detail_card("TRANSACTION ID", record["transaction_id"])

        with d2:
            show_detail_card("VENDOR", record["vendor"])

        with d3:
            show_detail_card("EMPLOYEE", record["employee"])

        st.markdown("<br>", unsafe_allow_html=True)

        d1, d2, d3 = st.columns(3)

        with d1:
            show_detail_card(
                "EXPENSE AMOUNT",
                f"₹{record['amount']:,.2f}"
            )

        with d2:
            show_detail_card(
                "APPROVAL LIMIT",
                f"₹{record['approval_limit']:,.2f}"
            )

        with d3:
            score = record["anomaly_score"]
            score_text = f"{score:.4f}" if pd.notna(score) else "N/A"
            show_detail_card("ANOMALY SCORE", score_text)

        st.markdown("**Detection Method**")
        st.info(str(record["detection_method"]))

        st.markdown("**Audit Explanation**")

        reasons = record.get("risk_reasons", "")

        if pd.notna(reasons) and str(reasons).strip():
            st.warning(str(reasons))

        elif record["detection_method"] == "ML Only":
            st.info(
                "The machine learning model detected an unusual "
                "transaction pattern. Further review is recommended."
            )

        else:
            st.info("No additional rule-based explanation available.")

    else:
        st.info("No transaction is available for inspection.")

    # REPORTS AND EXPORTS

    st.markdown(
        '<div class="section-head">Reports & Exports</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Download the currently filtered audit report.</div>',
        unsafe_allow_html=True
    )

    export_df = view.drop(
        columns=["is_anomaly", "anomaly_type"],
        errors="ignore"
    )

    st.download_button(
        label="↓  Download Audit Report",
        data=export_df.to_csv(index=False).encode("utf-8"),
        file_name="LedgerIQ_Audit_Report.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.warning(
        "Audit Notice: A flagged transaction indicates a potential "
        "anomaly requiring human review. It is not proof of fraud."
    )

    show_footer()


# =====================================================
# MODULE 2 - FRAUD DETECTION
# =====================================================

elif selected_module == "Fraud Detection":

    # FRAUD HEADER

    page_header(
        "INTELLIGENT TRANSACTION MONITORING",
        "Fraud Detection",
        "Monitor suspicious transactions and review machine learning predictions."
    )

    show_hero(
        "LEDGERIQ FRAUD INTELLIGENCE",
        "Transaction risk monitoring.",
        "Identify unusual transaction patterns using machine learning.",
        "FRAUD DETECTION MODULE ACTIVE"
    )

    # =================================================
    # DATA SOURCE SELECTOR
    # =================================================

    st.markdown(
        '<div class="section-head">Choose Data Source</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Use the existing Kaggle report or upload a new transaction file.</div>',
        unsafe_allow_html=True
    )

    data_source = st.radio(
        "Fraud Detection Data Source",
        [
            "Kaggle Test Dataset",
            "Upload CSV / Excel"
        ],
        horizontal=True,
        key="fraud_data_source"
    )

    fraud_df = None

    # =================================================
    # OPTION 1 - KAGGLE REPORT
    # =================================================

    if data_source == "Kaggle Test Dataset":

        if not FRAUD_REPORT_PATH.exists():
            st.error("Fraud prediction report not found.")
            st.info(
                "Run the prediction script first to generate the report."
            )
            st.code("python src/fraud_predict.py")
            st.stop()

        try:
            fraud_df = load_fraud_report(
                str(FRAUD_REPORT_PATH),
                FRAUD_REPORT_PATH.stat().st_mtime
            )

        except Exception as error:
            st.error(f"Unable to load fraud report: {error}")
            st.stop()

        st.success("Showing predictions from the original Kaggle test dataset.")

    # =================================================
    # OPTION 2 - UPLOAD CSV / EXCEL
    # =================================================

    elif data_source == "Upload CSV / Excel":

        st.markdown(
            '<div class="section-head">Upload Transaction File</div>',
            unsafe_allow_html=True
        )

        st.markdown(
            '<div class="section-sub">Upload a CSV or XLSX file containing supported transaction columns.</div>',
            unsafe_allow_html=True
        )

        with st.expander("Required file format and columns"):

            st.markdown("""
            Your uploaded file must contain these columns:

            | Required column | Purpose |
            |---|---|
            | `trans_date_trans_time` | Transaction date and time |
            | `amt` | Transaction amount |
            | `city_pop` | Customer city population |
            | `lat` | Customer latitude |
            | `long` | Customer longitude |
            | `merch_lat` | Merchant latitude |
            | `merch_long` | Merchant longitude |

            Optional display columns:

            - `merchant`
            - `category`

            The model does not require an `is_fraud` column.
            """)

            st.caption(
                "This model is trained on a specific credit-card transaction "
                "schema. Arbitrary company expense files are not automatically compatible."
            )

        uploaded_file = st.file_uploader(
            "Choose a transaction file",
            type=["csv", "xlsx"],
            key="fraud_upload_file"
        )

        if uploaded_file is None:

            st.info(
                "Upload a CSV or Excel file to begin fraud analysis."
            )

            st.stop()

        file_bytes = uploaded_file.getvalue()

        file_hash = hashlib.sha256(file_bytes).hexdigest()

        # If a different file is uploaded, discard old results.
        previous_hash = st.session_state.get(
            "uploaded_fraud_hash"
        )

        if previous_hash != file_hash:

            st.session_state.pop(
                "uploaded_fraud_results", None
            )

            st.session_state.pop(
                "uploaded_fraud_hash", None
            )

            st.session_state.pop(
                "uploaded_fraud_filename", None
            )

        st.caption(
            f"Selected file: {uploaded_file.name} "
            f"({len(file_bytes) / (1024 * 1024):.2f} MB)"
        )

        if st.button(
            "Run Fraud Detection",
            type="primary",
            use_container_width=True,
            key="run_uploaded_fraud"
        ):

            try:

                with st.spinner(
                    "Validating file and analyzing transactions..."
                ):

                    predictions = process_uploaded_fraud_file(
                        file_bytes,
                        uploaded_file.name
                    )

                    st.session_state[
                        "uploaded_fraud_results"
                    ] = predictions

                    st.session_state[
                        "uploaded_fraud_hash"
                    ] = file_hash

                    st.session_state[
                        "uploaded_fraud_filename"
                    ] = uploaded_file.name

                st.success(
                    "Fraud analysis completed successfully."
                )

            except Exception as error:

                st.error(
                    f"Unable to process uploaded file: {error}"
                )

                st.stop()

        # Use results only if they belong to the current file.
        if (
            st.session_state.get("uploaded_fraud_hash")
            == file_hash
            and "uploaded_fraud_results" in st.session_state
        ):

            fraud_df = st.session_state[
                "uploaded_fraud_results"
            ].copy()

            st.success(
                f"Showing predictions for "
                f"{st.session_state['uploaded_fraud_filename']}"
            )

        else:

            st.info(
                "Click 'Run Fraud Detection' to generate predictions."
            )

            st.stop()

    # =================================================
    # VALIDATE PREDICTION REPORT
    # =================================================

    fraud_required = [
        "transaction_date",
        "merchant",
        "category",
        "amount",
        "fraud_probability",
        "fraud_prediction",
        "risk_status"
    ]

    missing = [
        col for col in fraud_required
        if col not in fraud_df.columns
    ]

    if missing:
        st.error(
            f"Missing columns in fraud prediction report: {missing}"
        )
        st.stop()

    if fraud_df.empty:
        st.warning("No transactions available for analysis.")
        st.stop()

    fraud_df = fraud_df.copy()

    fraud_df["transaction_date"] = pd.to_datetime(
        fraud_df["transaction_date"],
        errors="coerce"
    )

    fraud_df["amount"] = pd.to_numeric(
        fraud_df["amount"],
        errors="coerce"
    )

    fraud_df["fraud_probability"] = pd.to_numeric(
        fraud_df["fraud_probability"],
        errors="coerce"
    )

    fraud_df["fraud_prediction"] = pd.to_numeric(
        fraud_df["fraud_prediction"],
        errors="coerce"
    ).fillna(0).astype(int)

    fraud_df["merchant"] = (
        fraud_df["merchant"].fillna("Unknown Merchant").astype(str)
    )

    fraud_df["category"] = (
        fraud_df["category"].fillna("Unknown Category").astype(str)
    )

    # =================================================
    # FRAUD KPIs
    # =================================================

    total = len(fraud_df)

    flagged = int(
        (fraud_df["fraud_prediction"] == 1).sum()
    )

    normal = total - flagged

    risk_percentage = (
        flagged / total * 100 if total else 0
    )

    flagged_amount = fraud_df.loc[
        fraud_df["fraud_prediction"] == 1,
        "amount"
    ].sum()

    st.markdown(
        '<div class="section-head">Fraud Monitoring Snapshot</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Overview of model-scored transactions.</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(
            create_kpi(
                "Total Transactions",
                f"{total:,}",
                "▤",
                BLUE,
                "Transactions analyzed"
            ),
            unsafe_allow_html=True
        )

    with c2:
        st.markdown(
            create_kpi(
                "Flagged Transactions",
                f"{flagged:,}",
                "⚑",
                RED,
                f"{risk_percentage:.2f}% of records"
            ),
            unsafe_allow_html=True
        )

    with c3:
        st.markdown(
            create_kpi(
                "No Fraud Flag",
                f"{normal:,}",
                "✓",
                GREEN,
                "Not flagged by model"
            ),
            unsafe_allow_html=True
        )

    with c4:
        st.markdown(
            create_kpi(
                "Flagged Transaction Value",
                f"${flagged_amount:,.2f}",
                "$",
                ORANGE,
                "Value requiring review"
            ),
            unsafe_allow_html=True
        )

    # =================================================
    # FRAUD ANALYTICS
    # =================================================

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-head">Fraud Analytics</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Understand the distribution of model predictions.</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns([1, 1.35])

    with left:

        st.markdown(
            '<div class="panel-title">Prediction Distribution</div>',
            unsafe_allow_html=True
        )

        fraud_pie = go.Figure(
            data=[
                go.Pie(
                    labels=["No Fraud Flag", "Flagged"],
                    values=[normal, flagged],
                    hole=0.74,
                    marker=dict(
                        colors=["#20B99A", "#E66C78"],
                        line=dict(color="white", width=4)
                    ),
                    textinfo="percent",
                    hovertemplate=(
                        "%{label}<br>%{value:,} transactions"
                        "<extra></extra>"
                    )
                )
            ]
        )

        fraud_pie.update_layout(
            height=330,
            paper_bgcolor="white",
            margin=dict(t=25, b=20, l=10, r=10),
            legend=dict(
                orientation="h",
                y=-0.05,
                x=0.5,
                xanchor="center"
            ),
            annotations=[
                dict(
                    text=(
                        f"<b>{flagged:,}</b><br>"
                        "<span style='font-size:10px'>FLAGGED</span>"
                    ),
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(size=21, color="#17243B")
                )
            ]
        )

        st.plotly_chart(
            fraud_pie,
            use_container_width=True
        )

    with right:

        st.markdown(
            '<div class="panel-title">Highest Fraud Probabilities</div>',
            unsafe_allow_html=True
        )

        top = fraud_df.nlargest(
            10, "fraud_probability"
        ).copy()

        top["merchant"] = top["merchant"].astype(str)

        fraud_bar = px.bar(
            top.sort_values("fraud_probability"),
            x="fraud_probability",
            y="merchant",
            orientation="h",
            color="fraud_probability",
            color_continuous_scale=[
                "#F2A65A", "#E66C78"
            ]
        )

        fraud_bar.update_layout(
            height=330,
            paper_bgcolor="white",
            plot_bgcolor="white",
            margin=dict(t=25, b=20, l=5, r=15),
            coloraxis_showscale=False,
            xaxis_title="Fraud Probability",
            yaxis_title="",
            font=dict(color="#65738A", size=10)
        )

        st.plotly_chart(
            fraud_bar,
            use_container_width=True
        )

    # =================================================
    # FRAUD INVESTIGATION QUEUE
    # =================================================


    # =================================================
    # RISK CLASSIFICATION
    # =================================================

    def assign_risk_level(probability):

        if pd.isna(probability):
            return "Unknown"
        elif probability >= 0.70:
            return "Critical"
        elif probability >= 0.50:
            return "High"
        elif probability >= 0.30:
            return "Medium"
        return "Low"

    fraud_df["risk_level"] = fraud_df[
        "fraud_probability"
    ].apply(assign_risk_level)

    # =================================================
    # RISK INTELLIGENCE
    # =================================================

    st.markdown(
        '<div class="section-head">Risk Intelligence</div>',
        unsafe_allow_html=True
    )

    risk_order = ["Critical", "High", "Medium", "Low", "Unknown"]

    risk_counts = (
        fraud_df["risk_level"]
        .value_counts()
        .reindex(risk_order, fill_value=0)
        .rename_axis("Risk Level")
        .reset_index(name="Transactions")
    )

    risk_left, risk_right = st.columns(2)

    with risk_left:
        st.markdown("**Risk Level Distribution**")

        risk_chart = px.bar(
            risk_counts,
            x="Risk Level",
            y="Transactions",
            color="Risk Level"
        )

        st.plotly_chart(
            risk_chart,
            use_container_width=True
        )

    with risk_right:
        st.markdown("**Category-wise Average Risk**")

        category_risk = (
            fraud_df.groupby("category")
            ["fraud_probability"]
            .mean()
            .mul(100)
            .reset_index(name="Average Score")
            .sort_values("Average Score", ascending=False)
            .head(10)
        )

        category_chart = px.bar(
            category_risk,
            x="Average Score",
            y="category",
            orientation="h"
        )

        st.plotly_chart(
            category_chart,
            use_container_width=True
        )

    st.caption(
        "Risk bands are operational model-score groupings, "
        "not proof of fraud."
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(
        '<div class="section-head">Fraud Investigation Queue</div>',
        unsafe_allow_html=True
    )


    st.markdown(
        '<div class="section-sub">Review transactions flagged by the fraud detection model.</div>',
        unsafe_allow_html=True
    )

    flagged_df = fraud_df[
        fraud_df["fraud_prediction"] == 1
    ].copy()

    search_col, sort_col = st.columns([2, 1])

    with search_col:
        fraud_search = st.text_input(
            "Search Merchant or Category",
            placeholder="Search merchant or category...",
            key="fraud_search"
        )

    with sort_col:
        fraud_sort = st.selectbox(
            "Sort By",
            [
                "Highest Probability",
                "Highest Amount",
                "Latest Date"
            ],
            key="fraud_sort"
        )

    if fraud_search.strip():

        query = fraud_search.strip()

        mask = (
            flagged_df["merchant"].astype(str).str.contains(
                query, case=False, na=False
            )
            |
            flagged_df["category"].astype(str).str.contains(
                query, case=False, na=False
            )
        )

        flagged_df = flagged_df[mask]

    if fraud_sort == "Highest Probability":

        flagged_df = flagged_df.sort_values(
            "fraud_probability",
            ascending=False,
            na_position="last"
        )

    elif fraud_sort == "Highest Amount":

        flagged_df = flagged_df.sort_values(
            "amount",
            ascending=False,
            na_position="last"
        )

    else:

        flagged_df = flagged_df.sort_values(
            "transaction_date",
            ascending=False,
            na_position="last"
        )

    st.caption(
        f"{len(flagged_df):,} flagged transactions in current view."
    )

    if not flagged_df.empty:

        fraud_table = flagged_df[
            [
                "transaction_date",
                "merchant",
                "category",
                "amount",
                "fraud_probability",
                "risk_status"
            ]
        ].copy()

        fraud_table["transaction_date"] = (
            fraud_table["transaction_date"].dt.strftime(
                "%d %b %Y %H:%M"
            )
        )

        fraud_table["amount"] = fraud_table["amount"].map(
            lambda x: f"${x:,.2f}" if pd.notna(x) else "N/A"
        )

        fraud_table["fraud_probability"] = fraud_table[
            "fraud_probability"
        ].map(
            lambda x: f"{x:.2%}" if pd.notna(x) else "N/A"
        )

        st.dataframe(
            fraud_table,
            use_container_width=True,
            hide_index=True,
            height=400
        )

    else:
        st.info(
            "No flagged transactions match your search."
        )

    # =================================================
    # FRAUD TRANSACTION INSPECTOR
    # =================================================

    st.markdown(
        '<div class="section-head">Transaction Inspector</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Inspect an individual flagged transaction.</div>',
        unsafe_allow_html=True
    )

    if not flagged_df.empty:

        selected_index = st.selectbox(
            "Select Transaction",
            flagged_df.index.tolist(),
            format_func=lambda idx: (
                f"{flagged_df.loc[idx, 'merchant']} | "
                f"${flagged_df.loc[idx, 'amount']:,.2f} | "
                f"{flagged_df.loc[idx, 'transaction_date']}"
            ),
            key="fraud_selected_transaction"
        )

        record = flagged_df.loc[selected_index]

        d1, d2, d3 = st.columns(3)

        with d1:
            show_detail_card("MERCHANT", record["merchant"])

        with d2:
            show_detail_card("CATEGORY", record["category"])

        with d3:
            amount_text = (
                f"${record['amount']:,.2f}"
                if pd.notna(record["amount"])
                else "N/A"
            )
            show_detail_card("TRANSACTION AMOUNT", amount_text)

        st.markdown("<br>", unsafe_allow_html=True)

        d1, d2, d3 = st.columns(3)

        with d1:
            probability = record["fraud_probability"]

            probability_text = (
                f"{probability:.2%}"
                if pd.notna(probability)
                else "N/A"
            )

            show_detail_card(
                "FRAUD PROBABILITY",
                probability_text
            )

        with d2:
            show_detail_card(
                "RISK STATUS",
                record["risk_status"]
            )

        with d3:
            date_text = (
                record["transaction_date"].strftime(
                    "%d %b %Y %H:%M"
                )
                if pd.notna(record["transaction_date"])
                else "N/A"
            )

            show_detail_card(
                "TRANSACTION DATE",
                date_text
            )

        st.markdown("**Model Assessment**")

        st.warning(
            "This transaction has been flagged by the machine learning "
            "model because its predicted fraud probability crossed "
            "the configured decision threshold."
        )

    else:
        st.info(
            "No transaction is available for inspection."
        )

    # =================================================
    # FRAUD REPORT EXPORT
    # =================================================

    st.markdown(
        '<div class="section-head">Reports & Exports</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-sub">Download the fraud prediction report.</div>',
        unsafe_allow_html=True
    )

    fraud_export = fraud_df[
        [
            "transaction_date",
            "merchant",
            "category",
            "amount",
            "fraud_probability",
            "fraud_prediction",
            "risk_status",
            "risk_level"
        ]
    ].copy()

    st.download_button(
        label="↓  Download Fraud Prediction Report",
        data=fraud_export.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="LedgerIQ_Fraud_Predictions.csv",
        mime="text/csv",
        use_container_width=True
    )

    st.warning(
        "Fraud Notice: A flagged transaction is a potential risk signal, "
        "not proof of fraud. Human investigation is required."
    )

    show_footer()

# =====================================================
# MODULE 3 - INVOICE AUDIT
# =====================================================

elif selected_module == "Invoice Audit":

    page_header(
        "INTELLIGENT INVOICE MONITORING",
        "Invoice Audit",
        "Identify duplicate invoices, tax errors and payment irregularities."
    )

    show_hero(
        "LEDGERIQ INVOICE INTELLIGENCE",
        "Automated invoice auditing.",
        "Review invoice records and identify potential financial irregularities.",
        "INVOICE AUDIT MODULE ACTIVE"
    )

    invoice_path = BASE_DIR / "data" / "invoices.csv"

    if not invoice_path.exists():
        st.error("Invoice dataset not found.")
        st.code("python -m src.invoice_data_generator")
        st.stop()

    invoice_df = load_invoices()

    audited_df = audit_invoices(invoice_df)
    summary = generate_overall_summary(audited_df)
    vendor_summary = generate_vendor_analysis(audited_df)
    issue_summary = generate_issue_analysis(audited_df)

    total = int(summary.iloc[0]["total_invoices"])
    flagged = int(summary.iloc[0]["flagged_invoices"])
    passed = int(summary.iloc[0]["passed_invoices"])
    flagged_value = float(summary.iloc[0]["flagged_invoice_value"])

    st.markdown(
        '<div class="section-head">Invoice Monitoring Snapshot</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        show_detail_card("TOTAL INVOICES", f"{total:,}")
    with c2:
        show_detail_card("FLAGGED INVOICES", f"{flagged:,}")
    with c3:
        show_detail_card("PASSED INVOICES", f"{passed:,}")
    with c4:
        show_detail_card("FLAGGED VALUE", f"₹{flagged_value:,.2f}")

    st.markdown(
        '<div class="section-head">Invoice Risk Analytics</div>',
        unsafe_allow_html=True
    )

    left, right = st.columns(2)
    with left:
        issue_chart = px.bar(
            issue_summary,
            x="affected_invoices",
            y="issue_type",
            orientation="h",
            title="Invoice Issues"
        )
        st.plotly_chart(issue_chart, use_container_width=True)
    with right:
        vendor_chart = px.bar(
            vendor_summary.head(10),
            x="vendor_name",
            y="flagged_invoices",
            title="Vendors by Flagged Invoice Count"
        )
        st.plotly_chart(vendor_chart, use_container_width=True)

    st.markdown(
        '<div class="section-head">Invoice Investigation Queue</div>',
        unsafe_allow_html=True
    )

    flagged_invoices = audited_df[audited_df["is_flagged"] == 1].copy()
    invoice_search = st.text_input(
        "Search invoice, vendor or issue",
        key="invoice_search"
    )
    if invoice_search.strip():
        q = invoice_search.strip()
        mask = (
            flagged_invoices["invoice_number"].astype(str).str.contains(q, case=False, na=False)
            | flagged_invoices["vendor_name"].astype(str).str.contains(q, case=False, na=False)
            | flagged_invoices["risk_reasons"].astype(str).str.contains(q, case=False, na=False)
        )
        flagged_invoices = flagged_invoices[mask]

    st.caption(f"{len(flagged_invoices):,} flagged invoices in current view.")
    st.dataframe(flagged_invoices, use_container_width=True, hide_index=True, height=420)

    st.download_button(
        "↓ Download Invoice Audit Report",
        audited_df.to_csv(index=False).encode("utf-8"),
        "LedgerIQ_Invoice_Audit.csv",
        "text/csv",
        use_container_width=True
    )

    st.warning("Audit Notice: A flagged invoice requires human review; it is not proof of fraud.")
    show_footer()


# =====================================================
# MODULES 4-7 - GENERAL LEDGER, VENDOR, PAYMENT, PAYROLL
# =====================================================

elif selected_module in [
    "General Ledger Audit",
    "Vendor / Procurement Audit",
    "Payment Audit",
    "Payroll Audit"
]:

    module_titles = {
        "General Ledger Audit": (
            "GENERAL LEDGER CONTROL MONITORING",
            "General Ledger Audit",
            "Review journal entries, debit-credit balance and ledger references."
        ),
        "Vendor / Procurement Audit": (
            "VENDOR & PROCUREMENT CONTROL MONITORING",
            "Vendor / Procurement Audit",
            "Review vendor onboarding, purchase orders and contract compliance."
        ),
        "Payment Audit": (
            "PAYMENT CONTROL MONITORING",
            "Payment Audit",
            "Identify duplicate, invalid and incomplete payment records."
        ),
        "Payroll Audit": (
            "PAYROLL CONTROL MONITORING",
            "Payroll Audit",
            "Review payroll calculations, overtime and employee payment controls."
        )
    }  

    eyebrow, title, subtitle = module_titles[selected_module]

    page_header(eyebrow, title, subtitle)

    show_hero(
        "LEDGERIQ " + title.upper(),
        "Automated financial control review.",
        subtitle,
        title.upper() + " MODULE ACTIVE"
    )

    try:
        audited_df = load_and_audit(selected_module)
    except FileNotFoundError as error:
        st.error(str(error))
        st.info("Generate the supporting sample datasets before using this module.")
        st.code("python -m src.additional_audits")
        st.stop()

    total_records = len(audited_df)
    flagged_records = int(audited_df["is_flagged"].sum())
    passed_records = total_records - flagged_records

    audit_signature = (
        selected_module,
        int(total_records),
        int(flagged_records),
        int(pd.util.hash_pandas_object(audited_df, index=True).sum())
    )

    if "saved_audit_signatures" not in st.session_state:
        st.session_state.saved_audit_signatures = set()

    if audit_signature not in st.session_state.saved_audit_signatures:
        save_audit_run(
            selected_module,
            total_records,
            flagged_records
        )
        st.session_state.saved_audit_signatures.add(audit_signature)

    st.markdown(
        '<div class="section-head">Monitoring Snapshot</div>',
        unsafe_allow_html=True
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        show_detail_card("TOTAL RECORDS", f"{total_records:,}")

    with c2:
        show_detail_card("FLAGGED RECORDS", f"{flagged_records:,}")

    with c3:
        show_detail_card("PASSED RECORDS", f"{passed_records:,}")

    # Summarize reasons across all records
    reason_counts = (
        audited_df.loc[audited_df["is_flagged"] == 1, "risk_reasons"]
        .fillna("")
        .str.split("; ")
        .explode()
    )
    reason_counts = (
        reason_counts[reason_counts.ne("")]
        .value_counts()
        .rename_axis("Audit Issue")
        .reset_index(name="Records")
    )

    st.markdown(
        '<div class="section-head">Control Risk Analytics</div>',
        unsafe_allow_html=True
    )

    if not reason_counts.empty:
        issue_chart = px.bar(
            reason_counts,
            x="Records",
            y="Audit Issue",
            orientation="h",
            title="Records by Audit Issue"
        )
        st.plotly_chart(issue_chart, use_container_width=True)
    else:
        st.info("No audit issues were detected in this dataset.")

    st.markdown(
        '<div class="section-head">Investigation Queue</div>',
        unsafe_allow_html=True
    )

    flagged_records_df = audited_df[audited_df["is_flagged"] == 1].copy()
    search_value = st.text_input(
        "Search records",
        key="extended_audit_search"
    )

    if search_value.strip():
        q = search_value.strip()
        searchable = [
            col for col in flagged_records_df.columns
            if flagged_records_df[col].dtype == "object"
        ]
        mask = pd.Series(False, index=flagged_records_df.index)
        for col in searchable:
            mask = mask | flagged_records_df[col].astype(str).str.contains(
                q, case=False, na=False
            )
        flagged_records_df = flagged_records_df[mask]

    st.caption(f"{len(flagged_records_df):,} flagged records in current view.")
    st.dataframe(
        flagged_records_df,
        use_container_width=True,
        hide_index=True,
        height=420
    )

    st.download_button(
        "↓ Download Audit Report",
        audited_df.to_csv(index=False).encode("utf-8"),
        "LedgerIQ_" + selected_module.replace(" ", "_").replace("/", "-") + ".csv",
        "text/csv",
        use_container_width=True
    )

    st.warning(
        "Audit Notice: Flags indicate records requiring review. "
        "They are not proof of fraud or misconduct."
    )
    show_footer()


# =====================================================
# MODULE 8 - AUDIT HISTORY
# =====================================================

elif selected_module == "Audit History":

    st.title("Audit History")
    st.caption("Track previous financial audit runs.")

    history = get_audit_history()

    if not history:
        st.info("No audit history available yet.")
    else:
        history_df = pd.DataFrame(history)

        col1, col2, col3 = st.columns(3)

        col1.metric("Total Audit Runs", len(history_df))
        col2.metric(
            "Total Records Audited",
            f"{history_df['total_records'].sum():,}"
        )
        col3.metric(
            "Total Flagged Records",
            f"{history_df['flagged_records'].sum():,}"
        )

        selected_filter = st.selectbox(
            "Filter by Module",
            [
                "All Modules",
                "Expense Audit",
                "Fraud Detection",
                "Invoice Audit",
                "General Ledger Audit",
                "Vendor / Procurement Audit",
                "Payment Audit",
                "Payroll Audit"
            ]
        )

        filtered_history = pd.DataFrame(
            get_audit_history(selected_filter)
        )

        if not filtered_history.empty:
            st.dataframe(
                filtered_history,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Audit History CSV",
                filtered_history.to_csv(index=False).encode("utf-8"),
                "LedgerIQ_Audit_History.csv",
                "text/csv"
            )
        else:
            st.info("No records found for this module.")
