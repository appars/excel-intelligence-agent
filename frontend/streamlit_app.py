import json
import os
from typing import Any

import pandas as pd
import plotly.io as pio
import requests
import streamlit as st


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")


st.set_page_config(page_title="Excel Intelligence Agent", page_icon="EI", layout="wide")
st.title("Excel Intelligence Agent")
st.caption("Multi-agent analytics for spreadsheets, dashboards, and executive reporting.")


def api_url(path: str) -> str:
    return f"{API_BASE_URL}{path}"


def upload_file(file) -> dict[str, Any]:
    response = requests.post(api_url("/datasets"), files={"file": (file.name, file.getvalue())}, timeout=120)
    response.raise_for_status()
    return response.json()


def run_analysis(dataset_id: str, objective: str) -> dict[str, Any]:
    response = requests.post(
        api_url(f"/datasets/{dataset_id}/analyze"),
        json={"objective": objective},
        timeout=240,
    )
    response.raise_for_status()
    return response.json()


def create_export(analysis_id: str, fmt: str) -> dict[str, Any]:
    response = requests.post(api_url(f"/analyses/{analysis_id}/exports/{fmt}"), timeout=120)
    response.raise_for_status()
    return response.json()


with st.sidebar:
    st.header("Workbook")
    uploaded = st.file_uploader("Upload XLSX, XLS, or CSV", type=["xlsx", "xls", "csv"])
    objective = st.text_area(
        "Business question",
        value="Find executive insights, KPIs, trends, anomalies, forecasts, and dashboard opportunities.",
        height=110,
    )
    run_button = st.button("Analyze", type="primary", use_container_width=True, disabled=uploaded is None)

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if run_button and uploaded:
    try:
        with st.spinner("Uploading workbook..."):
            dataset = upload_file(uploaded)
        with st.spinner("Running planner, analysis, visualization, reporting, and reflection agents..."):
            st.session_state.analysis = run_analysis(dataset["id"], objective)
        st.success("Analysis complete.")
    except requests.HTTPError as exc:
        detail = exc.response.text if exc.response is not None else str(exc)
        st.error(f"Request failed: {detail}")
    except requests.RequestException as exc:
        st.error(f"Could not reach API at {API_BASE_URL}: {exc}")

analysis = st.session_state.analysis
if not analysis:
    st.info("Upload a workbook to generate KPIs, profiles, forecasts, anomaly checks, dashboards, and exports.")
    st.stop()

kpi_cols = st.columns(min(4, max(1, len(analysis["kpis"]))))
for idx, kpi in enumerate(analysis["kpis"]):
    with kpi_cols[idx % len(kpi_cols)]:
        st.metric(kpi["label"], kpi["value"], kpi.get("change"))

summary_tab, dashboard_tab, profile_tab, anomalies_tab, exports_tab, trace_tab = st.tabs(
    ["Summary", "Dashboard", "Profiles", "Anomalies", "Exports", "Agent Trace"]
)

with summary_tab:
    st.subheader("Executive Summary")
    st.write(analysis["executive_summary"])
    st.subheader("Recommendations")
    for recommendation in analysis["recommendations"]:
        st.write(f"- {recommendation}")

with dashboard_tab:
    if not analysis["charts"]:
        st.warning("No dashboard charts could be generated from the uploaded workbook.")
    for chart in analysis["charts"]:
        fig = pio.from_json(chart["figure"])
        st.plotly_chart(fig, use_container_width=True)

with profile_tab:
    profile_rows = []
    for profile in analysis["profiles"]:
        profile_rows.append(
            {
                "sheet": profile["name"],
                "rows": profile["rows"],
                "columns": profile["columns"],
                "missing_values": sum(profile["missing_values"].values()),
                "numeric_columns": len(profile["numeric_summary"]),
                "categorical_columns": len(profile["categorical_summary"]),
            }
        )
    st.dataframe(pd.DataFrame(profile_rows), use_container_width=True)
    with st.expander("Raw profile JSON"):
        st.json(analysis["profiles"])

with anomalies_tab:
    rows = [
        {"sheet": sheet, **item}
        for sheet, items in analysis["anomalies"].items()
        for item in items
    ]
    if rows:
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
    else:
        st.success("No statistical anomaly candidates were detected.")

with exports_tab:
    st.write("Create downloadable executive artifacts.")
    for fmt in ["pdf", "pptx", "xlsx"]:
        if st.button(f"Generate {fmt.upper()}", key=f"export-{fmt}"):
            try:
                export = create_export(analysis["analysis_id"], fmt)
                href = f"{API_BASE_URL.removesuffix('/api/v1')}{export['download_url']}"
                st.link_button(f"Download {fmt.upper()}", href)
            except requests.RequestException as exc:
                st.error(f"Export failed: {exc}")

with trace_tab:
    for item in analysis["agent_trace"]:
        st.write(f"- {item}")
    with st.expander("Full response JSON"):
        st.code(json.dumps(analysis, indent=2), language="json")
