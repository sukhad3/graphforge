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

def run_graph(code: str) -> dict:
    """

    :rtype: dict
    """
    state = {"code": code}

    # Node 1: Router
    state = router_node(state)

    # Node 2: Diamond Parallel Workers
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = {
            "security": executor.submit(security_worker, state.copy()),
            "performance": executor.submit(performance_worker, state.copy()),
            "style": executor.submit(style_worker, state.copy()),
        }
        for key, future in futures.items():
            result = future.result()
            state.update(result)

    # Node 3: Synthesizer
    state = synthesizer_node(state)

    # Node 4: Verifier with loop (max 2 attempts)
    for attempt in range(2):
        state = verifier_node(state)
        if state.get("verification_passed"):
            break
        state = synthesizer_node(state)

    # Node 5: Formatter
    state = formatter_node(state)
    return state