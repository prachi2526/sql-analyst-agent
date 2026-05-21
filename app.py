import streamlit as st
import os
from researcher import research_company
from strategist import build_strategy
from deck_builder import build_deck

st.set_page_config(
    page_title="Strategy Deck Generator",
    page_icon="📊",
    layout="centered"
)

st.title("Strategy Deck Generator")
st.markdown("Enter a company and business problem — get a BCG-style PowerPoint deck in seconds.")

st.divider()

EXAMPLES = [
    ("Netflix", "subscriber growth slowdown"),
    ("Spotify", "podcast monetization strategy"),
    ("Tesla", "increasing competition in EV market"),
    ("Airbnb", "regulatory pressure in major cities"),
]

st.markdown("**Try an example:**")
cols = st.columns(2)
for i, (company, problem) in enumerate(EXAMPLES):
    if cols[i % 2].button(f"{company} — {problem}", use_container_width=True):
        st.session_state.company = company
        st.session_state.problem = problem

st.divider()

company = st.text_input(
    "Company name",
    value=st.session_state.get("company", ""),
    placeholder="e.g. Netflix"
)

problem = st.text_input(
    "Business problem",
    value=st.session_state.get("problem", ""),
    placeholder="e.g. subscriber growth slowdown"
)

if st.button("Generate Deck", type="primary", use_container_width=True):
    if not company.strip() or not problem.strip():
        st.warning("Please enter both a company name and a business problem.")
    else:
        with st.spinner("Researching..."):
            research_data = research_company(company, problem)
            st.success(f"Found {len(research_data['sources'])} sources")

        with st.spinner("Building strategy..."):
            strategy = build_strategy(research_data)
            sections = strategy["sections"]

        with st.spinner("Generating deck..."):
            output_path = f"{company.replace(' ', '_')}_strategy_deck.pptx"
            build_deck(strategy, output_path)

        st.success("Deck ready!")

        with open(output_path, "rb") as f:
            st.download_button(
                label="Download PowerPoint Deck",
                data=f,
                file_name=output_path,
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                use_container_width=True
            )

        st.divider()

        with st.expander("Situation"):
            st.write(sections.get("SITUATION", ""))
        with st.expander("Complic