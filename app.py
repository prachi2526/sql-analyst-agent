import streamlit as st
from agent import run_query

st.set_page_config(
    page_title="Northwind Business Analyst",
    page_icon="📊",
    layout="centered"
)

st.title("📊 Northwind Business Analyst")
st.markdown("Ask any business question about customers, orders, products, and sales — in plain English.")

st.divider()

EXAMPLE_QUESTIONS = [
    "Which country has the most customers?",
    "What are the top 5 best-selling products by revenue?",
    "Which employee has processed the most orders?",
    "What is the average order value by country?",
    "Which product category generates the most revenue?",
    "Who are the top 3 customers by total spend?",
]

st.markdown("**Try one of these:**")
cols = st.columns(2)
for i, q in enumerate(EXAMPLE_QUESTIONS):
    if cols[i % 2].button(q, use_container_width=True):
        st.session_state.question = q

st.divider()

question = st.text_input(
    "Or type your own question:",
    value=st.session_state.get("question", ""),
    placeholder="e.g. Which supplier provides the most products?"
)

if st.button("Analyse", type="primary", use_container_width=True):
    if not question.strip():
        st.warning("Please enter a question first.")
    else:
        with st.spinner("Thinking..."):
            try:
                answer = run_query(question)
                st.success("Done!")
                st.markdown("### 💡 Insight")
                st.markdown(answer)
            except Exception as e:
                st.error(f"Something went wrong: {e}")

st.divider()
st.caption("Powered by LangChain · Groq · Llama 3.3 70B · Northwind SQLite")