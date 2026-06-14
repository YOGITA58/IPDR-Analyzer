from sklearn.ensemble import IsolationForest
import networkx as nx
from pyvis.network import Network
import streamlit.components.v1 as components
import folium
from streamlit_folium import st_folium
import streamlit as st
import pandas as pd
import plotly.express as px
from report_generator import generate_report

# Page Configuration
st.set_page_config(page_title="IPDR Analyzer", layout="wide")

# Title
st.title("📊 IPDR Analytics Dashboard")

# Read Data
df = pd.read_csv("data/ipdr.csv")

# Convert start_time to datetime
df["start_time"] = pd.to_datetime(df["start_time"])

# Sidebar Filter
st.sidebar.header("Filters")

contacts = ["All"] + sorted(list(df["receiver"].unique()))

selected_contact = st.sidebar.selectbox(
    "Select Contact",
    contacts
)

# Apply Filter
if selected_contact != "All":
    filtered_df = df[df["receiver"] == selected_contact]
else:
    filtered_df = df
suspicious_calls = pd.DataFrame()

# Show Data
st.subheader("📄 IPDR Records")
st.dataframe(filtered_df, use_container_width=True)

# Metrics
st.subheader("📌 Summary")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Records", len(filtered_df))
col2.metric("Total Calls", len(filtered_df))
col3.metric("Total Duration", int(filtered_df["duration"].sum()))
col4.metric(
    "Average Duration",
    round(filtered_df["duration"].mean(), 2)
)

# Call Duration Graph
st.subheader("📊 Call Duration by Contact")

fig = px.bar(
    filtered_df,
    x="receiver",
    y="duration",
    title="Call Duration per Contact",
    text="duration"
)

fig.update_layout(
    xaxis_title="Contact",
    yaxis_title="Duration (seconds)"
)

st.plotly_chart(fig, use_container_width=True)

# Daily Activity Trend
st.subheader("📈 Daily Activity Trend")

daily_activity = (
    filtered_df.groupby(
        filtered_df["start_time"].dt.date
    )["duration"]
    .sum()
    .reset_index()
)

fig2 = px.line(
    daily_activity,
    x="start_time",
    y="duration",
    markers=True,
    title="Daily Call Duration"
)

fig2.update_layout(
    xaxis_title="Date",
    yaxis_title="Total Duration (seconds)"
)



# Top Contacts
st.subheader("🏆 Top Contacts")
st.plotly_chart(fig2, use_container_width=True)

top_contacts = (
    filtered_df.groupby("receiver")["duration"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)
# -----------------------------
# Peak Calling Hours
# -----------------------------
st.subheader("⏰ Peak Calling Hours")

filtered_df["hour"] = filtered_df["start_time"].dt.hour

hourly_calls = (
    filtered_df.groupby("hour")
    .size()
    .reset_index(name="calls")
)

fig3 = px.bar(
    hourly_calls,
    x="hour",
    y="calls",
    title="Calls by Hour of Day",
    text="calls"
)

st.plotly_chart(fig3, use_container_width=True)
# -----------------------------
# -----------------------------
# AI Anomaly Detection
# -----------------------------
st.subheader("🚨 Suspicious Call Detection")

anomaly_df = filtered_df.copy()

suspicious_calls = pd.DataFrame()

if len(anomaly_df) >= 3:

    model = IsolationForest(
        contamination=0.2,
        random_state=42
    )

    anomaly_df["anomaly"] = model.fit_predict(
        anomaly_df[["duration"]]
    )

    suspicious_calls = anomaly_df[
        anomaly_df["anomaly"] == -1
    ]

    st.metric(
        "Suspicious Calls Found",
        len(suspicious_calls)
    )

    st.dataframe(
        suspicious_calls,
        use_container_width=True
    )

else:
    st.info(
        "Need at least 3 records for anomaly detection."
    )
# -----------------------------
# Risk Assessment
# -----------------------------
st.subheader("⚠️ Risk Assessment")

risk_score = min(len(suspicious_calls) * 20, 100)

if risk_score < 30:
    risk_level = "Low"
elif risk_score < 70:
    risk_level = "Medium"
else:
    risk_level = "High"

col1, col2 = st.columns(2)

col1.metric(
    "Risk Score",
    f"{risk_score}/100"
)

col2.metric(
    "Risk Level",
    risk_level
)
# Location Map
st.subheader("🗺️ Location Tracking Map")

if not filtered_df.empty:

    center_lat = filtered_df["latitude"].mean()
    center_lon = filtered_df["longitude"].mean()

    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=12
    )

    for _, row in filtered_df.iterrows():

        popup_text = (
            f"Caller: {row['caller']}<br>"
            f"Receiver: {row['receiver']}<br>"
            f"Duration: {row['duration']} sec"
        )

        folium.Marker(
            location=[row["latitude"], row["longitude"]],
            popup=popup_text
        ).add_to(m)

    st_folium(m, width=1000, height=500)

else:
    st.warning("No location data available.")
st.dataframe(top_contacts, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("### 🔐 IPDR Analytics Dashboard")
st.markdown("Built using Streamlit, Pandas and Plotly")
st.subheader("🔗 Communication Network")

G = nx.Graph()

for _, row in filtered_df.iterrows():
    G.add_edge(
        row["caller"],
        row["receiver"]
    )

net = Network(
    height="500px",
    width="100%",
    bgcolor="#ffffff",
    font_color="black"
)

net.from_nx(G)

net.save_graph("graphs/network.html")

with open("graphs/network.html", "r", encoding="utf-8") as f:
    html = f.read()

components.html(html, height=550)
st.subheader("📄 Investigation Report")

if st.button("Generate PDF Report"):

    total_calls = len(filtered_df)

    total_duration = int(
        filtered_df["duration"].sum()
    )

    suspicious_count = len(suspicious_calls)

    if suspicious_count == 0:
        risk_level = "Low"
    elif suspicious_count <= 2:
        risk_level = "Medium"
    else:
        risk_level = "High"

    generate_report(
        total_calls,
        total_duration,
        suspicious_count,
        risk_level
    )

    st.success(
        "PDF Report Generated Successfully!"
    )
    with open("IPDR_Report.pdf", "rb") as pdf_file:

         st.download_button(
              label="⬇️ Download Report",
        data=pdf_file,
        file_name="IPDR_Report.pdf",
        mime="application/pdf"
    )

    