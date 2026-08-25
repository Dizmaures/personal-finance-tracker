import streamlit as st
import pandas as pd
import os
from datetime import date

# ---------- Setup ----------
st.set_page_config(page_title="Personal Finance Tracker", page_icon="💰", layout="wide")

DATA_FILE = "transactions.csv"

# Load existing data, or start fresh if the file doesn't exist yet
if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE, parse_dates=["date"])
else:
    df = pd.DataFrame(columns=["date", "type", "category", "amount", "note"])

# ---------- Sidebar: Add a new transaction ----------
st.sidebar.header("Add a Transaction")

with st.sidebar.form("add_transaction", clear_on_submit=True):
    t_date = st.date_input("Date", value=date.today())
    t_type = st.selectbox("Type", ["Expense", "Income"])
    t_category = st.selectbox(
        "Category",
        ["Food", "Rent", "Transport", "Shopping", "Entertainment",
         "Bills", "Health", "Salary", "Fun", "Other"]
    )
    t_amount = st.number_input("Amount", min_value=0.0, step=0.5, format="%.2f")
    t_note = st.text_input("Note (optional)")
    submitted = st.form_submit_button("Add")

    if submitted:
        if t_amount <= 0:
            st.sidebar.error("Amount must be greater than 0.")
        else:
            new_row = pd.DataFrame([{
                "date": pd.to_datetime(t_date),
                "type": t_type,
                "category": t_category,
                "amount": t_amount,
                "note": t_note
            }])
            df = pd.concat([df, new_row], ignore_index=True)
            df.to_csv(DATA_FILE, index=False)
            st.sidebar.success("Transaction added!")

# ---------- Main Page ----------
st.title("💰 Personal Finance Tracker")

if df.empty:
    st.info("No transactions yet. Add your first one from the sidebar!")
else:
    # --- Summary metrics ---
    total_income = df.loc[df["type"] == "Income", "amount"].sum()
    total_expense = df.loc[df["type"] == "Expense", "amount"].sum()
    balance = total_income - total_expense

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"${total_income:,.2f}")
    col2.metric("Total Expenses", f"${total_expense:,.2f}")
    col3.metric("Balance", f"${balance:,.2f}", delta=f"{balance:,.2f}")

    st.divider()

    # --- Charts ---
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Spending by Category")
        expense_df = df[df["type"] == "Expense"]
        if not expense_df.empty:
            by_category = expense_df.groupby("category")["amount"].sum()
            st.bar_chart(by_category)
        else:
            st.write("No expenses recorded yet.")

    with chart_col2:
        st.subheader("Balance Over Time")
        df_sorted = df.sort_values("date").copy()
        df_sorted["signed_amount"] = df_sorted.apply(
            lambda r: r["amount"] if r["type"] == "Income" else -r["amount"], axis=1
        )
        df_sorted["running_balance"] = df_sorted["signed_amount"].cumsum()
        chart_data = df_sorted.set_index("date")["running_balance"]
        st.line_chart(chart_data)

    st.divider()

    # --- Transaction table ---
    st.subheader("All Transactions")
    st.dataframe(
        df.sort_values("date", ascending=False),
        use_container_width=True,
        hide_index=True
    )

    # --- Delete option ---
    st.subheader("Delete a Transaction")
    row_to_delete = st.number_input(
        "Row number to delete (see table above, 0 = first row)",
        min_value=0, max_value=max(len(df) - 1, 0), step=1
    )
    if st.button("Delete Row"):
        df = df.drop(df.index[row_to_delete]).reset_index(drop=True)
        df.to_csv(DATA_FILE, index=False)
        st.success("Row deleted. Refresh to see the updated table.")
        st.rerun()
