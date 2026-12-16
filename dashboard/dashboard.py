
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from app.analytics.metrics import get_analytics
from app.database.database import get_all_requests


# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="LLM Gateway | Intelligence Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
AB_RESULTS_PATH = PROJECT_ROOT / "datasets" / "ab_benchmark_results.json"

# Rich ivory / cream palette
CREAM = "#F8F5ED"
CARD = "#FFFDF8"
CARD_ALT = "#F2EBDD"
BROWN = "#45372D"
MUTED = "#897969"
YELLOW = "#E8B832"
YELLOW_LIGHT = "#FFF1C7"
RED = "#C94F3D"
RED_LIGHT = "#FCE9E4"
BORDER = "#E9E0D1"
GREEN = "#527A5B"


# =========================================================
# CUSTOM DESIGN
# =========================================================

st.markdown("""
<style>

/* Main application */
.stApp {
    background: #F8F5ED;
    color: #45372D;
    font-family: 'Inter', 'Segoe UI', sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(248, 245, 237, 0.95);
}

.block-container {
    max-width: 1500px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #F0E9DC;
    border-right: 1px solid #E9E0D1;
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 2rem;
}

[data-testid="stSidebar"] * {
    color: #45372D;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #897969;
}

/* Main headings */
h1, h2, h3 {
    color: #45372D !important;
    font-weight: 750 !important;
    letter-spacing: -0.6px;
}

h1 {
    font-size: 2.15rem !important;
}

h2 {
    font-size: 1.45rem !important;
}

h3 {
    font-size: 1.1rem !important;
}

p, label, .stMarkdown {
    color: #5F5043;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #FFFDF8;
    border: 1px solid #E9E0D1;
    border-radius: 17px;
    padding: 21px 20px;
    box-shadow: 0 5px 18px rgba(76, 55, 32, 0.045);
    min-height: 120px;
}

[data-testid="stMetricLabel"] {
    color: #897969 !important;
    font-size: 0.83rem !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #C94F3D !important;
    font-weight: 800 !important;
    font-size: 1.8rem !important;
}

[data-testid="stMetricDelta"] {
    color: #527A5B !important;
}

/* Buttons */
.stButton > button,
.stDownloadButton > button {
    background: #E8B832;
    color: #45372D;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 9px 18px;
    transition: 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #D9A51F;
    color: #45372D;
    border: none;
}

/* Inputs */
.stTextInput input,
.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    background: #FFFDF8;
    border-radius: 10px;
    border-color: #E9E0D1;
}

.stTextInput input {
    color: #45372D;
}

/* Radio navigation */
[data-testid="stSidebar"] [role="radiogroup"] {
    gap: 9px;
}

[data-testid="stSidebar"] [role="radio"] {
    background: #F8F5ED;
    border: 1px solid #E9E0D1;
    border-radius: 10px;
    padding: 10px 12px;
}

[data-testid="stSidebar"] [role="radio"]:has(input:checked) {
    background: #FFF1C7;
    border: 1px solid #E8B832;
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    color: #897969;
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    color: #C94F3D !important;
    border-bottom-color: #E8B832 !important;
}

/* Tables */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #FFFDF8;
    border: 1px solid #E9E0D1;
    border-radius: 12px;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #FFFDF8;
    border: 1px solid #E9E0D1;
    border-radius: 12px;
}

/* Alerts */
[data-testid="stAlert"] {
    background: #FFF5DE;
    border: 1px solid #E8D6A8;
    border-radius: 12px;
}

/* Dividers */
hr {
    border-color: #E9E0D1;
}

/* Custom title area */
.hero {
    background: linear-gradient(115deg, #FFFDF8 0%, #F4EBD9 100%);
    border: 1px solid #E9E0D1;
    border-radius: 20px;
    padding: 27px 30px;
    margin-bottom: 25px;
    box-shadow: 0 5px 20px rgba(76, 55, 32, 0.04);
}

.hero-title {
    color: #45372D;
    font-size: 27px;
    font-weight: 800;
    letter-spacing: -0.8px;
}

.hero-subtitle {
    color: #897969;
    font-size: 14px;
    margin-top: 7px;
}

.section-label {
    color: #C94F3D;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    margin-bottom: 8px;
}

.info-card {
    background: #FFFDF8;
    border: 1px solid #E9E0D1;
    border-radius: 16px;
    padding: 20px;
    box-shadow: 0 4px 15px rgba(76, 55, 32, 0.035);
}

.info-card-title {
    color: #897969;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
    text-transform: uppercase;
}

.info-card-value {
    color: #C94F3D;
    font-size: 25px;
    font-weight: 800;
    margin-top: 8px;
}

.footer {
    color: #A09280;
    text-align: center;
    font-size: 12px;
    padding-top: 30px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data(ttl=10)
def load_dashboard_data():
    analytics = get_analytics()
    requests = get_all_requests()

    df = pd.DataFrame(requests)

    if not df.empty:
        for column in [
            "estimated_cost",
            "latency_ms",
            "quality_score",
            "total_tokens"
        ]:
            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column], errors="coerce"
                ).fillna(0)

    return analytics, df


def load_ab_results():
    if not AB_RESULTS_PATH.exists():
        return None

    try:
        with open(AB_RESULTS_PATH, "r", encoding="utf-8-sig") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return None


analytics, df = load_dashboard_data()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def money(value):
    return f"${float(value or 0):,.6f}"


def percentage(value):
    return f"{float(value or 0):.1f}%"


def page_header(eyebrow, title, subtitle):
    st.markdown(
        f"""
        <div class="hero">
            <div class="section-label">{eyebrow}</div>
            <div class="hero-title">{title}</div>
            <div class="hero-subtitle">{subtitle}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def section_title(title, description=None):
    st.markdown(f"### {title}")
    if description:
        st.caption(description)


def empty_state(message):
    st.info(message)


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:
    st.markdown(
        """
        <div style="padding: 5px 5px 22px 5px;">
            <div style="font-size:12px; font-weight:800;
                        color:#C94F3D; letter-spacing:2px;">
                ⚡ INTELLIGENCE
            </div>
            <div style="font-size:23px; font-weight:850;
                        color:#45372D; margin-top:5px;">
                LLM Gateway
            </div>
            <div style="font-size:12px; color:#897969;
                        margin-top:4px;">
                Model routing & cost observability
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("---")

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Cost Intelligence",
            "Routing Analytics",
            "Request Explorer",
            "A/B Model Comparison"
        ],
        label_visibility="visible"
    )

    st.markdown("---")

    st.markdown(
        """
        <div style="background:#FFFDF8; padding:15px;
                    border-radius:12px; border:1px solid #E9E0D1;">
            <div style="font-size:11px; color:#897969;
                        font-weight:700;">SYSTEM STATUS</div>
            <div style="color:#527A5B; font-weight:800;
                        margin-top:7px;">● Dashboard active</div>
            <div style="font-size:11px; color:#897969;
                        margin-top:5px;">Local analytics database</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("↻ Refresh dashboard", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


# =========================================================
# PAGE 1: OVERVIEW
# =========================================================

if page == "Overview":

    page_header(
        "SYSTEM OVERVIEW",
        "Your AI Gateway at a glance.",
        "Monitor model performance, intelligent routing, and cost efficiency."
    )

    total_requests = analytics.get("total_requests", 0)
    total_cost = analytics.get("total_estimated_cost", 0)
    baseline = analytics.get("large_model_baseline_cost", 0)
    savings = analytics.get("estimated_savings", 0)
    quality = analytics.get("average_quality_score", 0)
    latency = analytics.get("average_latency_ms", 0)

    savings_rate = (
        (savings / baseline) * 100 if baseline > 0 else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("TOTAL REQUESTS", f"{total_requests:,}")
    c2.metric("TOTAL ESTIMATED COST", money(total_cost))
    c3.metric("ESTIMATED SAVINGS", percentage(savings_rate))
    c4.metric("AVERAGE QUALITY", f"{quality:.1f}/100")

    st.markdown("")

    left, right = st.columns([1.35, 1])

    with left:
        section_title(
            "Model distribution",
            "Which models are handling your requests?"
        )

        model_usage = analytics.get("model_usage", {})

        if model_usage:
            model_df = pd.DataFrame(
                list(model_usage.items()),
                columns=["Model", "Requests"]
            )
            st.bar_chart(
                model_df.set_index("Model"),
                color=YELLOW
            )
        else:
            empty_state("Model usage will appear once requests are logged.")

    with right:
        section_title("Prompt complexity", "Request distribution by complexity")

        if not df.empty and "complexity" in df.columns:
            complexity_df = (
                df["complexity"]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Complexity")
                .to_frame("Requests")
            )
            st.bar_chart(complexity_df, color=RED)
        else:
            empty_state("No complexity data available yet.")

    st.markdown("---")

    section_title("Recent activity", "Latest model gateway requests")

    if not df.empty:
        display_columns = [
            "request_id",
            "complexity",
            "initial_model",
            "final_model",
            "estimated_cost",
            "quality_score",
            "created_at"
        ]

        available = [c for c in display_columns if c in df.columns]

        st.dataframe(
            df[available].tail(10).iloc[::-1],
            use_container_width=True,
            hide_index=True
        )
    else:
        empty_state("No requests recorded yet. Start by calling the API.")


# =========================================================
# PAGE 2: COST INTELLIGENCE
# =========================================================

elif page == "Cost Intelligence":

    page_header(
        "FINANCIAL OBSERVABILITY",
        "Understand every dollar.",
        "Track estimated inference costs and compare intelligent routing with a large-model-only baseline."
    )

    total_cost = analytics.get("total_estimated_cost", 0)
    baseline = analytics.get("large_model_baseline_cost", 0)
    savings = analytics.get("estimated_savings", 0)

    savings_rate = savings / baseline * 100 if baseline > 0 else 0

    c1, c2, c3 = st.columns(3)

    c1.metric("ACTUAL ESTIMATED COST", money(total_cost))
    c2.metric("LARGE MODEL BASELINE", money(baseline))
    c3.metric("ESTIMATED COST SAVED", money(savings), percentage(savings_rate))

    st.markdown("---")

    section_title(
        "Cost comparison",
        "Intelligent routing versus sending every request to the large model."
    )

    cost_comparison = pd.DataFrame({
        "Strategy": ["Intelligent Routing", "Large Model Only"],
        "Estimated Cost": [total_cost, baseline]
    })

    st.bar_chart(
        cost_comparison.set_index("Strategy"),
        color=YELLOW
    )

    if not df.empty and {"final_model", "estimated_cost"}.issubset(df.columns):
        st.markdown("---")
        section_title("Cost by model", "Estimated cost accumulated by final model.")

        model_cost = (
            df.groupby("final_model")["estimated_cost"]
            .sum()
            .sort_values(ascending=False)
            .to_frame("Estimated Cost")
        )

        st.bar_chart(model_cost, color=RED)

        st.dataframe(
            model_cost.reset_index(),
            use_container_width=True,
            hide_index=True
        )
    else:
        empty_state("Model cost breakdown will appear after requests are logged.")

    st.caption(
        "Note: Costs are illustrative estimates based on the project's configured mock-model pricing."
    )


# =========================================================
# PAGE 3: ROUTING ANALYTICS
# =========================================================

elif page == "Routing Analytics":

    page_header(
        "ROUTING PERFORMANCE",
        "See how your router thinks.",
        "Explore complexity classification, model selection, fallback behavior, and latency."
    )

    fallback_requests = analytics.get("fallback_requests", 0)
    latency = analytics.get("average_latency_ms", 0)

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL REQUESTS", f"{analytics.get('total_requests', 0):,}")
    c2.metric("FALLBACK REQUESTS", f"{fallback_requests:,}")
    c3.metric("AVERAGE LATENCY", f"{latency:.2f} ms")

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        section_title("Complexity distribution")

        if not df.empty and "complexity" in df.columns:
            complexity_counts = (
                df["complexity"]
                .fillna("Unknown")
                .value_counts()
                .to_frame("Requests")
            )
            st.bar_chart(complexity_counts, color=YELLOW)
        else:
            empty_state("No complexity data available.")

    with right:
        section_title("Final model selection")

        if not df.empty and "final_model" in df.columns:
            model_counts = (
                df["final_model"]
                .fillna("Unknown")
                .value_counts()
                .to_frame("Requests")
            )
            st.bar_chart(model_counts, color=RED)
        else:
            empty_state("No model selection data available.")

    st.markdown("---")

    section_title("Fallback analysis")

    if not df.empty and "fallback_used" in df.columns:
        fallback_counts = (
            df["fallback_used"]
            .astype(str)
            .value_counts()
            .rename_axis("Fallback Used")
            .to_frame("Requests")
        )
        st.bar_chart(fallback_counts, color=YELLOW)
    else:
        empty_state("Fallback information will appear after requests are logged.")

    if not df.empty and "latency_ms" in df.columns:
        section_title("Request latency distribution")
        st.bar_chart(
            df["latency_ms"].reset_index(drop=True).rename("Latency (ms)"),
            color=RED
        )

    st.caption(
        "Mock provider latency may be close to zero because responses are generated locally."
    )


# =========================================================
# PAGE 4: REQUEST EXPLORER
# =========================================================

elif page == "Request Explorer":

    page_header(
        "REQUEST INSPECTION",
        "Every request tells a story.",
        "Search, filter, and inspect the complete request history."
    )

    if df.empty:
        empty_state("No request records are available yet.")

    else:
        search = st.text_input(
            "Search prompts, request IDs, or models",
            placeholder="Search here..."
        )

        filtered = df.copy()

        if search:
            searchable_columns = [
                c for c in [
                    "prompt",
                    "request_id",
                    "initial_model",
                    "final_model"
                ] if c in filtered.columns
            ]

            mask = pd.Series(False, index=filtered.index)

            for column in searchable_columns:
                mask |= (
                    filtered[column]
                    .fillna("")
                    .astype(str)
                    .str.contains(search, case=False, na=False)
                )

            filtered = filtered[mask]

        filter_col1, filter_col2 = st.columns(2)

        if "complexity" in filtered.columns:
            complexities = sorted(
                filtered["complexity"].dropna().unique().tolist()
            )
            selected_complexity = filter_col1.selectbox(
                "Filter by complexity",
                ["All"] + complexities
            )

            if selected_complexity != "All":
                filtered = filtered[
                    filtered["complexity"] == selected_complexity
                ]

        if "final_model" in filtered.columns:
            models = sorted(
                filtered["final_model"].dropna().unique().tolist()
            )
            selected_model = filter_col2.selectbox(
                "Filter by final model",
                ["All"] + models
            )

            if selected_model != "All":
                filtered = filtered[
                    filtered["final_model"] == selected_model
                ]

        st.markdown("")
        st.metric("MATCHING REQUESTS", f"{len(filtered):,}")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        csv = filtered.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download filtered requests (CSV)",
            data=csv,
            file_name="llm_gateway_requests.csv",
            mime="text/csv"
        )

        if not filtered.empty and "prompt" in filtered.columns:
            st.markdown("---")
            section_title("Inspect a prompt")

            prompt_options = filtered.index.tolist()

            selected_index = st.selectbox(
                "Select a request",
                prompt_options,
                format_func=lambda x: str(
                    filtered.loc[x, "request_id"]
                    if "request_id" in filtered.columns
                    else x
                )
            )

            selected_request = filtered.loc[selected_index]

            with st.expander("View request details", expanded=True):
                st.markdown("**Prompt**")
                st.write(selected_request.get("prompt", ""))

                st.markdown("**Routing details**")
                st.write({
                    "Complexity": selected_request.get("complexity"),
                    "Initial model": selected_request.get("initial_model"),
                    "Final model": selected_request.get("final_model"),
                    "Fallback used": selected_request.get("fallback_used"),
                    "Quality score": selected_request.get("quality_score")
                })


# =========================================================
# PAGE 5: A/B MODEL COMPARISON
# =========================================================

elif page == "A/B Model Comparison":

    page_header(
        "MODEL EVALUATION LAB",
        "Three models. One benchmark.",
        "Compare quality, pass rate, estimated cost, and latency across the same 200 prompts."
    )

    ab_results = load_ab_results()

    if ab_results is None:
        st.warning(
            "A/B benchmark results were not found. Run the benchmark first."
        )

        st.code(
            "python -m app.evaluation.ab_benchmark",
            language="powershell"
        )

    else:
        comparison = ab_results.get("comparison", {})
        detailed_results = ab_results.get("detailed_results", [])

        if not comparison:
            st.warning("The benchmark file does not contain comparison metrics.")

        else:
            models = list(comparison.keys())

            st.markdown(
                f"""
                <div class="info-card">
                    <div class="info-card-title">BENCHMARK DATASET</div>
                    <div class="info-card-value">
                        {ab_results.get('total_dataset_prompts', 0)} prompts
                    </div>
                    <div style="color:#897969; font-size:13px; margin-top:5px;">
                        {len(models)} models · {len(detailed_results)} total evaluations
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown("")
            section_title("Model scorecards")

            columns = st.columns(len(models))

            for column, model in zip(columns, models):
                result = comparison[model]

                with column:
                    st.markdown(
                        f"""
                        <div class="info-card">
                            <div class="info-card-title">
                                {model}
                            </div>
                            <div class="info-card-value">
                                {result.get('average_quality', 0):.1f}
                            </div>
                            <div style="color:#897969;font-size:12px;">
                                Average quality
                            </div>
                            <hr style="border-color:#E9E0D1;">
                            <div style="color:#C94F3D;font-size:19px;
                                        font-weight:800;">
                                {result.get('pass_rate_percentage', 0):.1f}%
                            </div>
                            <div style="color:#897969;font-size:12px;">
                                Pass rate
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            st.markdown("---")
            section_title("Performance comparison")

            quality_data = pd.DataFrame({
                "Model": models,
                "Average Quality": [
                    comparison[m].get("average_quality", 0)
                    for m in models
                ]
            }).set_index("Model")

            pass_data = pd.DataFrame({
                "Model": models,
                "Pass Rate (%)": [
                    comparison[m].get("pass_rate_percentage", 0)
                    for m in models
                ]
            }).set_index("Model")

            cost_data = pd.DataFrame({
                "Model": models,
                "Estimated Total Cost": [
                    comparison[m].get("estimated_total_cost", 0)
                    for m in models
                ]
            }).set_index("Model")

            latency_data = pd.DataFrame({
                "Model": models,
                "Average Latency (ms)": [
                    comparison[m].get("average_latency_ms", 0)
                    for m in models
                ]
            }).set_index("Model")

            tab1, tab2, tab3, tab4 = st.tabs([
                "Quality",
                "Pass Rate",
                "Cost",
                "Latency"
            ])

            with tab1:
                st.bar_chart(quality_data, color=YELLOW)

            with tab2:
                st.bar_chart(pass_data, color=RED)

            with tab3:
                st.bar_chart(cost_data, color=YELLOW)

            with tab4:
                st.bar_chart(latency_data, color=RED)

            st.markdown("---")
            section_title("Detailed comparison table")

            comparison_df = pd.DataFrame.from_dict(
                comparison,
                orient="index"
            ).reset_index().rename(columns={"index": "Model"})

            st.dataframe(
                comparison_df,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("---")
            section_title("Individual evaluation results")

            if detailed_results:
                detail_df = pd.DataFrame(detailed_results)

                if "model" in detail_df.columns:
                    selected_ab_model = st.selectbox(
                        "Filter results by model",
                        ["All"] + sorted(
                            detail_df["model"].dropna().unique().tolist()
                        )
                    )

                    if selected_ab_model != "All":
                        detail_df = detail_df[
                            detail_df["model"] == selected_ab_model
                        ]

                st.dataframe(
                    detail_df,
                    use_container_width=True,
                    hide_index=True
                )

                csv = detail_df.to_csv(index=False).encode("utf-8")

                st.download_button(
                    "Download A/B results (CSV)",
                    data=csv,
                    file_name="ab_model_comparison.csv",
                    mime="text/csv"
                )

            st.info(
                "Evaluation note: These results use mock model providers, "
                "illustrative pricing, and a heuristic quality checker. "
                "They are not real-world LLM performance measurements."
            )


# =========================================================
# FOOTER
# =========================================================

st.markdown(
    """
    <div class="footer">
        LLM MODEL ROUTER & COST GATEWAY · BUILT WITH PYTHON + FASTAPI + STREAMLIT
    </div>
    """,
    unsafe_allow_html=True
)
