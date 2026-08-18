import streamlit as st
import time
from graph_v1 import run_graph

st.set_page_config(page_title="GraphForge v1 - Pure Python", layout="wide")
st.title("GraphForge v1 — Pure Python Graph")

st.markdown(
    "Deterministic multi-agent code review. Each node is a specialized worker. "
    "Security, Performance, and Style run in parcleallel. A verifier catches false positives."
)

code = st.text_area(
    "Paste code to review",
    height=300,
    placeholder="def hello():\n    print('world')",
)

if st.button("Run Graph Review", type="primary"):
    with st.spinner("Executing graph..."):
        start = time.time()
        result = run_graph(code)
        elapsed = time.time() - start

    st.success(f"Graph completed in {elapsed:.2f}s")

    # Execution log
    with st.expander("Execution Log", expanded=True):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Code Type", result.get("code_type", "unknown"))
        col2.metric("Security", len(result.get("security_issues", [])))
        col3.metric("Performance", len(result.get("performance_issues", [])))
        col4.metric("Style", len(result.get("style_issues", [])))
        st.write(f"Verification Passed: {result.get('verification_passed')}")
        if not result.get("verification_passed"):
            st.warning(f"Verification Feedback: {result.get('verification_feedback')}")

    # Report
    st.markdown(result.get("report", "No report generated"))

    # Raw JSON
    with st.expander("Raw State"):
        st.json({k: v for k, v in result.items() if k != "code"})

st.caption("Pure Python state machine. Nodes: Router → Parallel Workers → Synthesizer → Verifier → Formatter")