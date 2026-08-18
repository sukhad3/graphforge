import os
import time
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="GraphForge v2 - LangGraph", layout="wide")
st.title("GraphForge v2 — LangGraph + SQLite Persistence + LangSmith")

st.markdown(
    "Same topology, but orchestrated via LangGraph with **SQLite persistence**, "
    "**conditional retry edges**, and **LangSmith observability**."
)

# Show observability status
ls_key = os.getenv("LANGSMITH_API_KEY")
if ls_key:
    st.success("LangSmith tracing enabled")
else:
    st.warning("LANGSMITH_API_KEY not set — tracing disabled. Add it to .env for observability.")

from graph_v2 import run_graph, get_state_history

code = st.text_area(
    "Paste code to review",
    height=300,
    placeholder="def hello():\n    print('world')",
)

if st.button("Run Graph Review", type="primary"):
    thread_id = f"run_{int(time.time())}"

    with st.spinner("Executing LangGraph..."):
        nodes_executed = []

        # Track node execution via side effects
        start = time.time()
        result = run_graph(code, thread_id=thread_id)
        elapsed = time.time() - start

    st.success(f"LangGraph completed in {elapsed:.2f}s | Thread ID: {thread_id}")

    # Graph topology visualization
    with st.expander("Graph Topology", expanded=True):
        st.code("""
        Router → Parallel Workers → Synthesizer → Verifier → Formatter
                     ↓                                ↓
            [Security ‖ Performance ‖ Style]   [PASS / FAIL ↻ max 2x]
        """)
        st.markdown("**Conditional Edge:** Verifier → Formatter (if pass) or Synthesizer (if fail, max 2 retries)")
        st.markdown("**Persistence:** SQLite checkpointer saves state after every node")

    # Execution metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Code Type", result.get("code_type", "unknown"))
    col2.metric("Security", len(result.get("security_issues", [])))
    col3.metric("Performance", len(result.get("performance_issues", [])))
    col4.metric("Style", len(result.get("style_issues", [])))
    col5.metric("Attempts", result.get("attempt_count", 1))

    # Verification status
    passed = result.get("verification_passed", False)
    if passed:
        st.success("Verification: PASSED")
    else:
        st.warning("Verification: FAILED — reached max retry limit")

    # Feedback display
    feedback = result.get("verification_feedback", "")
    if feedback and not passed:
        st.info(f"Verifier feedback: {feedback}")

    # Report
    st.markdown(result.get("report", "No report generated"))

    # State history (persistence)
    with st.expander("State History (SQLite Persisted)"):
        try:
            history = get_state_history(thread_id)
            st.write(f"Saved {len(history)} state snapshots to SQLite checkpointer")
            for i, h in enumerate(history):
                st.write(
                    f"Snapshot {i}: {h.values.get('code_type', 'n/a')} | attempts={h.values.get('attempt_count', 0)}")
        except Exception as e:
            st.write(f"Could not retrieve history: {e}")

    # Raw JSON
    with st.expander("Raw State"):
        st.json({k: v for k, v in result.items() if k != "code"})

st.caption("LangGraph + LiteLLM + SQLite checkpointer + optional LangSmith. Production-grade observability.")