import streamlit as st
import mysql.connector
from datetime import datetime

# ------------------ DB CONNECTION ------------------
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="niru",
        database="hospitaldb"
    )

# ------------------ USER AUTH ------------------
def authenticate_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE username = %s AND password = %s", (username, password))
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result[0] if result else None

# ------------------ SESSION STATE ------------------
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""

# ------------------ PATIENT FUNCTIONS ------------------
def insert_patient(pid, name, age, gender, dob):
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO patient (P_ID, Name, Age, Gender, DOB) VALUES (%s, %s, %s, %s, %s)",
            (pid, name, age, gender, dob)
        )
        conn.commit()
        st.success("✅ Patient added successfully!")
    except mysql.connector.Error as err:
        st.error(f"❌ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def get_patients():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patient")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def search_patient(search_term):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patient WHERE P_ID = %s OR Name LIKE %s", (search_term, f"%{search_term}%"))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

# ------------------ BILL FUNCTIONS ------------------
def insert_bill(bid, pid, amount):
    try:
        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO bills (B_ID, P_ID, Amount) VALUES (%s, %s, %s)",
            (bid, pid, amount)
        )
        conn.commit()
        st.success("✅ Bill added successfully!")
    except mysql.connector.Error as err:
        st.error(f"❌ Error: {err}")
    finally:
        cursor.close()
        conn.close()

def get_bills():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bills")
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

def search_bills_by_pid(pid):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM bills WHERE P_ID = %s", (pid,))
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result

# ------------------ LOGIN PAGE ------------------
if not st.session_state.logged_in:
    st.title("🔐 Login to Hospital Management System")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            role = authenticate_user(username, password)
            if role:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.session_state.role = role
                st.success(f"✅ Logged in as {username} ({role})")
                st.rerun()
            else:
                st.error("❌ Invalid credentials")

# ------------------ MAIN APP ------------------
else:
    st.set_page_config(page_title="🏥 Hospital Management System", layout="wide")
    st.title("🏥 Hospital Management Dashboard")

    st.sidebar.title(f"Welcome, {st.session_state.username} ({st.session_state.role})")
    menu = ["Home", "View Patients", "View Bills", "Search Patient", "Search Bill by Patient ID"]

    if st.session_state.role == "Admin":
        menu.insert(1, "Add Patient")
        menu.insert(3, "Add Bill")

    choice = st.sidebar.selectbox("Menu", menu)

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""
        st.rerun()

    # ------------------ PAGES ------------------
    if choice == "Home":
        st.subheader("Welcome to the Hospital Management System")
        st.markdown("Manage Patients, Bills, Staff & Records seamlessly.")

    elif choice == "Add Patient":
        if st.session_state.role == "Admin":
            st.subheader("➕ Add New Patient")
            with st.form(key="add_patient_form"):
                col1, col2 = st.columns(2)
                with col1:
                    pid = st.number_input("Patient ID", min_value=1, step=1)
                    name = st.text_input("Patient Name")
                    age = st.number_input("Age", min_value=0, max_value=120)
                with col2:
                    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
                    dob = st.date_input("Date of Birth", min_value=datetime(1900, 1, 1))
                submit = st.form_submit_button("Add Patient")
                if submit:
                    insert_patient(pid, name, age, gender, dob)
        else:
            st.error("🚫 Access denied. Only Admins can add patients.")

    elif choice == "View Patients":
        st.subheader("📋 All Patients")
        data = get_patients()
        if data:
            st.dataframe(data, use_container_width=True)
        else:
            st.info("No patient records found.")

    elif choice == "Add Bill":
        if st.session_state.role == "Admin":
            st.subheader("🧾 Add New Bill")
            with st.form(key="add_bill_form"):
                bid = st.number_input("Bill ID", min_value=1, step=1)
                pid = st.number_input("Patient ID", min_value=1, step=1)
                amount = st.number_input("Amount (₹)", min_value=0.0, format="%.2f")
                submit_bill = st.form_submit_button("Add Bill")
                if submit_bill:
                    insert_bill(bid, pid, amount)
        else:
            st.error("🚫 Access denied. Only Admins can add bills.")

    elif choice == "View Bills":
        st.subheader("💳 Patient Bills")
        data = get_bills()
        if data:
            st.dataframe(data, use_container_width=True)
        else:
            st.info("No bill records found.")

    elif choice == "Search Patient":
        st.subheader("🔍 Search Patient by ID or Name")
        search_term = st.text_input("Enter Patient ID or Name")
        if st.button("Search"):
            result = search_patient(search_term)
            if result:
                st.dataframe(result)
            else:
                st.warning("No matching patient found.")

    elif choice == "Search Bill by Patient ID":
        st.subheader("🔎 Search Bills by Patient ID")
        pid = st.number_input("Enter Patient ID", min_value=1, step=1)
        if st.button("Search Bills"):
            result = search_bills_by_pid(pid)
            if result:
                st.dataframe(result)
            else:
                st.warning("No bills found for this patient.")
