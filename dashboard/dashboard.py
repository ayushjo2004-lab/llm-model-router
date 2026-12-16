
import json
import os
import time
from pathlib import Path

import pandas as pd
import requests
import streamlit as st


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

.stTabs [data-baseweb="tab"] {
    color: #897969;
    font-weight: 650;
}

.stTabs [aria-selected="true"] {
    color: #C94F3D !important;
    border-bottom-color: #E8B832 !important;
}

[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #FFFDF8;
    border: 1px solid #E9E0D1;
    border-radius: 12px;
}

[data-testid="stExpander"] {
    background: #FFFDF8;
    border: 1px solid #E9E0D1;
    border-radius: 12px;
}

[data-testid="stAlert"] {
    background: #FFF5DE;
    border: 1px solid #E8D6A8;
    border-radius: 12px;
}

hr {
    border-color: #E9E0D1;
}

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
# DEMO LOGIN
# =========================================================

API_BASE_URL = os.getenv("API_BASE_URL")

if not API_BASE_URL:
    API_BASE_HOST = os.getenv("API_BASE_HOST")
    API_BASE_URL = (
        f"https://{API_BASE_HOST}"
        if API_BASE_HOST
        else "http://127.0.0.1:8000"
    )

API_BASE_URL = API_BASE_URL.rstrip("/")


def request_backend(method, endpoint, **kwargs):
    """Retry briefly when a free Render service is waking from idle."""
    for attempt in range(2):
        try:
            response = requests.request(
                method,
                f"{API_BASE_URL}{endpoint}",
                timeout=90,
                **kwargs
            )
        except requests.RequestException:
            if attempt == 1:
                raise
        else:
            if response.status_code not in {502, 503, 504} or attempt == 1:
                return response

        time.sleep(3)

    return response

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if not st.session_state.access_token:

    st.markdown("""
        <div style="max-width:550px;margin:65px auto 20px;
                    text-align:center;">
            <div style="color:#C94F3D;font-weight:800;
                        letter-spacing:3px;font-size:13px;">
                ⚡ INTELLIGENCE PLATFORM
            </div>
            <h1 style="color:#45372D;font-size:34px;">
                LLM Gateway
            </h1>
            <p style="color:#897969;">
                Sign in to explore intelligent model routing
                and cost analytics.
            </p>
        </div>
    """, unsafe_allow_html=True)

    _, login_col, _ = st.columns([1, 1.5, 1])

    with login_col:
        with st.form("demo_login"):
            st.subheader("Welcome back")
            username = st.text_input(
                "Username",
                placeholder="Enter demo username"
            )
            password = st.text_input(
                "Password",
                type="password",
                placeholder="Enter demo password"
            )
            submitted = st.form_submit_button(
                "Sign in",
                use_container_width=True
            )

            if submitted:
                try:
                    with st.spinner(
                        "Connecting to the demo API. It may take a moment "
                        "to wake after inactivity..."
                    ):
                        response = request_backend(
                            "POST",
                            "/auth/login",
                            json={
                                "username": username,
                                "password": password
                            }
                        )

                    if response.status_code == 200:
                        st.session_state.access_token = response.json()[
                            "access_token"
                        ]
                        st.rerun()
                    elif response.status_code == 401:
                        st.error("Incorrect username or password.")
                    else:
                        st.error(
                            f"Login failed ({response.status_code}): "
                            f"{response.text}"
                        )
                except requests.RequestException as error:
                    st.error(f"Cannot connect to backend: {error}")

    st.stop()



# =========================================================
# DATA LOADING
# =========================================================

@st.cache_data(ttl=10)
def load_dashboard_data(token):

    headers = {
        "Authorization": f"Bearer {token}"
    }

    analytics_response = request_backend(
        "GET",
        "/analytics/summary",
        headers=headers,
    )
    analytics_response.raise_for_status()

    requests_response = request_backend(
        "GET",
        "/analytics/requests",
        headers=headers,
    )
    requests_response.raise_for_status()

    analytics = analytics_response.json()
    request_data = requests_response.json()
    df = pd.DataFrame(request_data.get("requests", []))

    if not df.empty:
        numeric_columns = [
            "latency_ms",
            "quality_score",
            "total_tokens",
            "prompt_tokens",
            "completion_tokens",
            "estimated_cost"
        ]

        for column in numeric_columns:
            if column in df.columns:
                df[column] = pd.to_numeric(
                    df[column],
                    errors="coerce"
                )

        if "final_model" in df.columns:
            df["provider_type"] = df["final_model"].apply(
                lambda model: (
                    "Mock"
                    if str(model).startswith("mock-")
                    else "Real"
                )
            )

    return analytics, df


def load_ab_results():

    if not AB_RESULTS_PATH.exists():
        return None

    try:
        with open(
            AB_RESULTS_PATH,
            "r",
            encoding="utf-8-sig"
        ) as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError):
        return None


try:
    analytics, df = load_dashboard_data(
        st.session_state.access_token
    )
except requests.HTTPError as error:
    if error.response is not None and error.response.status_code == 401:
        st.session_state.access_token = None
        st.cache_data.clear()
        st.warning("Your session expired. Please sign in again.")
        st.rerun()
    st.error(f"Dashboard API request failed: {error}")
    st.stop()
except requests.RequestException as error:
    st.error(
        f"Cannot connect to the backend at {API_BASE_URL}. "
        f"Check that the API is running. Details: {error}"
    )
    st.stop()



# =========================================================
# HELPER FUNCTIONS
# =========================================================

def money(value):

    if value is None or pd.isna(value):
        return "N/A"

    return f"${float(value):,.6f}"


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
                        margin-top:5px;">Connected API · Authenticated</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button(
        "↻ Refresh dashboard",
        use_container_width=True
    ):
        st.cache_data.clear()
        st.rerun()

    if st.button("Logout", use_container_width=True):
        st.session_state.access_token = None
        st.cache_data.clear()
        st.rerun()


# =========================================================
# PAGE 1: OVERVIEW
# =========================================================

if page == "Overview":

    page_header(
        "SYSTEM OVERVIEW",
        "Your AI Gateway at a glance.",
        "Monitor real model inference, intelligent routing, and cost efficiency."
    )

    total_requests = analytics.get("total_requests", 0)
    real_requests = analytics.get("real_requests", 0)
    mock_requests = analytics.get("mock_requests", 0)
    priced_requests = analytics.get("priced_requests", 0)
    unpriced_requests = analytics.get("unpriced_requests", 0)

    total_cost = analytics.get("total_estimated_cost")
    savings = analytics.get("estimated_savings")
    baseline = analytics.get("large_model_baseline_cost")

    quality = analytics.get("average_quality_score", 0)
    latency = analytics.get("average_latency_ms", 0)

    savings_rate = (
        savings / baseline * 100
        if baseline and baseline > 0
        else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("TOTAL REQUESTS", f"{total_requests:,}")
    c2.metric("REAL MODEL REQUESTS", f"{real_requests:,}")
    c3.metric("MOCK REQUESTS", f"{mock_requests:,}")

    c1, c2, c3 = st.columns(3)

    c1.metric("PRICED REQUESTS", f"{priced_requests:,}")
    c2.metric("UNPRICED REQUESTS", f"{unpriced_requests:,}")
    c3.metric("AVERAGE QUALITY", f"{quality:.1f}/100")

    st.caption(
        f"Mock estimated cost: {money(total_cost)} · "
        f"Mock benchmark savings: {percentage(savings_rate)} · "
        f"Average latency: {latency:,.2f} ms"
    )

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

        section_title(
            "Prompt complexity",
            "Request distribution by complexity"
        )

        if not df.empty and "complexity" in df.columns:

            complexity_df = (
                df["complexity"]
                .fillna("Unknown")
                .value_counts()
                .rename_axis("Complexity")
                .to_frame("Requests")
            )

            st.bar_chart(
                complexity_df,
                color=RED
            )

        else:
            empty_state("No complexity data available yet.")

    st.markdown("---")

    section_title(
        "Recent activity",
        "Latest model gateway requests"
    )

    if not df.empty:

        display_columns = [
            "request_id",
            "provider_type",
            "complexity",
            "initial_model",
            "final_model",
            "total_tokens",
            "estimated_cost",
            "quality_score",
            "created_at"
        ]

        available = [
            column for column in display_columns
            if column in df.columns
        ]

        st.dataframe(
            df[available].head(10),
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
        "Track known inference costs without confusing mock estimates with real provider billing."
    )

    total_cost = analytics.get("total_estimated_cost")
    baseline = analytics.get("large_model_baseline_cost")
    savings = analytics.get("estimated_savings")

    real_requests = analytics.get("real_requests", 0)
    mock_requests = analytics.get("mock_requests", 0)
    unpriced_requests = analytics.get("unpriced_requests", 0)

    savings_rate = (
        savings / baseline * 100
        if baseline and baseline > 0
        else 0
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "MOCK ESTIMATED COST",
        money(total_cost)
    )

    c2.metric(
        "MOCK LARGE MODEL BASELINE",
        money(baseline)
    )

    c3.metric(
        "MOCK ESTIMATED SAVINGS",
        money(savings),
        percentage(savings_rate)
    )

    st.markdown("---")

    section_title(
        "Provider cost coverage",
        "Real provider pricing has not yet been verified."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("REAL REQUESTS", real_requests)
    c2.metric("MOCK REQUESTS", mock_requests)
    c3.metric("UNPRICED REQUESTS", unpriced_requests)

    st.info(
        "Real FreeLLMAPI requests are excluded from the mock savings "
        "comparison. Their actual provider costs are currently unavailable."
    )

    st.markdown("---")

    section_title(
        "Mock routing comparison",
        "Illustrative mock pricing only."
    )

    cost_comparison = pd.DataFrame({
        "Strategy": [
            "Intelligent Routing",
            "Large Model Only"
        ],
        "Estimated Cost": [
            total_cost or 0,
            baseline or 0
        ]
    })

    st.bar_chart(
        cost_comparison.set_index("Strategy"),
        color=YELLOW
    )

    st.caption(
        f"Mock benchmark savings: {percentage(savings_rate)}. "
        "This is not measured real-provider savings."
    )

    st.markdown("---")

    section_title(
        "Priced cost by model",
        "Only requests with known pricing are included."
    )

    if (
        not df.empty
        and {"final_model", "estimated_cost"}.issubset(df.columns)
    ):

        priced_df = df.dropna(
            subset=["estimated_cost"]
        )

        if not priced_df.empty:

            model_cost = (
                priced_df.groupby("final_model")["estimated_cost"]
                .sum()
                .sort_values(ascending=False)
                .to_frame("Estimated Cost")
            )

            st.bar_chart(
                model_cost,
                color=RED
            )

            st.dataframe(
                model_cost.reset_index(),
                use_container_width=True,
                hide_index=True
            )

        else:
            empty_state("No priced requests available.")

    else:
        empty_state("No cost data available.")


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

    c1.metric(
        "TOTAL REQUESTS",
        f"{analytics.get('total_requests', 0):,}"
    )

    c2.metric(
        "FALLBACK REQUESTS",
        f"{fallback_requests:,}"
    )

    c3.metric(
        "AVERAGE LATENCY",
        f"{latency:,.2f} ms"
    )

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

            st.bar_chart(
                complexity_counts,
                color=YELLOW
            )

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

            st.bar_chart(
                model_counts,
                color=RED
            )

        else:
            empty_state("No model selection data available.")

    st.markdown("---")

    section_title(
        "Real vs mock provider usage"
    )

    if not df.empty and "provider_type" in df.columns:

        provider_counts = (
            df["provider_type"]
            .value_counts()
            .to_frame("Requests")
        )

        st.bar_chart(
            provider_counts,
            color=YELLOW
        )

    else:
        empty_state("Provider usage will appear after requests are logged.")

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

        st.bar_chart(
            fallback_counts,
            color=RED
        )

    else:
        empty_state("Fallback information is not available.")

    st.markdown("---")

    section_title(
        "Token consumption",
        "Actual token usage returned by the providers."
    )

    if not df.empty and "total_tokens" in df.columns:

        token_df = df[
            ["final_model", "total_tokens"]
        ].dropna()

        if not token_df.empty:

            token_summary = (
                token_df.groupby("final_model")["total_tokens"]
                .sum()
                .to_frame("Total Tokens")
            )

            st.bar_chart(
                token_summary,
                color=YELLOW
            )

        else:
            empty_state("Token usage data is unavailable.")

    if not df.empty and "latency_ms" in df.columns:

        st.markdown("---")

        section_title(
            "Request latency distribution",
            "Compare individual request response times."
        )

        latency_df = df[
            ["final_model", "latency_ms"]
        ].dropna()

        if not latency_df.empty:

            latency_summary = (
                latency_df.groupby("final_model")["latency_ms"]
                .mean()
                .to_frame("Average Latency (ms)")
            )

            st.bar_chart(
                latency_summary,
                color=RED
            )

    st.caption(
        "Real provider latency includes network and provider processing time. "
        "Mock provider latency may be close to zero."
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
                column for column in [
                    "prompt",
                    "request_id",
                    "initial_model",
                    "final_model",
                    "provider_type"
                ]
                if column in filtered.columns
            ]

            mask = pd.Series(
                False,
                index=filtered.index
            )

            for column in searchable_columns:

                mask |= (
                    filtered[column]
                    .fillna("")
                    .astype(str)
                    .str.contains(
                        search,
                        case=False,
                        na=False
                    )
                )

            filtered = filtered[mask]

        filter_col1, filter_col2, filter_col3 = st.columns(3)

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

        if "provider_type" in filtered.columns:

            selected_provider = filter_col3.selectbox(
                "Filter by provider",
                ["All", "Real", "Mock"]
            )

            if selected_provider != "All":

                filtered = filtered[
                    filtered["provider_type"] == selected_provider
                ]

        st.markdown("")

        st.metric(
            "MATCHING REQUESTS",
            f"{len(filtered):,}"
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        csv = filtered.to_csv(
            index=False
        ).encode("utf-8")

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

            with st.expander(
                "View request details",
                expanded=True
            ):

                st.markdown("**Prompt**")
                st.write(selected_request.get("prompt", ""))

                st.markdown("**Request details**")

                st.write({
                    "Provider": selected_request.get("provider_type"),
                    "Complexity": selected_request.get("complexity"),
                    "Initial model": selected_request.get("initial_model"),
                    "Final model": selected_request.get("final_model"),
                    "Fallback used": selected_request.get("fallback_used"),
                    "Prompt tokens": selected_request.get("prompt_tokens"),
                    "Completion tokens": selected_request.get("completion_tokens"),
                    "Total tokens": selected_request.get("total_tokens"),
                    "Latency (ms)": selected_request.get("latency_ms"),
                    "Estimated cost": money(
                        selected_request.get("estimated_cost")
                    ),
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

            st.warning(
                "The benchmark file does not contain comparison metrics."
            )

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
                st.bar_chart(
                    quality_data,
                    color=YELLOW
                )

            with tab2:
                st.bar_chart(
                    pass_data,
                    color=RED
                )

            with tab3:
                st.bar_chart(
                    cost_data,
                    color=YELLOW
                )

            with tab4:
                st.bar_chart(
                    latency_data,
                    color=RED
                )

            st.markdown("---")

            section_title("Detailed comparison table")

            comparison_df = pd.DataFrame.from_dict(
                comparison,
                orient="index"
            ).reset_index().rename(
                columns={"index": "Model"}
            )

            st.dataframe(
                comparison_df,
                use_container_width=True,
                hide_index=True
            )

            st.markdown("---")

            section_title("Individual evaluation results")

            if detailed_results:

                detail_df = pd.DataFrame(
                    detailed_results
                )

                if "model" in detail_df.columns:

                    selected_ab_model = st.selectbox(
                        "Filter results by model",
                        ["All"] + sorted(
                            detail_df["model"]
                            .dropna()
                            .unique()
                            .tolist()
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

                csv = detail_df.to_csv(
                    index=False
                ).encode("utf-8")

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
        LLM MODEL ROUTER & COST GATEWAY
        · BUILT WITH PYTHON + FASTAPI + STREAMLIT
    </div>
    """,
    unsafe_allow_html=True
)
