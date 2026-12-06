import os
import subprocess
import streamlit as st
import pandas as pd
import plotly.express as px
import streamlit.components.v1 as components
import folium

st.set_page_config(page_title="Bengaluru Ambulance Control Room", layout="wide")

AREAS = ["Whitefield", "Indiranagar", "Koramangala", "Jayanagar", "Electronic City"]
RESPONSE = {
    "Electronic City": 14.59,
    "Whitefield": 13.74,
    "Jayanagar": 13.72,
    "Koramangala": 13.63,
    "Indiranagar": 12.99,
}
FLEET_INITIAL = [
    ("AMB-01", "Whitefield", "Moving"),
    ("AMB-02", "Whitefield", "Available"),
    ("AMB-03", "Indiranagar", "Moving"),
    ("AMB-04", "Indiranagar", "On Call"),
    ("AMB-05", "Koramangala", "Moving"),
    ("AMB-06", "Koramangala", "Available"),
    ("AMB-07", "Jayanagar", "Moving"),
    ("AMB-08", "Jayanagar", "Available"),
    ("AMB-09", "Electronic City", "Moving"),
    ("AMB-10", "Electronic City", "On Call"),
]
ALERTS = [
    {"Alert ID": "EMG-101", "Location": "Whitefield", "Priority": "HIGH", "Ambulance": "AMB-01", "Status": "Dispatched"},
    {"Alert ID": "EMG-102", "Location": "Koramangala", "Priority": "MEDIUM", "Ambulance": "AMB-05", "Status": "On the way"},
    {"Alert ID": "EMG-103", "Location": "Electronic City", "Priority": "LOW", "Ambulance": "AMB-09", "Status": "Monitoring"},
]

st.markdown("""
<style>
.stApp { background: #081426; color: #f4f7fb; }
h1,h2,h3,p,label { color: #f4f7fb !important; }
.metric-card { background: #14243a; padding: 18px; border-radius: 12px; border: 1px solid #29405e; }
</style>
""", unsafe_allow_html=True)

if "fleet" not in st.session_state:
    st.session_state.fleet = pd.DataFrame(FLEET_INITIAL, columns=["Ambulance ID", "Area", "Status"])
if "dispatch" not in st.session_state:
    st.session_state.dispatch = None

st.title("🚑 BENGALURU AMBULANCE CONTROL ROOM")
st.caption("Academic demonstration dashboard — all fleet, incident and GPS information is simulated.")

fleet = st.session_state.fleet.copy()
counts = fleet["Status"].value_counts()
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Fleet", len(fleet))
c2.metric("Moving", int(counts.get("Moving", 0)))
c3.metric("Available", int(counts.get("Available", 0)))
c4.metric("On Call", int(counts.get("On Call", 0)))

st.divider()
left, right = st.columns(2)
with left:
    st.subheader("Fleet status distribution")
    status_data = fleet["Status"].value_counts().reset_index()
    status_data.columns = ["Status", "Ambulances"]
    st.plotly_chart(px.pie(status_data, names="Status", values="Ambulances",
                           hole=0.45, title="Ambulance status"), use_container_width=True)
with right:
    st.subheader("Ambulances by area")
    area_data = fleet.groupby("Area").size().reset_index(name="Ambulances")
    st.plotly_chart(px.bar(area_data, x="Area", y="Ambulances",
                           title="Fleet distribution by area"), use_container_width=True)

st.divider()
st.subheader("Response Time Analysis")
response_df = pd.DataFrame({"Area": list(RESPONSE.keys()), "Average response (min)": list(RESPONSE.values())})
col1, col2 = st.columns([2, 1])
with col1:
    st.plotly_chart(px.line(response_df, x="Area", y="Average response (min)",
                            markers=True, title="Average response time by area"),
                    use_container_width=True)
with col2:
    avg_response = 13.74
    st.metric("Approx. overall average", f"{avg_response:.2f} min")
    st.metric("Project delay threshold", "8 min")
    st.progress(min(avg_response / 20, 1.0), text="Average response compared with 20-minute scale")

st.divider()
st.subheader("Fleet Details")
area_filter = st.selectbox("Filter by area", ["All"] + AREAS)
shown = fleet if area_filter == "All" else fleet[fleet["Area"] == area_filter]
st.dataframe(shown, use_container_width=True, hide_index=True)

st.divider()
st.subheader("Emergency Alert Panel")
st.dataframe(pd.DataFrame(ALERTS), use_container_width=True, hide_index=True)

st.divider()
st.subheader("Dispatch Center")
dispatch_col1, dispatch_col2 = st.columns(2)
with dispatch_col1:
    emergency_area = st.selectbox("Emergency location", AREAS, key="emergency_area")
with dispatch_col2:
    ambulance_ids = fleet.loc[fleet["Status"] == "Available", "Ambulance ID"].tolist()
    selected_ambulance = st.selectbox("Available ambulance", ambulance_ids if ambulance_ids else ["No ambulance available"])

if st.button("Dispatch Ambulance", type="primary", disabled=not ambulance_ids):
    idx = st.session_state.fleet.index[
        st.session_state.fleet["Ambulance ID"] == selected_ambulance
    ][0]
    st.session_state.fleet.loc[idx, "Status"] = "On Call"
    st.session_state.dispatch = (selected_ambulance, emergency_area.upper())
    try:
        subprocess.run(
            ["python3", "ambulance_map.py", selected_ambulance, emergency_area.upper()],
            check=True, capture_output=True, text=True
        )
        st.success(f"{selected_ambulance} dispatched to {emergency_area}. Simulated route updated.")
    except Exception as exc:
        st.warning(f"Dispatch status updated, but map generation failed: {exc}")
    st.rerun()

if st.button("Reset Demo Fleet"):
    st.session_state.fleet = pd.DataFrame(FLEET_INITIAL, columns=["Ambulance ID", "Area", "Status"])
    st.session_state.dispatch = None
    st.rerun()

st.divider()
st.subheader("Ambulance Tracking Map")
if not os.path.exists("ambulance_map.html"):
    subprocess.run(["python3", "ambulance_map.py"], check=False)
if os.path.exists("ambulance_map.html"):
    with open("ambulance_map.html", "r", encoding="utf-8") as f:
        components.html(f.read(), height=520, scrolling=True)

st.caption("Disclaimer: This is a simulated academic prototype. It is not connected to emergency services.")
