import streamlit as st
import sqlite3
import pandas as pd
from datetime import date

# ---------------- DB ----------------
conn = sqlite3.connect("patients.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT,
    dob TEXT,
    email TEXT,
    glucose REAL,
    haemoglobin REAL,
    cholesterol REAL,
    remarks TEXT
)
""")

conn.commit()

# ---------------- TITLE ----------------
st.title("Health Prediction Application")

# ---------------- INPUT FORM ----------------
full_name = st.text_input("Full Name")

dob = st.date_input(
    "Date of Birth",
    min_value=date(1950, 1, 1),
    max_value=date.today()
)

email = st.text_input("Email Address")

glucose = st.number_input("Glucose", min_value=0.0)
haemoglobin = st.number_input("Haemoglobin", min_value=0.0)
cholesterol = st.number_input("Cholesterol", min_value=0.0)

# ---------------- SAVE PATIENT ----------------
if st.button("Save Patient"):

    if "@" not in email:
        st.error("Enter Valid Email")
    else:

        # AI RULE BASED PREDICTION
        if glucose >= 2.0:
            remarks = "High Diabetes Risk"
        elif haemoglobin <= 1.0:
            remarks = "Severe Anemia Risk"
        elif cholesterol >= 2.5:
            remarks = "High Heart Disease Risk"
        elif glucose >= 1.5:
            remarks = "Borderline Diabetes Risk"
        else:
            remarks = "Normal"

        cursor.execute("""
        INSERT INTO patients
        (full_name,dob,email,glucose,haemoglobin,cholesterol,remarks)
        VALUES (?,?,?,?,?,?,?)
        """, (
            full_name,
            str(dob),
            email,
            glucose,
            haemoglobin,
            cholesterol,
            remarks
        ))

        conn.commit()

        st.success("Patient Record Saved Successfully")
        st.rerun()

# ---------------- UPDATE SECTION ----------------
if "edit_id" in st.session_state:

    st.subheader("Update Patient")

    u_name = st.text_input("Full Name", st.session_state["full_name"])
    u_email = st.text_input("Email", st.session_state["email"])

    u_glucose = st.number_input("Glucose", value=st.session_state["glucose"])
    u_hb = st.number_input("Haemoglobin", value=st.session_state["haemoglobin"])
    u_chol = st.number_input("Cholesterol", value=st.session_state["cholesterol"])

    if st.button("Update Record"):

        cursor.execute("""
        UPDATE patients
        SET full_name=?, email=?, glucose=?, haemoglobin=?, cholesterol=?
        WHERE id=?
        """, (
            u_name,
            u_email,
            u_glucose,
            u_hb,
            u_chol,
            st.session_state["edit_id"]
        ))

        conn.commit()

        st.success("Record Updated Successfully")
        st.session_state.clear()
        st.rerun()

st.subheader("Patient Records")

df = pd.read_sql_query("SELECT * FROM patients", conn)

for index, row in df.iterrows():

    col1, col2, col3, col4, col5 = st.columns([1,2,2,2,1])

    col1.write(row["id"])
    col2.write(row["full_name"])
    col3.write(row["email"])

    # EDIT BUTTON
    if col4.button("Edit", key=f"edit_{row['id']}"):

        st.session_state["edit_id"] = row["id"]
        st.session_state["full_name"] = row["full_name"]
        st.session_state["email"] = row["email"]
        st.session_state["glucose"] = row["glucose"]
        st.session_state["haemoglobin"] = row["haemoglobin"]
        st.session_state["cholesterol"] = row["cholesterol"]

        st.rerun()

    # DELETE BUTTON
    if col5.button("Delete", key=f"del_{row['id']}"):

        cursor.execute("DELETE FROM patients WHERE id=?", (row["id"],))
        conn.commit()

        st.success("Record Deleted Successfully")
        st.rerun()