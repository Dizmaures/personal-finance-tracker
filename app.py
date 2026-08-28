import streamlit as st
import pandas as pd
import plotly.express as px
import os
from datetime import date

# ---------- Setup ----------
st.set_page_config(page_title="Personal Finance Tracker", layout="wide")

DATA_FILE = "transactions.csv"
CATEGORIES = ["Food", "Rent", "Transport", "Shopping", "Entertainment",
              "Bills", "Health", "Salary", "Fun", "Other"]

# Load existing data, or start fresh if the file doesn't exist yet
if os.path.exists(DATA_FILE):
    df = pd.read_csv(DATA_FILE, parse_dates=["date"])
else:
    df = pd.DataFrame(columns=["date", "type", "category", "amount", "note"])

# ---------- Sidebar: Add a new transaction ----------
st.sidebar.header("➕ Add a Transaction")

with st.sidebar.form("add_transaction", clear_on_submit=True):
    t_type = st.radio("Type", ["Expense", "Income"], horizontal=True)
    t_date = st.date_input("Date", value=date.today())
    t_category = st.selectbox("Category", CATEGORIES)
    t_amount = st.number_input("Amount ($)", min_value=0.0, step=0.5, format="%.2f")
    t_note = st.text_input("Note (optional)")
    submitted = st.form_submit_button("Add Transaction", use_container_width=True, type="primary")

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
            st.rerun()

# ---------- Main Page ----------
st.title("Personal Finance Tracker")

if df.empty:
    st.info("No transactions yet. Add your first one from the sidebar!")
else:
    # --- Summary metrics ---
    total_income = df.loc[df["type"] == "Income", "amount"].sum()
    total_expense = df.loc[df["type"] == "Expense", "amount"].sum()
    balance = total_income - total_expense

    col1, col2, col3 = st.columns(3)
    col1.metric("💵 Total Income", f"${total_income:,.2f}")
    col2.metric("💸 Total Expenses", f"${total_expense:,.2f}")
    col3.metric("🏦 Balance", f"${balance:,.2f}")

    st.divider()

    # --- Charts ---
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Spending by Category")
        expense_df = df[df["type"] == "Expense"]
        if not expense_df.empty:
            by_category = (
                expense_df.groupby("category")["amount"]
                .sum()
                .sort_values(ascending=False)
                .reset_index()
            )
            fig = px.pie(
                by_category,
                names="category",
                values="amount",
                hole=0.45,
            )
            fig.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate="%{label}: $%{value:,.2f}<extra></extra>",
            )
            fig.update_layout(
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=-0.2),
                margin=dict(t=10, b=10, l=10, r=10),
                annotations=[dict(
                    text=f"${total_expense:,.0f}<br>spent",
                    x=0.5, y=0.5, font_size=16, showarrow=False
                )],
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.write("No expenses recorded yet.")

    with chart_col2:
        st.subheader("Balance Over Time")
        df_sorted = df.sort_values("date").copy()
        df_sorted["signed_amount"] = df_sorted.apply(
            lambda r: r["amount"] if r["type"] == "Income" else -r["amount"], axis=1
        )
        df_sorted["running_balance"] = df_sorted["signed_amount"].cumsum()

        fig2 = px.area(
            df_sorted,
            x="date",
            y="running_balance",
            markers=True,
        )
        fig2.update_traces(
            line_color="#2E86AB",
            fillcolor="rgba(46, 134, 171, 0.15)",
            hovertemplate="%{x|%b %d, %Y}<br>Balance: $%{y:,.2f}<extra></extra>",
        )
        fig2.update_layout(
            margin=dict(t=10, b=10, l=10, r=10),
            xaxis_title=None,
            yaxis_title="Balance ($)",
            yaxis_tickprefix="$",
        )
        # Zero line for reference, so it's easy to see when balance dips negative
        fig2.add_hline(y=0, line_dash="dot", line_color="gray", opacity=0.6)
        st.plotly_chart(fig2, use_container_width=True)

    st.divider()

    # --- Transaction table with inline delete ---
    st.subheader("📋 All Transactions")
    st.caption("Check the box next to any row you want to remove, then click **Delete Selected**.")

    display_df = df.sort_values("date", ascending=False).reset_index(drop=True)
    display_df.insert(0, "Delete?", False)

    edited_df = st.data_editor(
        display_df,
        column_config={
            "Delete?": st.column_config.CheckboxColumn("Delete?", help="Check to delete this row"),
            "date": st.column_config.DateColumn("Date", format="YYYY-MM-DD"),
            "type": st.column_config.TextColumn("Type"),
            "category": st.column_config.TextColumn("Category"),
            "amount": st.column_config.NumberColumn("Amount", format="$%.2f"),
            "note": st.column_config.TextColumn("Note"),
        },
        disabled=["date", "type", "category", "amount", "note"],
        hide_index=True,
        use_container_width=True,
        key="transaction_editor",
    )

    del_col, spacer = st.columns([1, 4])
    with del_col:
        if st.button("🗑️ Delete Selected", type="primary", use_container_width=True):
            selected = edited_df[edited_df["Delete?"] == True]
            if selected.empty:
                st.warning("No rows selected.")
            else:
                remaining = edited_df[edited_df["Delete?"] == False].drop(columns=["Delete?"])
                remaining.to_csv(DATA_FILE, index=False)
                st.success(f"Deleted {len(selected)} transaction(s).")
                st.rerun()