import streamlit as st
import mysql.connector
from mysql.connector import Error

# Set up page config
st.set_page_config(page_title="Hospital Management", layout="wide")

# ---------- DATABASE CONNECTION ----------
@st.cache_resource
def connect():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            database="hospitaldb",
            user="root",
            password="niru"
        )
        if connection.is_connected():
            return connection
    except Error as e:
        st.error(f"Error while connecting to MySQL: {e}")
        return None

connection = connect()
if not connection:
    st.stop()

# ---------- DATABASE OPERATIONS ----------
def insert_patient(name, age, gender, contact):
    cursor = connection.cursor()
    query = "INSERT INTO patient (name, age, gender, contact) VALUES (%s, %s, %s, %s)"
    cursor.execute(query, (name, age, gender, contact))
    connection.commit()
    st.success("✅ Patient registered successfully!")

def get_patients():
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM patient")
    return cursor.fetchall()

def get_bills():
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM bill")
    return cursor.fetchall()

def search_patient_by_name(name):
    cursor = connection.cursor()
    query = "SELECT * FROM patient WHERE name LIKE %s"
    cursor.execute(query, ('%' + name + '%',))
    return cursor.fetchall()

def search_bill_by_patient_id(pid):
    cursor = connection.cursor()
    query = "SELECT * FROM bill WHERE patient_id = %s"
    cursor.execute(query, (pid,))
    return cursor.fetchall()

# ---------- USER LOGIN ----------
def login_user(username, password):
    if username == "admin" and password == "admin":
        return "admin"
    elif username == "user" and password == "user":
        return "user"
    return None

# ---------- LOGIN PAGE ----------
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'user_role' not in st.session_state:
    st.session_state.user_role = ""

if not st.session_state.logged_in:
    st.title("🔐 Login to Hospital Management System")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")
    if st.button("Login"):
        role = login_user(username, password)
        if role:
            st.session_state.logged_in = True
            st.session_state.user_role = role
            st.success(f"Welcome, {username} ({role})")
            st.experimental_rerun()
        else:
            st.error("Invalid credentials")
    st.stop()

# ---------- DASHBOARD ----------
st.sidebar.title(f"Welcome, {st.session_state.user_role} ({'admin' if st.session_state.user_role == 'admin' else 'user'})")

menu = st.sidebar.selectbox(
    "Menu",
    [
        "Home",
        "Register Patient",              # ✅ New Feature Added
        "View Patients",
        "View Bills",
        "Search Patient",
        "Search Bill by Patient ID"
    ]
)

# ---------- PAGE HANDLERS ----------
if menu == "Home":
    st.title("🏥 Hospital Management Dashboard")
    st.markdown("### Welcome to the Hospital Management System")
    st.write("Manage Patients, Bills, Staff & Records seamlessly.")

elif menu == "Register Patient":
    st.title("👤 Register New Patient")
    name = st.text_input("Full Name")
    age = st.number_input("Age", min_value=0, max_value=120)
    gender = st.selectbox("Gender", ["Male", "Female", "Other"])
    contact = st.text_input("Contact Number")
    if st.button("Register Patient"):
        insert_patient(name, age, gender, contact)

elif menu == "View Patients":
    st.title("📋 Patient List")
    patients = get_patients()
    if patients:
        st.table(patients)
    else:
        st.info("No patients found.")

elif menu == "View Bills":
    st.title("🧾 Bill List")
    bills = get_bills()
    if bills:
        st.table(bills)
    else:
        st.info("No bills found.")

elif menu == "Search Patient":
    st.title("🔍 Search Patient by Name")
    search_name = st.text_input("Enter patient name to search")
    if st.button("Search"):
        results = search_patient_by_name(search_name)
        if results:
            st.table(results)
        else:
            st.warning("No patient found.")

elif menu == "Search Bill by Patient ID":
    st.title("🔍 Search Bill by Patient ID")
    pid = st.number_input("Enter patient ID", min_value=1)
    if st.button("Search Bill"):
        results = search_bill_by_patient_id(pid)
        if results:
            st.table(results)
        else:
            st.warning("No bills found for this patient ID.")
