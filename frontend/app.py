
import json
from decimal import Decimal
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from api_client import FinLensAPI, FinLensAPIError


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="FinLens AI",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# Custom styling
# --------------------------------------------------

st.markdown(
    """
    <style>

    .block-container {
        max-width: 1400px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    [data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 20px;
    }

    [data-testid="stMetricValue"] {
        font-size: 1.8rem;
        font-weight: 700;
        color: #0f172a;
    }

    [data-testid="stMetricLabel"] {
        color: #475569;
    }

    .hero-title {
        font-size: 2.8rem;
        font-weight: 800;
        letter-spacing: -1.5px;
        color: #0f172a;
        margin-bottom: 0;
    }

    .hero-subtitle {
        color: #64748b;
        font-size: 1.05rem;
        margin-bottom: 20px;
    }

    .verified-label {
        color: #047857;
        background: #ecfdf5;
        border: 1px solid #a7f3d0;
        padding: 6px 12px;
        border-radius: 8px;
        display: inline-block;
        font-size: 0.85rem;
        font-weight: 600;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# Load trusted demo data
# --------------------------------------------------

DATASET_PATH = (
    Path(__file__).resolve().parent
    / "datasets"
    / "demo_transactions.json"
)


@st.cache_data
def load_transactions():

    with DATASET_PATH.open(
        "r", encoding="utf-8"
    ) as file:

        return json.load(file)


def format_money(value):

    return f"₹{Decimal(str(value)):,.2f}"


def create_dataframe(transactions):

    df = pd.DataFrame(transactions)

    df["transaction_date"] = pd.to_datetime(
        df["transaction_date"]
    )

    for column in ["debit", "credit", "balance"]:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    return df.sort_values(
        "transaction_date",
        kind="stable"
    )


try:

    transactions = load_transactions()
    df = create_dataframe(transactions)
    api = FinLensAPI()

except Exception:

    st.error(
        "FinLens AI could not initialize. "
        "Please try again later."
    )

    st.stop()
    st.stop()


# --------------------------------------------------
# Session state
# --------------------------------------------------

if "messages" not in st.session_state:

    st.session_state.messages = []

if "pending_question" not in st.session_state:

    st.session_state.pending_question = None


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:

    st.title("FinLens AI")

    st.caption(
        "Agentic Bank Statement Intelligence"
    )

    st.divider()

    st.subheader("Data source")

    st.success("Demo Bank Statement")

    st.caption(
        "This application uses synthetic financial "
        "data. Do not enter personal banking details."
    )

    st.write(
        f"**Transactions:** {len(transactions)}"
    )

    start_date = df["transaction_date"].min()
    end_date = df["transaction_date"].max()

    st.write(
        f"**Period:** "
        f"{start_date:%d %b %Y} – "
        f"{end_date:%d %b %Y}"
    )

    st.divider()

    st.subheader("System status")

    if api.health():

        st.success("Backend operational")

    else:

        st.error("Backend unavailable")

    st.divider()

    st.subheader("Technology")

    st.markdown(
        """
        - LangGraph
        - Groq · GPT-OSS 20B
        - FastAPI
        - Deterministic Python engine
        - Docker
        - AWS EC2
        """
    )

    if st.button(
        "Clear conversation",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.session_state.pending_question = None

        st.rerun()

    st.caption("FinLens AI · Public demo v0.1")


# --------------------------------------------------
# Application header
# --------------------------------------------------

st.markdown(
    '<div class="hero-title">FinLens AI</div>',
    unsafe_allow_html=True
)

st.markdown(
    """
    <div class="hero-subtitle">
        Understand your finances through intelligent,
        evidence-backed analysis.
    </div>
    """,
    unsafe_allow_html=True
)

st.info(
    "Explore a synthetic bank statement and ask "
    "financial questions in natural language."
)


# --------------------------------------------------
# Financial metrics
# --------------------------------------------------

total_credits = sum(
    Decimal(str(txn.get("credit", 0)))
    for txn in transactions
)

total_debits = sum(
    Decimal(str(txn.get("debit", 0)))
    for txn in transactions
)

net_cash_flow = total_credits - total_debits

closing_balance = df.iloc[-1]["balance"]

st.subheader("Financial overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total credits",
    format_money(total_credits)
)

col2.metric(
    "Total debits",
    format_money(total_debits)
)

col3.metric(
    "Closing balance",
    format_money(closing_balance)
)

col4.metric(
    "Transactions",
    len(transactions)
)

st.caption(
    f"Net cash flow: {format_money(net_cash_flow)}"
)


# --------------------------------------------------
# Charts
# --------------------------------------------------

chart1, chart2 = st.columns([3, 2])

with chart1:

    st.subheader("Account balance")

    balance_chart = px.area(
        df,
        x="transaction_date",
        y="balance",
        labels={
            "transaction_date": "Date",
            "balance": "Balance (INR)"
        },
        color_discrete_sequence=["#0d9488"]
    )

    balance_chart.update_layout(
        height=300,
        margin=dict(l=10, r=10, t=15, b=10),
        hovermode="x unified"
    )

    st.plotly_chart(
        balance_chart,
        use_container_width=True
    )


with chart2:

    st.subheader("Cash flow")

    cash_flow_df = pd.DataFrame({
        "Type": ["Credits", "Debits"],
        "Amount": [
            float(total_credits),
            float(total_debits)
        ]
    })

    cash_flow_chart = px.bar(
        cash_flow_df,
        x="Type",
        y="Amount",
        color="Type",
        color_discrete_map={
            "Credits": "#0d9488",
            "Debits": "#f97316"
        },
        text_auto=".3s"
    )

    cash_flow_chart.update_layout(
        height=300,
        showlegend=False,
        margin=dict(l=10, r=10, t=15, b=10),
        yaxis_title="Amount (INR)",
        xaxis_title=None
    )

    st.plotly_chart(
        cash_flow_chart,
        use_container_width=True
    )


# --------------------------------------------------
# Transaction explorer
# --------------------------------------------------

with st.expander("Explore all transactions"):

    display_df = df[
        [
            "transaction_date",
            "description",
            "debit",
            "credit",
            "balance"
        ]
    ].copy()

    display_df["transaction_date"] = (
        display_df["transaction_date"]
        .dt.strftime("%d %b %Y")
    )

    st.dataframe(
        display_df,
        hide_index=True,
        use_container_width=True,
        column_config={
            "transaction_date": "Date",
            "description": "Description",
            "debit": st.column_config.NumberColumn(
                "Debit", format="₹%.2f"
            ),
            "credit": st.column_config.NumberColumn(
                "Credit", format="₹%.2f"
            ),
            "balance": st.column_config.NumberColumn(
                "Balance", format="₹%.2f"
            )
        }
    )


# --------------------------------------------------
# Render AI responses
# --------------------------------------------------

def render_ai_response(result):

    if result.get("status") == "unsupported":

        st.warning(
            result.get("reason")
            or "This question is not supported."
        )

        return

    if result.get("status") != "success":

        st.error("Unable to complete the analysis.")

        return

    st.write(
        result.get("answer", "No answer available.")
    )

    if result.get("verified") is True:

        st.markdown(
            """
            <div class="verified-label">
                ✓ Financial calculation verified
            </div>
            """,
            unsafe_allow_html=True
        )

    analysis = result.get("analysis") or {}

    evidence = analysis.get("evidence")

    if isinstance(evidence, list) and evidence:

        with st.expander("Transaction evidence"):

            if all(
                isinstance(item, dict)
                for item in evidence
            ):

                st.dataframe(
                    pd.DataFrame(evidence),
                    hide_index=True,
                    use_container_width=True
                )

            else:

                st.json(evidence)

    with st.expander("View AI execution details"):

        st.caption(
            "Planner → Executor → "
            "Verification → Response"
        )

        st.write(
            "**Orchestration:**",
            result.get("orchestration", "langgraph")
        )

        st.write(
            "**Execution environment:**",
            result.get(
                "execution_environment",
                "local-python"
            )
        )

        st.write("**Generated analysis plan**")

        st.json(result.get("plan", {}))

        st.write("**Financial engine output**")

        st.json(analysis)


# --------------------------------------------------
# AI assistant
# --------------------------------------------------

st.divider()

st.subheader("Financial AI assistant")

st.caption(
    "Ask questions about the demo statement. "
    "Each question is analyzed independently."
)


suggested_questions = [
    "How much did I spend on groceries?",
    "What is my total spending?",
    "How much cash did I withdraw from ATMs?",
    "What was my largest outgoing payment?"
]

suggestion_columns = st.columns(2)

for index, question in enumerate(suggested_questions):

    with suggestion_columns[index % 2]:

        if st.button(
            question,
            key=f"suggestion_{index}",
            use_container_width=True
        ):

            st.session_state.pending_question = (
                question
            )


# --------------------------------------------------
# Display chat history
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        if message["role"] == "user":

            st.write(message["content"])

        elif "result" in message:

            render_ai_response(message["result"])

        else:

            st.error(message["content"])


# --------------------------------------------------
# Process new question
# --------------------------------------------------

user_question = st.chat_input(
    "Ask a question about the bank statement...",
    max_chars=500
)

question = (
    user_question
    or st.session_state.pending_question
)

st.session_state.pending_question = None

if question:

    question = question.strip()

    if len(question) < 3:

        st.warning("Please enter a valid question.")

    else:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Planning, analyzing and verifying..."
            ):

                try:

                    result = api.ask_question(
                        question=question,
                        transactions=transactions
                    )

                    render_ai_response(result)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "result": result
                    })

                except FinLensAPIError as error:

                    st.error(str(error))

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": str(error)
                    })

        # Bound the number of stored messages
        st.session_state.messages = (
            st.session_state.messages[-40:]
        )


st.divider()

st.caption(
    "FinLens AI · Powered by LangGraph, Groq "
    "and a deterministic financial engine. "
    "Demonstration purposes only."
)
