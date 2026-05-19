from __future__ import annotations

import subprocess
import sys

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.config import PROCESSED_DIR
from src.dashboard_data import filtered, load_dashboard_data

st.set_page_config(page_title="Investment Data Health", page_icon="📊", layout="wide")
px.defaults.template = "plotly_white"


def chart(fig):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="white",
        plot_bgcolor="white",
        font_color="#172033",
        title_font_color="#172033",
        margin=dict(l=20, r=20, t=60, b=30),
    )
    return fig

CSS = """
<style>
:root { --navy:#101827; --ink:#172033; --muted:#64748b; --line:#d8dee9; --green:#159947; --amber:#d99400; --red:#c6362f; }
.stApp { background:#f6f8fb; color:var(--ink); }
[data-testid="stSidebar"] { background:#101827; }
[data-testid="stSidebar"] * { color:#f8fafc !important; }
.block-container { padding-top:1.6rem; max-width:1420px; }
h1,h2,h3 { letter-spacing:0 !important; }
.hero { background:linear-gradient(135deg,#101827 0%,#1d3557 62%,#2f4858 100%); color:white; padding:24px 28px; border-radius:8px; margin-bottom:18px; }
.hero p { color:#cbd5e1; margin:8px 0 0 0; }
.metric-card { background:white; border:1px solid var(--line); border-radius:8px; padding:16px 16px 13px; min-height:112px; box-shadow:0 12px 26px rgba(16,24,39,.06); overflow-wrap:anywhere; }
.metric-label { color:var(--muted); font-size:12px; text-transform:uppercase; font-weight:700; letter-spacing:.04em; }
.metric-value { font-size:clamp(21px, 2.1vw, 28px); font-weight:800; margin-top:7px; color:var(--ink); line-height:1.18; }
.metric-note { color:var(--muted); font-size:13px; margin-top:5px; }
.badge { display:inline-block; padding:4px 8px; border-radius:999px; color:white; font-weight:700; font-size:12px; }
.Green { background:var(--green); } .Amber { background:var(--amber); } .Red { background:var(--red); }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def ensure_outputs() -> None:
    if not (PROCESSED_DIR / "data_quality_results.csv").exists():
        subprocess.run([sys.executable, "src/generate_synthetic_data.py"], check=True)
        subprocess.run([sys.executable, "src/load_database.py"], check=True)
        subprocess.run([sys.executable, "src/quality_checks.py"], check=True)


def card(label: str, value: str, note: str) -> None:
    st.markdown(f"<div class='metric-card'><div class='metric-label'>{label}</div><div class='metric-value'>{value}</div><div class='metric-note'>{note}</div></div>", unsafe_allow_html=True)


def rag_color(status: str) -> str:
    return {"Green": "#159947", "Amber": "#d99400", "Red": "#c6362f"}.get(status, "#64748b")


ensure_outputs()
raw = load_dashboard_data()

st.sidebar.title("Investment Data Health")
page = st.sidebar.radio("View", ["Executive Overview", "Domain Health", "Exception Backlog", "Reconciliation Monitor", "Data Lineage and Ownership", "Control Run History"])
regions = st.sidebar.multiselect("Region", sorted(raw["quality"]["region"].unique()), default=sorted(raw["quality"]["region"].unique()))
domains = st.sidebar.multiselect("Domain", sorted(raw["quality"]["domain"].unique()), default=sorted(raw["quality"]["domain"].unique()))
owners = st.sidebar.multiselect("Owner", sorted(raw["quality"]["owner"].unique()))
data = filtered(raw, regions, domains, owners)
quality, exceptions, kpi, recon = data["quality"], data["exceptions"], data["kpi"], data["recon"]

st.markdown("<div class='hero'><h1>Investment Data Health Dashboard</h1><p>Operational control room for completeness, freshness, validity, reconciliation, ownership, and exception SLA risk.</p></div>", unsafe_allow_html=True)

if page == "Executive Overview":
    health = 100 - (quality["records_failed"].sum() / max(quality["records_checked"].sum(), 1) * 100)
    open_ex = exceptions[exceptions["status"].ne("Resolved")]
    breaches = open_ex[open_ex["age_days"].gt(open_ex["sla_days"])]
    worst = quality.groupby("domain")["failure_rate"].mean().sort_values(ascending=False).index[0]
    cols = st.columns(3)
    with cols[0]: card("Overall Health", f"{health:.1f}%", "Weighted by failed records")
    with cols[1]: card("Records Checked", f"{quality['records_checked'].sum():,.0f}", "Across active filters")
    with cols[2]: card("Open Exceptions", f"{len(open_ex):,.0f}", "Resolved items excluded")
    cols = st.columns(3)
    with cols[0]: card("SLA Breaches", f"{len(breaches):,.0f}", "Open and over SLA")
    with cols[1]: card("Worst Domain", worst, "Highest failure rate")
    with cols[2]: card("Latest Refresh", quality["run_timestamp"].max().strftime("%d %b %Y %H:%M"), "Control run timestamp")

    c1, c2 = st.columns([1.35, .85])
    heat = quality.pivot_table(index="domain", columns="region", values="failure_rate", aggfunc="mean").fillna(0)
    fig = px.imshow(heat, text_auto=".1f", color_continuous_scale=["#159947", "#d99400", "#c6362f"], title="Failure Rate Heatmap by Domain and Region")
    c1.plotly_chart(chart(fig), use_container_width=True)
    trend = kpi.groupby("snapshot_date", as_index=False)["quality_score"].mean()
    c2.plotly_chart(chart(px.line(trend, x="snapshot_date", y="quality_score", title="Daily Quality Score Trend", markers=True)), use_container_width=True)
    c3, c4 = st.columns(2)
    c3.plotly_chart(chart(px.pie(open_ex, names="severity", hole=.56, title="Open Exception Severity")), use_container_width=True)
    top_issues = exceptions["issue_type"].value_counts().head(5).reset_index()
    c4.plotly_chart(chart(px.bar(top_issues, x="count", y="issue_type", orientation="h", title="Top Recurring Issue Types")), use_container_width=True)

elif page == "Domain Health":
    selected = st.selectbox("Domain drill-down", sorted(quality["domain"].unique()))
    qd = quality[quality["domain"].eq(selected)]
    cols = st.columns(4)
    for idx, row in qd.sort_values("failure_rate", ascending=False).head(4).reset_index(drop=True).iterrows():
        with cols[idx]:
            card(row["check_name"].split(" - ")[0], f"{100-row['failure_rate']:.1f}%", f"{row['rag_status']} | {row['records_failed']} failures")
    c1, c2 = st.columns([1, 1])
    c1.plotly_chart(chart(px.bar(qd, x=100 - qd["failure_rate"], y="check_name", color="rag_status", orientation="h", color_discrete_map={"Green": "#159947", "Amber": "#d99400", "Red": "#c6362f"}, title=f"{selected} KPI Pass Rates")), use_container_width=True)
    c2.plotly_chart(chart(px.bar(qd.groupby("region", as_index=False)["failure_rate"].mean(), x="region", y="failure_rate", title="Region Failure Rate")), use_container_width=True)
    table = qd.sort_values(["rag_status", "failure_rate"], ascending=[False, False])[["check_name", "severity", "rag_status", "records_checked", "records_failed", "failure_rate", "owner", "region"]]
    st.dataframe(table, use_container_width=True, hide_index=True)

elif page == "Exception Backlog":
    open_ex = exceptions[exceptions["status"].ne("Resolved")].copy()
    open_ex["sla_breached"] = open_ex["age_days"].gt(open_ex["sla_days"])
    cols = st.columns(4)
    for label, frame, note in [("Open", open_ex, "Needs owner action"), ("In Progress", exceptions[exceptions["status"].eq("In Progress")], "Currently worked"), ("Resolved", exceptions[exceptions["status"].eq("Resolved")], "Closed controls"), ("Breached", open_ex[open_ex["sla_breached"]], "Over SLA")]:
        with cols.pop(0): card(label, f"{len(frame):,}", note)
    open_ex["age_bucket"] = pd.cut(open_ex["age_days"], bins=[0, 5, 10, 20, 45], labels=["0-5", "6-10", "11-20", "21+"])
    c1, c2 = st.columns(2)
    c1.plotly_chart(chart(px.histogram(open_ex, x="age_bucket", color="severity", title="Exception Aging by Severity")), use_container_width=True)
    c2.plotly_chart(chart(px.bar(open_ex.groupby("owner", as_index=False).size(), x="size", y="owner", orientation="h", title="Owner Workload")), use_container_width=True)
    st.dataframe(open_ex.sort_values(["sla_breached", "age_days"], ascending=False)[["exception_id", "domain", "issue_type", "severity", "owner", "region", "age_days", "sla_days", "root_cause", "recommended_action"]], use_container_width=True, hide_index=True)

elif page == "Reconciliation Monitor":
    recon["break_pct"] = recon["break_amount"] / recon["market_value"].abs().clip(lower=1) * 100
    c1, c2, c3 = st.columns(3)
    with c1: card("Break Rate", f"{recon['breach'].mean()*100:.1f}%", "Position-to-price tolerance")
    with c2: card("Break Amount", f"${recon['break_amount'].sum()/1_000_000:.1f}M", "Absolute exposure")
    with c3: card("Impacted Positions", f"{recon['breach'].sum():,.0f}", "Above 8% tolerance")
    c4, c5 = st.columns([1, 1])
    c4.plotly_chart(chart(px.scatter(recon.sample(min(600, len(recon))), x="market_value", y="break_amount", color="breach", hover_data=["security_id", "portfolio_id"], title="Tolerance Breach Scatter")), use_container_width=True)
    top = recon.groupby("security_id", as_index=False)["break_amount"].sum().sort_values("break_amount", ascending=False).head(12)
    c5.plotly_chart(chart(px.bar(top, x="break_amount", y="security_id", orientation="h", title="Top Securities by Break Amount")), use_container_width=True)
    st.dataframe(recon.sort_values("break_amount", ascending=False).head(50), use_container_width=True, hide_index=True)

elif page == "Data Lineage and Ownership":
    st.subheader("Lineage")
    fig = go.Figure()
    fig.add_trace(go.Sankey(node=dict(label=["Source Systems", "Raw CSV Extracts", "SQLite Staging", "Python Quality Engine", "KPI Snapshots", "Exception Backlog", "Streamlit Dashboard"], pad=20, thickness=18), link=dict(source=[0,1,2,3,3,4,5], target=[1,2,3,4,5,6,6], value=[6,6,6,4,2,4,2])))
    fig.update_layout(height=430)
    st.plotly_chart(chart(fig), use_container_width=True)
    ownership = quality.groupby(["domain", "owner"], as_index=False).agg(controls=("check_name", "nunique"), avg_failure_rate=("failure_rate", "mean"), records_checked=("records_checked", "sum"))
    st.dataframe(ownership, use_container_width=True, hide_index=True)

else:
    st.subheader("Control Run History")
    st.plotly_chart(chart(px.bar(quality, x="check_name", y="records_failed", color="rag_status", facet_col="region", color_discrete_map={"Green": "#159947", "Amber": "#d99400", "Red": "#c6362f"}, title="Latest Control Failures by Region")), use_container_width=True)
    st.dataframe(quality.sort_values("failure_rate", ascending=False), use_container_width=True, hide_index=True)
