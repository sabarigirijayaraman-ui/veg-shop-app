
import streamlit as st
import pandas as pd
from db import get_connection
import datetime

st.set_page_config(page_title="Vegetable Shop Manager", layout="wide")
st.title("🥦 Vegetable Shop Inventory & Sales Tracker")

menu = ["Inventory", "Sales", "Garbage", "Receivables", "Payables", "Reports"]
choice = st.sidebar.selectbox("Menu", menu)

conn = get_connection()
cur = conn.cursor()

# INVENTORY
if choice == "Inventory":
    st.header("Add Inventory")
    with st.form("add_inventory"):
        veg = st.text_input("Vegetable")
        qty = st.number_input("Quantity", min_value=0.0)
        vendor = st.text_input("Vendor")
        grade = st.text_input("Grade")
        date_added = st.date_input("Date Added", datetime.date.today())
        submitted = st.form_submit_button("Add")
        if submitted and veg:
            cur.execute("INSERT INTO inventory (vegetable, qty, vendor, grade, date_added, balance_qty) VALUES (?,?,?,?,?,?)",
                        (veg, qty, vendor, grade, str(date_added), qty))
            conn.commit()
            st.success(f"Added {veg} to inventory")

    st.subheader("Current Inventory")
    df = pd.read_sql_query("SELECT * FROM inventory", conn)
    st.dataframe(df)

# SALES
elif choice == "Sales":
    st.header("Record Sale")
    with st.form("add_sale"):
        veg = st.text_input("Vegetable Sold")
        qty = st.number_input("Quantity Sold", min_value=0.0)
        date_sold = st.date_input("Date Sold", datetime.date.today())
        price = st.number_input("Total Price", min_value=0.0)
        payment_type = st.selectbox("Payment Type", ["Cash","Credit","Partial"])
        amount_paid = st.number_input("Amount Paid", min_value=0.0)
        submitted = st.form_submit_button("Record Sale")
        if submitted and veg:
            amount_due = price - amount_paid
            cur.execute("INSERT INTO sales (vegetable, qty, date_sold, price, payment_type, amount_paid, amount_due) VALUES (?,?,?,?,?,?,?)",
                        (veg, qty, str(date_sold), price, payment_type, amount_paid, amount_due))
            cur.execute("UPDATE inventory SET balance_qty = balance_qty - ? WHERE vegetable = ?", (qty, veg))
            if payment_type == "Credit" or amount_due > 0:
                cur.execute("INSERT INTO receivables (customer, amount, due_date) VALUES (?,?,?)",
                            ("Unknown", amount_due, str(date_sold)))
            conn.commit()
            st.success(f"Sale recorded for {veg}")

    st.subheader("Sales Records")
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    st.dataframe(df)

# GARBAGE
elif choice == "Garbage":
    st.header("Record Unsold (Garbage)")
    with st.form("add_garbage"):
        veg = st.text_input("Vegetable Discarded")
        qty = st.number_input("Quantity Discarded", min_value=0.0)
        date_removed = st.date_input("Date Removed", datetime.date.today())
        submitted = st.form_submit_button("Record Discard")
        if submitted and veg:
            cur.execute("INSERT INTO garbage (vegetable, qty, date_removed) VALUES (?,?,?)",
                        (veg, qty, str(date_removed)))
            cur.execute("UPDATE inventory SET balance_qty = balance_qty - ? WHERE vegetable = ?", (qty, veg))
            conn.commit()
            st.success(f"Removed {qty} of {veg} from inventory")

    st.subheader("Garbage Records")
    df = pd.read_sql_query("SELECT * FROM garbage", conn)
    st.dataframe(df)

# RECEIVABLES
elif choice == "Receivables":
    st.header("Payment Receivable")
    df = pd.read_sql_query("SELECT * FROM receivables", conn)
    st.dataframe(df)

# PAYABLES
elif choice == "Payables":
    st.header("Record Payable")
    with st.form("add_payable"):
        vendor = st.text_input("Vendor")
        amount = st.number_input("Amount", min_value=0.0)
        due_date = st.date_input("Due Date", datetime.date.today())
        status = st.selectbox("Status", ["Pending","Paid","Advance"])
        payment_method = st.text_input("Payment Method")
        submitted = st.form_submit_button("Record Payable")
        if submitted and vendor:
            cur.execute("INSERT INTO payables (vendor, amount, due_date, status, payment_method) VALUES (?,?,?,?,?)",
                        (vendor, amount, str(due_date), status, payment_method))
            conn.commit()
            st.success(f"Payable recorded for {vendor}")

    st.subheader("Payables Records")
    df = pd.read_sql_query("SELECT * FROM payables", conn)
    st.dataframe(df)

# REPORTS
elif choice == "Reports":
    st.header("Summary Report")
    inv_df = pd.read_sql_query("SELECT vegetable, balance_qty FROM inventory", conn)
    sales_df = pd.read_sql_query("SELECT vegetable, qty, price FROM sales", conn)
    st.subheader("Inventory Balance")
    st.dataframe(inv_df)
    st.subheader("Total Sales")
    st.dataframe(sales_df)
