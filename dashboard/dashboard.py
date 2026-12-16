
import streamlit as st
import pandas as pd

from app.analytics.metrics import get_analytics
from app.database.database import get_all_requests


st.set_page_config(
    page_title="LLM Gateway | Observability",
    page_icon="⚡",
    layout="wide"
)

# ---------- CUSTOM DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #e5e7eb;
}
.block-container {
    padding-top: 2rem;
    max-width: 1500px;
}
[data-testid="stMetric"] {
    background: #151d32;
    border: 1px solid #27334d;
    padding: 20px;
    border-radius: 14px;
}
[data-testid="stMetricLabel"] {
    color: #9ca3af;
}
[data-testid="stMetricValue"] {
    color: #ffffff;
}
section[data-testid="stSidebar"] {
    background: #111a2e;
}
h1, h2, h3 {
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)


# ---------- DATA ----------
analytics = get_analytics()
requests = get_all_requests()

df = pd.DataFrame(requests)

# ---------- SIDEBAR ----------
st.sidebar.title("⚡ LLM Gateway")
st.sidebar.caption("OBSERVABILITY PLATFORM")
st.sidebar.divider()

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Cost Intelligence",
        "Routing Analytics",
        "Request Explorer"
    ]
)

if st.sidebar.button("Refresh Dashboard", use_container_width=True):
    st.rerun()

st.sidebar.divider()
st.sidebar.caption("Environment: Mock Providers")
st.sidebar.caption("Database: SQLite")


# ---------- HEADER ----------
st.title("LLM Gateway")
st.caption("Monitor model routing, cost efficiency and response quality.")

st.divider()


# ---------- OVERVIEW ----------
if page == "Overview":

    st.subheader("Executive Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Total Requests",
        analytics["total_requests"]
    )

    c2.metric(
        "Estimated Cost",
        f"${analytics['total_estimated_cost']:.8f}"
    )

    c3.metric(
        "Estimated Savings",
        f"${analytics['estimated_savings']:.8f}"
    )

    c4.metric(
        "Average Quality",
        f"{analytics['average_quality_score']}/100"
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Model Distribution")

        if not df.empty:
            model_data = df["final_model"].value_counts()
            st.bar_chart(model_data)
        else:
            st.info("No model usage data yet.")

    with right:
        st.subheader("Prompt Complexity")

        if not df.empty:
            complexity_data = df["complexity"].value_counts()
            st.bar_chart(complexity_data)
        else:
            st.info("No complexity data yet.")

    st.divider()

    st.subheader("Recent Requests")

    if not df.empty:
        st.dataframe(
            df.head(10),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No requests recorded.")


# ---------- COST INTELLIGENCE ----------
elif page == "Cost Intelligence":

    st.subheader("Cost Intelligence")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Actual Estimated Cost",
        f"${analytics['total_estimated_cost']:.10f}"
    )

    c2.metric(
        "Large Model Baseline",
        f"${analytics['large_model_baseline_cost']:.10f}"
    )

    c3.metric(
        "Estimated Savings",
        f"${analytics['estimated_savings']:.10f}"
    )

    baseline = analytics["large_model_baseline_cost"]

    if baseline > 0:
        savings = analytics["estimated_savings"] / baseline * 100
        st.progress(savings / 100)
        st.write(f"Estimated cost reduction: **{savings:.2f}%**")

    st.info(
        "Savings are simulated using illustrative mock-model pricing."
    )

    if not df.empty:
        st.subheader("Cost by Model")

        cost_data = df.groupby("final_model")[
            "estimated_cost"
        ].sum()

        st.bar_chart(cost_data)


# ---------- ROUTING ANALYTICS ----------
elif page == "Routing Analytics":

    st.subheader("Routing Analytics")

    if not df.empty:

        left, right = st.columns(2)

        with left:
            st.write("Requests by Model")
            st.bar_chart(df["final_model"].value_counts())

        with right:
            st.write("Requests by Complexity")
            st.bar_chart(df["complexity"].value_counts())

        st.divider()

        st.metric(
            "Fallback Requests",
            analytics["fallback_requests"]
        )

        st.metric(
            "Average Latency",
            f"{analytics['average_latency_ms']} ms"
        )

    else:
        st.info("No routing data available.")


# ---------- REQUEST EXPLORER ----------
elif page == "Request Explorer":

    st.subheader("Request Explorer")

    if not df.empty:

        search = st.text_input(
            "Search prompts or model names"
        )

        if search:
            filtered = df[
                df.astype(str).apply(
                    lambda col: col.str.contains(
                        search,
                        case=False,
                        na=False
                    )
                ).any(axis=1)
            ]
        else:
            filtered = df

        st.write(f"Showing {len(filtered)} requests")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No requests recorded yet.")
