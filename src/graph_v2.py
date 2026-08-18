from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from typing import TypedDict, List
import concurrent.futures
from nodes import (
    router_node,
    security_worker,
    performance_worker,
    style_worker,
    synthesizer_node,
    verifier_node,
    formatter_node,
)

class GraphState(TypedDict):
    code: str
    code_type: str
    security_issues: List[dict]
    performance_issues: List[dict]
    style_issues: List[dict]
    synthesis: List[dict]
    verification_passed: bool
    verification_feedback: str
    report: str
    attempt_count: int

def parallel_workers(state: GraphState):
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [
            executor.submit(security_worker, dict(state)),
            executor.submit(performance_worker, dict(state)),
            executor.submit(style_worker, dict(state)),
        ]
        results = [f.result() for f in futures]
    merged = dict(state)
    for r in results:
        merged.update(r)
    return merged

def verifier_router(state: GraphState):
    passed = state.get("verification_passed", False)
    attempts = state.get("attempt_count", 0)
    if passed or attempts >= 2:
        return "formatter"
    return "synthesizer"

def increment_attempt(state: GraphState):
    state["attempt_count"] = state.get("attempt_count", 0) + 1
    return state

# Build LangGraph with checkpointer
builder = StateGraph(GraphState)

builder.add_node("router", router_node)
builder.add_node("parallel_workers", parallel_workers)
builder.add_node("synthesizer", synthesizer_node)
builder.add_node("verifier", verifier_node)
builder.add_node("increment_attempt", increment_attempt)
builder.add_node("formatter", formatter_node)

builder.set_entry_point("router")
builder.add_edge("router", "parallel_workers")
builder.add_edge("parallel_workers", "synthesizer")
builder.add_edge("synthesizer", "verifier")

builder.add_conditional_edges(
    "verifier",
    verifier_router,
    {"formatter": "increment_attempt", "synthesizer": "increment_attempt"}
)
builder.add_edge("increment_attempt", "formatter")
builder.add_edge("formatter", END)

memory = MemorySaver()
compiled_graph = builder.compile(checkpointer=memory)

def run_graph(code: str, thread_id: str = "default") -> dict:
    config = {"configurable": {"thread_id": thread_id}}
    result = compiled_graph.invoke(
        {"code": code, "attempt_count": 0},
        config=config,
    )
    return result

def get_state_history(thread_id: str = "default"):
    config = {"configurable": {"thread_id": thread_id}}
    try:
        return list(compiled_graph.get_state_history(config))
    except Exception:
        return []