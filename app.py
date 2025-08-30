# # app.py
# import streamlit as st
# import mysql.connector
# import pandas as pd
# import matplotlib.pyplot as plt
# import calendar
# from datetime import datetime

# st.set_page_config(page_title="Family Expense Tracker", layout="wide")

# # --- DB connection factory (creates a new connection per call) ---
# def get_connection():
#     creds = st.secrets["mysql"]
#     return mysql.connector.connect(
#         host=creds["host"],
#         user=creds["user"],
#         password=creds["password"],
#         database=creds["database"],
#         port=int(creds.get("port", 3306))
#     )

# # --- Initialize table if missing ---
# def init_db():
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute("""
#     CREATE TABLE IF NOT EXISTS expenses (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         name VARCHAR(255),
#         amount DECIMAL(10,2),
#         category VARCHAR(100),
#         date DATE
#     );
#     """)
#     conn.commit()
#     cursor.close()
#     conn.close()

# def add_expense(name, amount, category, date):
#     conn = get_connection()
#     cursor = conn.cursor()
#     cursor.execute(
#         "INSERT INTO expenses (name, amount, category, date) VALUES (%s, %s, %s, %s)",
#         (name, amount, category, date)
#     )
#     conn.commit()
#     cursor.close()
#     conn.close()

# def get_all_expenses():
#     conn = get_connection()
#     cursor = conn.cursor(dictionary=True)
#     cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
#     rows = cursor.fetchall()
#     cursor.close()
#     conn.close()
#     return rows

# # --- Run DB init once on app start ---
# init_db()

# # --- UI ---
# st.title("💰 Family Expense Tracker (MySQL)")

# with st.form("add_expense_form", clear_on_submit=True):
#     name = st.text_input("Expense name")
#     amount = st.number_input("Amount", min_value=0.0, format="%f")
#     category = st.selectbox("Category", ["Food", "Rent", "Transport", "Utilities", "Other"])
#     date = st.date_input("Date", value=datetime.today())
#     submitted = st.form_submit_button("Add Expense")
#     if submitted:
#         add_expense(name, float(amount), category, date.strftime("%d-%m-%Y"))
#         st.success("Expense added ✅")

# st.markdown("---")

# # Show and visualize data
# if st.button("Refresh / Show All"):
#     rows = get_all_expenses()
#     if rows:
#         df = pd.DataFrame(rows)
#         df["date"] = pd.to_datetime(df["date"])
#         st.dataframe(df)

#         # totals
#         st.subheader("Category totals")
#         cat = df.groupby("category")["amount"].sum().reset_index()
#         st.bar_chart(cat.set_index("category"))

#         st.subheader("Monthly summary")
#         monthly = df.groupby(df["date"].dt.to_period("M"))["amount"].sum().reset_index()
#         monthly["date"] = monthly["date"].dt.to_timestamp()
#         st.line_chart(monthly.set_index("date"))
#     else:
#         st.info("No expenses recorded yet.")



import streamlit as st
import mysql.connector
import pandas as pd
import matplotlib.pyplot as plt
import calendar
from datetime import datetime

# ---- DB connection ----
def get_connection():
    conn = mysql.connector.connect(
        host=st.secrets["mysql"]["host"],
        user=st.secrets["mysql"]["user"],
        password=st.secrets["mysql"]["password"],
        database=st.secrets["mysql"]["database"]
    )
    return conn

st.set_page_config(page_title="Family Expense Tracker", layout="wide")

st.title("💰 Family Monthly Expense Tracker")

# ---- Top: Income ----
st.subheader("Set / Update Total Monthly Income")
month = datetime.now().strftime("%d-%m-%Y")
income = st.number_input("Monthly Income", min_value=0, step=1000)

if st.button("Save Income"):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO income (month, income) VALUES (%s, %s) ON DUPLICATE KEY UPDATE income=%s",
        (month, income, income)
    )
    conn.commit()
    conn.close()
    st.success(f"Saved income for {month}: ₹{income}")




# Two columns layout
col1, col2 = st.columns([2,3])

# with col1:
#     st.subheader("💸 Add Expenditure")

#     name = st.text_input("Expense Name")
#     amount = st.number_input("Amount", min_value=0.0, step=10.0)
#     category = st.selectbox("Category", ["Food", "Transport", "Bills", "Entertainment", "Other"])
#     date = st.date_input("Date", datetime.today())

#     if st.button("Add Expense"):
#         conn = get_connection()
#         cursor = conn.cursor()
#         cursor.execute(
#             "INSERT INTO expenses (name, amount, category, date) VALUES (%s, %s, %s, %s)",
#             (name, amount, category, date)
#         )
#         conn.commit()
#         conn.close()
#         st.success("Expense Added ✅")

#     # Show table
#     conn = get_connection()
#     df = pd.read_sql("SELECT * FROM expenses", conn)
#     conn.close()
#     st.dataframe(df)

with col1:
    st.subheader("💸 Manage Expenditures")

    # --- Add Expense ---
    name = st.text_input("Expense Name")
    amount = st.number_input("Amount", min_value=0.0, step=10.0)
    category = st.selectbox("Category", ["Food","Rent", "Daddy Ola", "Metro", "Mummy Grocery", "Library" ,"Juice","Milk","others"])
    date = st.date_input("Date", datetime.today())

    if st.button("Add Expense"):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO expenses (name, amount, category, date) VALUES (%s, %s, %s, %s)",
            (name, amount, category, date)
        )
        conn.commit()
        conn.close()
        st.success("✅ Expense Added")

    # --- Show Table ---
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM expenses", conn)
    conn.close()

    if not df.empty:
        st.dataframe(df)

        # --- Remove Expense ---
        st.subheader("🗑 Remove Expense")
        expense_to_delete = st.selectbox("Select expense to delete", df.apply(lambda x: f"{x['id']} - {x['name']} - ₹{x['amount']}", axis=1))

        if st.button("Delete Selected Expense"):
            delete_id = int(expense_to_delete.split(" - ")[0])  # get id from string
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM expenses WHERE id=%s", (delete_id,))
            conn.commit()
            conn.close()
            st.success(f"✅ Expense with ID {delete_id} deleted")



with col2:
    st.subheader("📊 Analysis & Graphs")
    if not df.empty:
        # Category-wise
        cat_sum = df.groupby("category")["amount"].sum()

        fig1, ax1 = plt.subplots()
        ax1.pie(cat_sum, labels=cat_sum.index, autopct="%1.1f%%")
        ax1.set_title("Category-wise Expenses")
        st.pyplot(fig1)

        # Monthly trend
        df["month"] = pd.to_datetime(df["date"]).dt.to_period("M")
        trend = df.groupby("month")["amount"].sum()

        fig2, ax2 = plt.subplots()
        trend.plot(kind="bar", ax=ax2)
        ax2.set_title("Monthly Expense Trend")
        st.pyplot(fig2)




st.subheader("💵 Monthly Savings")

# Get this month’s income
conn = get_connection()
income_df = pd.read_sql("SELECT * FROM income WHERE month=%s", conn, params=[month])
conn.close()

if not df.empty and not income_df.empty:
    total_income = income_df.iloc[0]["income"]

    # ✅ Make sure date is datetime
    df["date"] = pd.to_datetime(df["date"])

    # Filter this month's expenses
    total_expense = df[df["date"].dt.to_period("M") == pd.Period(month)]["amount"].sum()

    savings = total_income - total_expense

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Income", f"₹{total_income:,.0f}")
    col2.metric("Total Expense", f"₹{total_expense:,.0f}")
    col3.metric("Savings", f"₹{savings:,.0f}")
else:
    st.info("Please set this month’s income and add expenses first.")
