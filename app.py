import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="AI Finance Analyzer Pro", page_icon="📊", layout="wide")

st.markdown(
    """
    <style>
        .hero {
            background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 55%, #38bdf8 100%);
            padding: 1.6rem 1.8rem;
            border-radius: 18px;
            color: white;
            box-shadow: 0 10px 30px rgba(0,0,0,0.12);
            margin-bottom: 1rem;
        }
        .hero h1 { margin: 0; font-size: 2.2rem; font-weight: 800; }
        .hero p { margin: 0.35rem 0 0 0; font-size: 1rem; opacity: 0.95; }
        .dev-badge {
            display: inline-block;
            margin-top: 0.9rem;
            padding: 0.35rem 0.8rem;
            background: rgba(255,255,255,0.16);
            border: 1px solid rgba(255,255,255,0.28);
            border-radius: 999px;
            font-weight: 700;
        }
        .footer { margin-top: 2rem; text-align: center; color: #6b7280; font-size: 0.98rem; }
        .footer strong { color: #1d4ed8; font-size: 1.08rem; }
        .insight-card {
            background: #f8fafc;
            border: 1px solid #e2e8f0;
            border-radius: 14px;
            padding: 1rem 1.1rem;
            margin-bottom: 0.7rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>AI Finance Analyzer Pro</h1>
        <p>Smart Financial Insights, spending analysis, forecasting, and anomaly detection.</p>
        <div class="dev-badge">Developed by Ravi Gupta</div>
    </div>
    """,
    unsafe_allow_html=True,
)

def format_inr(amount: float) -> str:
    return f"₹{amount:,.2f}"

def create_sample_data() -> pd.DataFrame:
    np.random.seed(42)
    dates = pd.date_range(end=pd.Timestamp.today().normalize(), periods=180, freq="D")
    income_categories = ["Salary", "Freelance", "Investment"]
    expense_categories = ["Rent", "Food", "Transport", "Utilities", "Shopping", "Health", "Entertainment"]

    rows = []
    for d in dates:
        if np.random.rand() < 0.22:
            rows.append([d, np.random.choice(income_categories), "Income", round(np.random.uniform(200, 4000), 2)])
        if np.random.rand() < 0.75:
            rows.append([d, np.random.choice(expense_categories), "Expense", round(np.random.uniform(15, 450), 2)])

    df = pd.DataFrame(rows, columns=["Date", "Category", "Type", "Amount"])
    df["SignedAmount"] = np.where(df["Type"] == "Income", df["Amount"], -df["Amount"])
    return df

def normalize_data(df, date_col, category_col, amount_col, type_col=None) -> pd.DataFrame:
    data = pd.DataFrame()
    data["Date"] = pd.to_datetime(df[date_col], errors="coerce")
    data["Category"] = df[category_col].fillna("Uncategorized").astype(str)
    raw_amount = pd.to_numeric(df[amount_col], errors="coerce").fillna(0)

    data["Amount"] = raw_amount.abs()
    if type_col and type_col in df.columns:
        t = df[type_col].astype(str).str.lower()
        data["Type"] = np.where(t.str.contains("income|credit|deposit|salary"), "Income", "Expense")
    else:
        data["Type"] = np.where(raw_amount >= 0, "Income", "Expense")

    data = data.dropna(subset=["Date"])
    data["SignedAmount"] = np.where(data["Type"] == "Income", data["Amount"], -data["Amount"])
    return data

def analyze_finances(data: pd.DataFrame, monthly_budget=None):
    data = data.copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data["Amount"] = pd.to_numeric(data["Amount"], errors="coerce").fillna(0).abs()

    if "Type" not in data.columns:
        data["Type"] = "Expense"
    if "SignedAmount" not in data.columns:
        data["SignedAmount"] = np.where(data["Type"] == "Income", data["Amount"], -data["Amount"])

    income = data.loc[data["Type"] == "Income", "Amount"].sum()
    expense = data.loc[data["Type"] == "Expense", "Amount"].sum()
    net = income - expense
    savings_rate = (net / income * 100) if income > 0 else 0

    expense_by_cat = (
        data[data["Type"] == "Expense"]
        .groupby("Category", as_index=False)["Amount"]
        .sum()
        .sort_values("Amount", ascending=False)
    )

    daily_expenses = (
        data[data["Type"] == "Expense"]
        .groupby("Date", as_index=False)["Amount"]
        .sum()
        .sort_values("Date")
    )

    monthly = data.copy()
    monthly["Month"] = monthly["Date"].dt.to_period("M").dt.to_timestamp()
    monthly_summary = monthly.groupby("Month", as_index=False)["SignedAmount"].sum()
    monthly_summary.rename(columns={"SignedAmount": "Net"}, inplace=True)

    top_expense = expense_by_cat.iloc[0]["Category"] if not expense_by_cat.empty else "N/A"
    top_expense_value = float(expense_by_cat.iloc[0]["Amount"]) if not expense_by_cat.empty else 0.0

    avg_daily_spend = float(daily_expenses["Amount"].mean()) if not daily_expenses.empty else 0.0
    std_daily_spend = float(daily_expenses["Amount"].std(ddof=0)) if not daily_expenses.empty else 0.0
    anomaly_threshold = avg_daily_spend + (2 * std_daily_spend)
    anomalies = daily_expenses[daily_expenses["Amount"] > anomaly_threshold] if not daily_expenses.empty else pd.DataFrame()

    forecast = None
    if len(monthly_summary) >= 3:
        x = np.arange(len(monthly_summary))
        y = monthly_summary["Net"].values
        m, b = np.polyfit(x, y, 1)
        forecast = round(m * len(monthly_summary) + b, 2)

    budget_status, budget_remaining, budget_utilization = None, None, None
    if monthly_budget and monthly_budget > 0:
        budget_remaining = float(monthly_budget - expense)
        budget_utilization = float((expense / monthly_budget) * 100)
        if budget_utilization < 70:
            budget_status = "Healthy"
        elif budget_utilization < 100:
            budget_status = "Warning"
        else:
            budget_status = "Over Budget"

    insights = [
        f"Top spending category is **{top_expense}** with **{format_inr(top_expense_value)}**.",
        f"Average daily spending is **{format_inr(avg_daily_spend)}**.",
        f"Savings rate is **{savings_rate:,.1f}%**.",
    ]
    if forecast is not None:
        insights.append(f"Next-month net forecast is **{format_inr(forecast)}**.")
    if not anomalies.empty:
        insights.append(f"{len(anomalies)} spending anomaly day(s) detected.")
    if budget_status is not None:
        insights.append(f"Budget status: **{budget_status}**.")

    return {
        "income": income,
        "expense": expense,
        "net": net,
        "savings_rate": savings_rate,
        "expense_by_cat": expense_by_cat,
        "daily_expenses": daily_expenses,
        "monthly_summary": monthly_summary,
        "anomalies": anomalies,
        "forecast": forecast,
        "insights": insights,
        "budget_status": budget_status,
        "budget_remaining": budget_remaining,
        "budget_utilization": budget_utilization,
    }

# Sidebar
st.sidebar.header("Controls")
uploaded = st.sidebar.file_uploader("Upload CSV", type=["csv"])
monthly_budget = st.sidebar.number_input("Monthly budget", min_value=0.0, value=5000.0, step=100.0)

if uploaded is not None:
    raw = pd.read_csv(uploaded)
    cols = list(raw.columns)
    st.sidebar.subheader("Column Mapping")
    date_col = st.sidebar.selectbox("Date column", cols, index=0)
    category_col = st.sidebar.selectbox("Category column", cols, index=min(1, len(cols) - 1))
    amount_col = st.sidebar.selectbox("Amount column", cols, index=min(2, len(cols) - 1))
    type_col = st.sidebar.selectbox("Type column (optional)", ["None"] + cols, index=0)
    type_col = None if type_col == "None" else type_col
    data = normalize_data(raw, date_col, category_col, amount_col, type_col)
else:
    data = create_sample_data()

if data.empty:
    st.warning("No data available.")
    st.stop()

analysis = analyze_finances(data, monthly_budget)

# Overview
st.subheader("Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Income", format_inr(analysis["income"]))
c2.metric("Total Expense", format_inr(analysis["expense"]))
c3.metric("Net Savings", format_inr(analysis["net"]))
c4.metric("Savings Rate", f"{analysis['savings_rate']:,.1f}%")

if analysis["budget_utilization"] is not None:
    st.progress(min(analysis["budget_utilization"] / 100, 1.0))
    st.caption(
        f"Budget: {format_inr(monthly_budget)} | Used: {analysis['budget_utilization']:,.1f}% | "
        f"Remaining: {format_inr(analysis['budget_remaining'])} | Status: {analysis['budget_status']}"
    )

tab1, tab2, tab3, tab4 = st.tabs(["Dashboard", "Smart Insights", "Transactions", "Budget Guard"])

with tab1:
    left, right = st.columns(2)
    with left:
        st.subheader("Expense by Category")
        if not analysis["expense_by_cat"].empty:
            fig1 = px.bar(
                analysis["expense_by_cat"],
                x="Category",
                y="Amount",
                title="Category-wise Spending",
                text_auto=True,
                color="Amount",
                color_continuous_scale="Blues",
            )
            st.plotly_chart(fig1, use_container_width=True)
        else:
            st.info("No expense data found.")

    with right:
        st.subheader("Net Trend")
        if not analysis["monthly_summary"].empty:
            fig2 = px.line(
                analysis["monthly_summary"],
                x="Month",
                y="Net",
                markers=True,
                title="Monthly Net Income",
            )
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("Not enough data for trend analysis.")

with tab2:
    st.subheader("Smart Financial Insights")
    for item in analysis["insights"]:
        st.markdown(f'<div class="insight-card">{item}</div>', unsafe_allow_html=True)

    if analysis["forecast"] is not None:
        st.info(f"Projected net result for next month: {format_inr(analysis['forecast'])}")
    if not analysis["anomalies"].empty:
        st.warning(f"{len(analysis['anomalies'])} spending anomaly day(s) detected.")

with tab3:
    st.subheader("Recent Transactions")
    view_type = st.selectbox("View type", ["All", "Income", "Expense"])
    categories = sorted(data["Category"].dropna().unique().tolist())
    selected_categories = st.multiselect("Filter categories", categories, default=categories[: min(5, len(categories))])

    filtered = data.copy()
    if view_type != "All":
        filtered = filtered[filtered["Type"] == view_type]
    if selected_categories:
        filtered = filtered[filtered["Category"].isin(selected_categories)]

    st.dataframe(filtered.sort_values("Date", ascending=False).head(50), use_container_width=True, hide_index=True)

with tab4:
    st.subheader("Budget Guard")
    if analysis["budget_utilization"] is None:
        st.info("Set a monthly budget in the sidebar to enable Budget Guard.")
    else:
        col1, col2, col3 = st.columns(3)
        col1.metric("Budget Used", f"{analysis['budget_utilization']:,.1f}%")
        col2.metric("Remaining", format_inr(analysis["budget_remaining"]))
        col3.metric("Status", analysis["budget_status"])

        if analysis["budget_status"] == "Healthy":
            st.success("Spending is within a safe range.")
        elif analysis["budget_status"] == "Warning":
            st.warning("Budget is nearing the limit.")
        else:
            st.error("Budget limit exceeded.")

        if not analysis["expense_by_cat"].empty:
            st.subheader("Top Spending Categories")
            st.dataframe(analysis["expense_by_cat"].head(10), use_container_width=True, hide_index=True)

st.markdown('<div class="footer">Developed by <strong>Ravi Gupta</strong></div>', unsafe_allow_html=True)
