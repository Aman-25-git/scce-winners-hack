import streamlit as st
import sqlite3
import pandas as pd

# ----------------------------------------
# DATABASE SETUP
# ----------------------------------------
conn = sqlite3.connect("career_guidance.db", check_same_thread=False)
cursor = conn.cursor()

# Careers table (NEW FORMAT)
cursor.execute("""
CREATE TABLE IF NOT EXISTS careers (
    category TEXT,
    result TEXT,
    min_score INTEGER,
    max_score INTEGER,
    colleges TEXT,
    admission TEXT,
    jobs TEXT
)
""")

# Insert mapped data only once
cursor.execute("SELECT COUNT(*) FROM careers")
if cursor.fetchone()[0] == 0:
    careers_data = [

        # TECHNOLOGY
        ("Technology", "Degree in BCA / BSc Computers", 0, 64,
         "Local Degree Colleges",
         "10+2 any stream",
         "Junior Developer, Technician"),

        ("Technology", "Engineering (CSE/IT)", 65, 75,
         "IIT, NIT, IIIT, Private Engineering Colleges",
         "JEE / EAMCET / State Exams",
         "Software Engineer, Cloud Engineer"),

        ("Technology", "Advanced Engineering (AI / ML / Cyber Security)", 76, 100,
         "Top-tier IITs, IIIT Hyderabad, MIT-WPU",
         "JEE Advanced, JEE Mains",
         "AI Engineer, Cyber Expert, ML Scientist"),

        # HEALTHCARE
        ("Healthcare", "Nursing / Paramedical", 0, 64,
         "Govt Nursing Colleges",
         "10+2 with Biology",
         "Nurse, Lab Technician"),

        ("Healthcare", "MBBS", 65, 75,
         "AIIMS, Govt Medical Colleges",
         "NEET",
         "Doctor (General Practitioner)"),

        ("Healthcare", "Specialist Doctor", 76, 100,
         "AIIMS, JIPMER, CMC",
         "NEET + PG",
         "Cardiologist, Neurologist, Dermatologist"),

        # BUSINESS
        ("Business", "BBA / B.Com", 0, 64,
         "Local Degree Colleges",
         "10+2 any stream",
         "Accountant, Sales Manager"),

        ("Business", "MBA Pathway", 65, 75,
         "IIMs, XLRI, IIFM",
         "CAT / MAT",
         "Manager, HR, Finance Associate"),

        ("Business", "IIM-Level Advanced Management", 76, 100,
         "IIM A/B/C",
         "CAT 99%",
         "Business Consultant, Investment Manager"),

        # ARTS
        ("Arts", "BA Arts / Fine Arts Basic", 0, 64,
         "Degree Colleges, Fine Arts Colleges",
         "10+2 any stream",
         "Artist, Assistant Designer"),

        ("Arts", "NIFT / NID Designer", 65, 75,
         "NIFT, NID",
         "Entrance + Portfolio",
         "Fashion Designer, UI Designer"),

        ("Arts", "Creative Director / Animation Specialist", 76, 100,
         "NID, Film Institutes",
         "Portfolio",
         "Creative Director, Senior Animator"),
    ]

    cursor.executemany("INSERT INTO careers VALUES (?,?,?,?,?,?,?)", careers_data)
    conn.commit()

# ----------------------------------------
# USER HISTORY TABLE
# ----------------------------------------
cursor.execute("""
CREATE TABLE IF NOT EXISTS user_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    interest TEXT,
    primary_skill TEXT,
    score INTEGER,
    result TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()

# ----------------------------------------
# AI RECOMMENDATION LOGIC
# ----------------------------------------
def ai_recommend(interest, score):
    cursor.execute("SELECT * FROM careers WHERE category = ?", (interest,))
    careers = cursor.fetchall()

    for row in careers:
        category, result, min_s, max_s, colleges, admission, jobs = row
        if min_s <= score <= max_s:
            return row
    return None

# ----------------------------------------
# STREAMLIT UI
# ----------------------------------------
st.set_page_config(page_title="AI Career Guidance Tool", page_icon="🎓")

st.markdown("<h1 style='text-align:center;color:#34d399'>🎓 AI Career Guidance & College Selection Tool</h1>", unsafe_allow_html=True)

name = st.text_input("👤 Student Name")

# User interest selection
interest = st.selectbox("🎯 Area of Interest", ["Technology", "Healthcare", "Business", "Arts"])

# ----------------------------------------
# AUTO-SELECT PRIMARY SKILL BASED ON INTEREST
# ----------------------------------------
auto_skills = {
    "Technology": "Programming",
    "Healthcare": "Analysis",
    "Business": "Management",
    "Arts": "Design"
}

primary_skill = auto_skills[interest]

st.success(f"🛠 Primary Skill Auto-Detected: **{primary_skill}**")

score = st.number_input("📊 Academic Score (%)", min_value=0, max_value=100, step=1)

# ----------------------------------------
# SUBMIT BUTTON
# ----------------------------------------
if st.button("🚀 Get AI Recommendation"):
    if name.strip() == "":
        st.warning("Please enter a name.")
    else:
        data = ai_recommend(interest, score)

        if not data:
            st.error("No match found.")
        else:
            category, result, min_s, max_s, colleges, admission, jobs = data

            # Save history
            cursor.execute("""
                INSERT INTO user_history (name, interest, primary_skill, score, result)
                VALUES (?, ?, ?, ?, ?)
            """, (name, interest, primary_skill, score, result))
            conn.commit()

            # Display Result Card
            st.markdown("---")
            st.markdown(f"""
            <div style="background:#111827;padding:22px;border-radius:16px;color:white;">
                <h2 style="color:#34d399">🎯 Recommendation Result</h2>
                <p><b>👤 Student:</b> {name}</p>
                <p><b>Category:</b> {interest}</p>
                <p><b>Primary Skill:</b> {primary_skill}</p>
                <p><b>Recommended Path:</b> {result}</p>
                <p><b>🏫 Colleges:</b> {colleges}</p>
                <p><b>📋 Admission:</b> {admission}</p>
                <p><b>🚀 Career Options:</b> {jobs}</p>
            </div>
            """, unsafe_allow_html=True)

st.markdown("---")
st.caption("Next-Gen AI Hackathon | SCCE WINNERS 🏆")

# ----------------------------------------
# PASSWORD PROTECTED DB VIEWER
# ----------------------------------------
st.markdown("## 🔐 Admin Login Required to View Database")

admin_password = st.text_input("Enter Admin Password", type="password")
CORRECT_PASSWORD = "admin123"   # Change this

if admin_password == CORRECT_PASSWORD:

    st.success("Admin Verified! Database Viewer Unlocked.")

    # Show available tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    table_names = [t[0] for t in tables]

    table_choice = st.selectbox("Select a table to view", table_names)

    df = pd.read_sql_query(f"SELECT * FROM {table_choice}", conn)
    st.dataframe(df)

elif admin_password != "":
    st.error("Incorrect password. Access denied.")
