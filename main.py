import json
import os
import numpy as np
import pandas as pd
import plotly.express as px
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import streamlit as st

# ------------------ PAGE CONFIG ------------------
st.set_page_config(page_title="Career Guidance System", page_icon="🎯", layout="wide")

# ------------------ STYLING ------------------
st.markdown(
    """
<style>
.big-title {font-size:38px !important; font-weight:bold; color:#4CAF50;}
.section {font-size:26px !important; font-weight:bold; margin-top:20px;}
.sub {font-size:20px !important; font-weight:bold; color:#2196F3;}
.text {font-size:18px !important;}
</style>
""",
    unsafe_allow_html=True,
)

# ------------------ USER DB ------------------
USER_FILE = "users.json"
DATA_FILE = "career_data_1000.csv"
FEATURE_COLS = ["interest", "skill", "subject", "personality"]


def load_users():
    if not os.path.exists(USER_FILE):
        return {}
    try:
        with open(USER_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_users(users_dict):
    with open(USER_FILE, "w", encoding="utf-8") as f:
        json.dump(users_dict, f, indent=2)


users = load_users()

# ------------------ LOGIN ------------------
def login():
    st.markdown("<div class='big-title'>🔐 Login / Signup</div>", unsafe_allow_html=True)

    option = st.radio("Choose Option", ["Login", "Signup"])
    user = st.text_input("Username").strip()
    pwd = st.text_input("Password", type="password")

    if option == "Signup":
        if st.button("Create Account", key="signup_btn"):
            if not user or not pwd:
                st.warning("Please enter both a username and a password.")
            elif user in users:
                st.error("User already exists")
            else:
                users[user] = pwd
                save_users(users)
                st.success("Account created! You can now log in.")

    if option == "Login":
        if st.button("Login", key="login_btn"):
            if user in users and users[user] == pwd:
                st.session_state["user"] = user
                st.rerun()
            else:
                st.error("Invalid login")


if "user" not in st.session_state:
    login()
    st.stop()


# ------------------ DATA & ML MODEL ------------------
@st.cache_data
def load_dataset(file_path):
    if not os.path.exists(file_path):
        return None
    df = pd.read_csv(file_path)
    required_cols = FEATURE_COLS + ["career"]
    missing = [col for col in required_cols if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in CSV: {', '.join(missing)}")

    df = df.dropna(subset=required_cols).copy()
    for col in required_cols:
        df[col] = df[col].astype(str).str.strip()
    return df


@st.cache_resource
def train_model(df):
    encoders = {}
    encoded_df = pd.DataFrame(index=df.index)

    for col in FEATURE_COLS + ["career"]:
        le = LabelEncoder()
        encoded_df[col] = le.fit_transform(df[col])
        encoders[col] = le

    X = encoded_df[FEATURE_COLS]
    y = encoded_df["career"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    model = RandomForestClassifier(
        n_estimators=200,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    accuracy = float(model.score(X_test, y_test)) if len(X_test) > 0 else 0.0

    return model, encoders, accuracy


try:
    raw_df = load_dataset(DATA_FILE)
except ValueError as err:
    st.error(f"❌ Dataset error: {err}")
    st.stop()

if raw_df is None or raw_df.empty:
    st.write("Available files:", os.listdir())
    st.error("❌ Dataset file `career_data_1000.csv` not found or empty. Upload it to your project folder/GitHub.")
    st.stop()

model, encoders, accuracy = train_model(raw_df)

# ------------------ SIDEBAR ------------------
st.sidebar.markdown(f"**Logged in as:** `{st.session_state['user']}`")
menu = st.sidebar.radio(
    "Menu",
    [
        "🏠 Home",
        "🎓 After 10th",
        "📘 After 12th",
        "💼 Career Sectors",
        "🤖 AI Recommendation",
        "🚪 Logout",
    ],
)

# ------------------ HOME ------------------
if menu == "🏠 Home":
    st.markdown("<div class='big-title'>🎯 Career Guidance System</div>", unsafe_allow_html=True)
    st.markdown(
        "<div class='text'>This system helps students choose the best career path after 10th and 12th.</div>",
        unsafe_allow_html=True,
    )

# ------------------ AFTER 10TH ------------------
elif menu == "🎓 After 10th":
    st.markdown("<div class='big-title'>🎓 Career Options After 10th</div>", unsafe_allow_html=True)

    st.markdown("<div class='section'>📚 1. Intermediate (11th & 12th)</div>", unsafe_allow_html=True)
    st.markdown(
        """
Most common and best option for higher studies

Streams:
- 🔬 Science (MPC / BiPC)
- 💼 Commerce
- 🎨 Arts

✔ Leads to degree courses like Engineering, Medical, Business, etc.
"""
    )

    st.markdown("<div class='section'>🛠️ 2. Polytechnic Diploma</div>", unsafe_allow_html=True)
    st.markdown(
        """
Engineering diploma after 10th

Courses:
- Mechanical
- Civil
- Computer Science

Benefits:
- Early job opportunities
- Direct entry to B.Tech (2nd year)
"""
    )

    st.markdown("<div class='section'>⚙️ 3. ITI (Industrial Training Institute)</div>", unsafe_allow_html=True)
    st.markdown(
        """
Skill-based technical training

Trades:
- Electrician
- Fitter
- Welder

✔ Quick job opportunities
✔ Good for hands-on learners
"""
    )

    st.markdown("<div class='section'>🏥 4. Paramedical Courses</div>", unsafe_allow_html=True)
    st.markdown(
        """
Healthcare support roles

Courses:
- Lab Technician
- Nursing Assistant

✔ Stable career in hospitals
"""
    )

    st.markdown("<div class='section'>🌾 5. Agriculture</div>", unsafe_allow_html=True)
    st.markdown(
        """
Farming and agri-business

✔ Government jobs + business opportunities
"""
    )

    st.markdown("<div class='section'>🎨 6. Creative Fields</div>", unsafe_allow_html=True)
    st.markdown(
        """
For creative students

Options:
- Designing
- Animation
- Media

✔ Freelancing + job opportunities
"""
    )

    st.markdown("<div class='section'>🏨 7. Hotel Management</div>", unsafe_allow_html=True)
    st.markdown(
        """
Hospitality industry

✔ Jobs in hotels, tourism, airlines
"""
    )

    st.markdown("<div class='section'>🏃 8. Sports</div>", unsafe_allow_html=True)
    st.markdown(
        """
Physical careers

✔ Athlete, Coach, Trainer
"""
    )

    st.markdown("<div class='section'>🪖 9. Defense</div>", unsafe_allow_html=True)
    st.markdown(
        """
Army, Navy careers

✔ Discipline + respect
"""
    )

    st.markdown("<div class='section'>💼 10. Business / Freelancing</div>", unsafe_allow_html=True)
    st.markdown(
        """
Start early earning

✔ Online work, small business
"""
    )

    st.markdown("---")
    st.markdown("<div class='section'>📊 Career Insights Dashboard</div>", unsafe_allow_html=True)

    st.subheader("📊 Career Distribution Based on Interest")
    fig1 = px.histogram(raw_df, x="interest", color="career", title="Interest vs Career")
    st.plotly_chart(fig1, width="stretch")

    st.subheader("📊 Skills Distribution")
    fig2 = px.pie(raw_df, names="skill", title="Skill Distribution")
    st.plotly_chart(fig2, width="stretch")

    st.subheader("📊 Personality Insights")
    personality_counts = raw_df["personality"].value_counts().reset_index()
    personality_counts.columns = ["personality", "count"]
    fig3 = px.bar(
        personality_counts,
        x="personality",
        y="count",
        title="Personality Count",
    )
    st.plotly_chart(fig3, width="stretch")

    st.success("💡 Insight: Choose stream based on your interest + skills combination")

# ------------------ AFTER 12TH ------------------
elif menu == "📘 After 12th":
    st.markdown("<div class='big-title'>📘 Career Options After 12th</div>", unsafe_allow_html=True)

    st.markdown("<div class='section'>🔬 Science Stream</div>", unsafe_allow_html=True)

    st.markdown("<div class='sub'>💻 MPC (Maths)</div>", unsafe_allow_html=True)
    st.markdown(
        """
Courses:
- B.Tech / BE
- BCA
- B.Sc
- Architecture

Careers:
- Software Engineer
- AI Engineer
- Data Scientist
"""
    )

    st.markdown("<div class='sub'>🏥 BiPC (Biology)</div>", unsafe_allow_html=True)
    st.markdown(
        """
Courses:
- MBBS
- BDS
- Pharmacy
- Nursing

Careers:
- Doctor
- Nurse
- Pharmacist
"""
    )

    st.markdown("<div class='section'>💼 Commerce</div>", unsafe_allow_html=True)
    st.markdown(
        """
Courses:
- B.Com
- BBA

Professional:
- CA, CS, CMA

Careers:
- Accountant
- Banker
"""
    )

    st.markdown("<div class='section'>🎨 Arts</div>", unsafe_allow_html=True)
    st.markdown(
        """
Courses:
- BA
- Law
- Journalism

Careers:
- Lawyer
- Teacher
"""
    )

    st.markdown("<div class='section'>🏛️ Government Jobs</div>", unsafe_allow_html=True)
    st.markdown(
        """
- NDA
- SSC
- Railways
- Police
"""
    )

    st.markdown("<div class='section'>💻 Skill Courses</div>", unsafe_allow_html=True)
    st.markdown(
        """
- AI/ML
- Web Dev
- Cyber Security

✔ Fast job opportunities
"""
    )

    st.markdown("<div class='section'>🚀 Business & Freelancing</div>", unsafe_allow_html=True)
    st.markdown(
        """
- Startup
- YouTube
- Freelancing
"""
    )

    st.markdown("<div class='section'>💡 Best Suggestion</div>", unsafe_allow_html=True)
    st.success(
        """
👉 Choose based on interest
👉 For AI/ML → B.Tech CSE
👉 Combine skills + degree
"""
    )

    st.markdown("---")
    st.markdown("<div class='section'>📊 Career Insights Dashboard</div>", unsafe_allow_html=True)

    st.subheader("📊 Subject vs Career")
    fig1 = px.histogram(raw_df, x="subject", color="career", title="Subjects and Career Paths")
    st.plotly_chart(fig1, width="stretch")

    st.subheader("📊 Interest vs Skill")
    fig2 = px.scatter(raw_df, x="interest", y="skill", color="career", title="Interest vs Skill Mapping")
    st.plotly_chart(fig2, width="stretch")

    st.subheader("📊 Career Popularity")
    career_counts = raw_df["career"].value_counts().reset_index()
    career_counts.columns = ["career", "count"]
    fig3 = px.bar(career_counts, x="career", y="count", title="Most Popular Careers")
    st.plotly_chart(fig3, width="stretch")

    st.success("💡 Insight: Choose career based on subject strength + interest")

# ------------------ CAREER SECTORS ------------------
elif menu == "💼 Career Sectors":
    st.markdown("<div class='big-title'>💼 Career Sectors</div>", unsafe_allow_html=True)

    st.markdown("<div class='section'>🏛️ Public Sector (Government)</div>", unsafe_allow_html=True)
    st.markdown(
        """
Jobs provided by the government with high job security and benefits.

**Examples:**
- UPSC (IAS, IPS)
- Banking (SBI, IBPS)
- Railways
- Defense
- SSC

**Advantages:**
- Job security
- Fixed working hours
- Pension & benefits

**Challenges:**
- Tough competition
- Slower career growth

**What to Study:**
- GK
- Reasoning
- English
- Current Affairs
"""
    )

    st.markdown("<div class='section'>🏢 Private Sector</div>", unsafe_allow_html=True)
    st.markdown(
        """
Jobs in companies and industries with faster growth and higher salary potential.

**Examples:**
- IT (Software Developer)
- Marketing
- Finance
- HR
- Design

**Advantages:**
- High salary
- Fast career growth
- More opportunities

**Challenges:**
- Job pressure
- Less job security

**What to Study:**
- Technical skills
- Communication
- Domain knowledge
"""
    )

    st.markdown("<div class='section'>✅ Tip</div>", unsafe_allow_html=True)
    st.success(
        """
👉 Choose Public Sector for stability
👉 Choose Private Sector for growth and salary
"""
    )

# ------------------ AI RECOMMENDATION ------------------
elif menu == "🤖 AI Recommendation":
    st.markdown("<div class='big-title'>🤖 Smart Career Recommendation</div>", unsafe_allow_html=True)

    interest_options = sorted(raw_df["interest"].unique().tolist())
    skill_options = sorted(raw_df["skill"].unique().tolist())
    subject_options = sorted(raw_df["subject"].unique().tolist())
    personality_options = sorted(raw_df["personality"].unique().tolist())

    interest = st.selectbox("🎯 Interest", interest_options)
    skill = st.selectbox("⚡ Skill", skill_options)
    subject = st.selectbox("📚 Subject", subject_options)
    personality = st.selectbox("🧠 Personality", personality_options)

    salary = st.selectbox("💰 Expected Salary Level", ["High Salary", "Moderate", "Stable Income"])
    location_pref = st.radio("🌍 Work Preference", ["Work in India", "Abroad", "Remote Work"])
    study_pref = st.radio(
        "📖 Study Preference",
        ["Long-term study (5+ years)", "Short-term (1-3 years)", "Skill-based courses"],
    )

    if st.button("🔍 Get Recommendation", key="predict_btn"):
        st.markdown("## 🎯 Top 3 Career Matches For You")

        try:
            input_df = pd.DataFrame(
                [
                    {
                        "interest": encoders["interest"].transform([interest])[0],
                        "skill": encoders["skill"].transform([skill])[0],
                        "subject": encoders["subject"].transform([subject])[0],
                        "personality": encoders["personality"].transform([personality])[0],
                    }
                ]
            )

            probs = model.predict_proba(input_df)[0]
            career_labels = encoders["career"].inverse_transform(model.classes_)
            top_indices = np.argsort(probs)[::-1][: min(3, len(probs))]

            top_matches = [
                {
                    "Rank": f"#{rank}",
                    "Career": career_labels[idx],
                    "Probability (%)": round(float(probs[idx]) * 100, 2),
                }
                for rank, idx in enumerate(top_indices, start=1)
            ]

            top_career = top_matches[0]["Career"]
            top_prob = top_matches[0]["Probability (%)"]

            st.success(f"🏆 Top Match: **{top_career}** ({top_prob:.2f}%)")
            st.dataframe(pd.DataFrame(top_matches), hide_index=True, width="stretch")

            for match in top_matches:
                st.progress(
                    min(max(int(round(match["Probability (%)"])), 0), 100),
                    text=f"{match['Rank']} {match['Career']}: {match['Probability (%)']:.2f}%",
                )

            st.write(f"📊 Model Test Accuracy: {accuracy * 100:.2f}%")

            st.markdown("### 📊 Recommendation Confidence")
            confidence_val = min(max(int(round(top_prob)), 0), 100)
            st.progress(confidence_val)
            if top_prob >= 70:
                confidence_label = "High"
            elif top_prob >= 40:
                confidence_label = "Moderate"
            else:
                confidence_label = "Low"
            st.write(f"🔍 Confidence Level: **{confidence_label}** ({top_prob:.2f}%)")

        except Exception as err:
            st.error(f"⚠️ Could not generate prediction: {err}")

        st.markdown("### 💡 Smart Suggestions")

        if salary == "High Salary":
            st.warning("💰 Focus on IT, AI, Data Science, Management")

        if study_pref == "Short-term (1-3 years)":
            st.warning("⏳ Try skill-based courses")

        if location_pref == "Abroad":
            st.warning("🌍 Prepare for IELTS/GRE")

        if "Communication" in skill:
            st.warning("🗣️ Marketing, HR, Teaching are great options")

        st.success("✅ Tip: Choose career based on Interest + Skills + Future Demand")

# ------------------ LOGOUT ------------------
elif menu == "🚪 Logout":
    st.session_state.pop("user", None)
    st.rerun()
