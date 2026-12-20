import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from src.orchestrator.pipeline_multi_agent import run_multi_agent_pipeline

import streamlit as st

st.title("Multi-Agent News Pipeline")
st.write("This is a multi-agent news pipeline that can summarize and answer questions about news articles.")

input = st.text_area(
    label="Enter your text below:",
    placeholder="Type or paste a paragraph, article, or prompt here...",
    height=200  # Height in pixels
)

if st.button("Submit"):

    if input.strip():

        with st.status("Analyzing your input...", expanded=True) as status:

            st.write("Processing your request...")

            result = run_multi_agent_pipeline(input)

            status.update(
                label="Analysis completed!",
                state="complete",
                expanded=False
            )

        st.divider()

        st.subheader("Analysis Result")

        st.markdown(result)

    else:
        st.warning("Please enter some text.")