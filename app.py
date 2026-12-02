import streamlit as st

st.set_page_config(
    page_title="Social Media Performance Analyser",
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
)

pg = st.navigation({
    "Overview": [
        st.Page("pages/1_Dashboard.py",  title="Dashboard",  icon=":material/dashboard:"),
    ],
    "Analytics": [
        st.Page("pages/2_Content_Analytics.py",  title="Content Analytics",  icon=":material/bar_chart:"),
        st.Page("pages/3_Time_Analytics.py",     title="Time Analytics",     icon=":material/schedule:"),
        st.Page("pages/4_ML_Model.py",           title="Content Calendar",   icon=":material/calendar_month:"),
    ],
    "AI & Intelligence": [
        st.Page("pages/5_Predict_Performance.py",       title="Predict Performance",        icon=":material/auto_graph:"),
        st.Page("pages/6_Recommendations.py",           title="Recommendations",            icon=":material/lightbulb:"),
        st.Page("pages/8_Caption_Hashtag_Optimizer.py", title="Caption & Hashtag",          icon=":material/edit_note:"),
        st.Page("pages/9_Viral_Post_Detector.py",       title="Viral Post Detector",        icon=":material/trending_up:"),
    ],
    "Content Planning": [
        st.Page("pages/10_Batch_Predict.py",  title="Batch Predict",     icon=":material/batch_prediction:"),
        st.Page("pages/11_7Day_Planner.py",   title="7-Day Planner",     icon=":material/event_note:"),
        st.Page("pages/12_Goal_Tracker.py",   title="Goal Tracker",      icon=":material/flag:"),
    ],
    "Other": [
        st.Page("pages/7_About_Project.py",   title="About Project",     icon=":material/info:"),
    ],
})

pg.run()
