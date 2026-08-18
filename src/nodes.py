from llm_client import LLMClient
import json
from langsmith import traceable

llm = LLMClient()


def _safe_json_loads(text):
    """Safely parse JSON, return empty list on any failure."""
    if not text or not isinstance(text, str):
        return []
    try:
        parsed = json.loads(text)
        return parsed if isinstance(parsed, list) else []
    except json.JSONDecodeError:
        return []


@traceable(name="router", run_type="chain")
def router_node(state: dict) -> dict:
    code = state.get("code", "")
    prompt = (
        "Classify the following code as one of: python, javascript, sql, config, other.\n"
        "Return ONLY the label, nothing else.\n\n"
        f"Code:\n{code[:2000]}"
    )
    result = llm.call([{"role": "user", "content": prompt}], temperature=0.1)
    if not result or result.startswith("Error:"):
        state["code_type"] = "unknown"
        return state
    label = result.strip().lower().split()[0]
    state["code_type"] = label if label in ["python", "javascript", "sql", "config"] else "other"
    return state


@traceable(name="security_worker", run_type="chain")
def security_worker(state: dict) -> dict:
    code = state.get("code", "")
    prompt = (
        "Analyze the following code for security vulnerabilities.\n"
        "Return a JSON array of objects with fields: severity (high/medium/low), line_number, description, fix.\n"
        "If no issues found, return [].\n\n"
        f"Code:\n{code}"
    )
    result = llm.call([{"role": "user", "content": prompt}], temperature=0.2)
    state["security_issues"] = _safe_json_loads(result)
    return state


@traceable(name="performance_worker", run_type="chain")
def performance_worker(state: dict) -> dict:
    code = state.get("code", "")
    prompt = (
        "Analyze the following code for performance issues.\n"
        "Return a JSON array of objects with fields: severity (high/medium/low), line_number, description, fix.\n"
        "If no issues found, return [].\n\n"
        f"Code:\n{code}"
    )
    result = llm.call([{"role": "user", "content": prompt}], temperature=0.2)
    state["performance_issues"] = _safe_json_loads(result)
    return state


@traceable(name="style_worker", run_type="chain")
def style_worker(state: dict) -> dict:
    code = state.get("code", "")
    prompt = (
        "Analyze the following code for style and readability issues.\n"
        "Return a JSON array of objects with fields: severity (high/medium/low), line_number, description, fix.\n"
        "If no issues found, return [].\n\n"
        f"Code:\n{code}"
    )
    result = llm.call([{"role": "user", "content": prompt}], temperature=0.2)
    state["style_issues"] = _safe_json_loads(result)
    return state


@traceable(name="synthesizer", run_type="chain")
def synthesizer_node(state: dict) -> dict:
    security = state.get("security_issues", [])
    performance = state.get("performance_issues", [])
    style = state.get("style_issues", [])
    feedback = state.get("verification_feedback", "")

    prompt = (
        "You are a lead engineer synthesizing code review findings from multiple specialists.\n\n"
        f"Security Issues:\n{json.dumps(security, indent=2)}\n\n"
        f"Performance Issues:\n{json.dumps(performance, indent=2)}\n\n"
        f"Style Issues:\n{json.dumps(style, indent=2)}\n\n"
        f"Previous verification feedback:\n{feedback}\n\n"
        "Instructions:\n"
        "1. Merge and deduplicate overlapping findings\n"
        "2. Rank by severity: high > medium > low\n"
        "3. Group by category\n"
        "4. Add line numbers where relevant\n"
        "5. If feedback says a finding is false, remove it\n\n"
        "Return a JSON array of consolidated findings with fields: severity, category, line, description, fix."
    )
    result = llm.call([{"role": "user", "content": prompt}], temperature=0.3)
    state["synthesis"] = _safe_json_loads(result)
    return state


@traceable(name="verifier", run_type="chain")
def verifier_node(state: dict) -> dict:
    findings = state.get("synthesis", [])
    code = state.get("code", "")

    if not findings:
        state["verification_passed"] = True
        state["verification_feedback"] = ""
        return state

    prompt = (
        "You are a senior engineer reviewing AI-generated code review findings.\n"
        "Catch false positives and hallucinations.\n\n"
        f"Original Code:\n{code}\n\n"
        f"AI Findings:\n{json.dumps(findings, indent=2)}\n\n"
        'Return ONLY a JSON object:\n{"passed": true/false, "feedback": "string", "confidence": 0.0-1.0}'
    )
    result = llm.call([{"role": "user", "content": prompt}], temperature=0.1)

    if not result or result.startswith("Error:"):
        state["verification_passed"] = False
        state["verification_feedback"] = "LLM error during verification."
        return state

    try:
        data = json.loads(result)
        state["verification_passed"] = data.get("passed", False)
        state["verification_feedback"] = data.get("feedback", "")
    except json.JSONDecodeError:
        state["verification_passed"] = False
        state["verification_feedback"] = "Verifier output was not valid JSON."
    return state


@traceable(name="formatter", run_type="chain")
def formatter_node(state: dict) -> dict:
    findings = state.get("synthesis", [])

    if not findings:
        state["report"] = "## Code Review Report\n\n✅ No issues found. Clean code!"
        return state

    lines = ["## Code Review Report\n"]
    lines.append(f"**Code Type:** {state.get('code_type', 'unknown')}\n")
    lines.append(f"**Total Issues:** {len(findings)}\n")

    high = [f for f in findings if f.get("severity") == "high"]
    medium = [f for f in findings if f.get("severity") == "medium"]
    low = [f for f in findings if f.get("severity") == "low"]

    for sev, items in [("🔴 High", high), ("🟡 Medium", medium), ("🟢 Low", low)]:
        if items:
            lines.append(f"\n### {sev} ({len(items)})\n")
            for item in items:
                lines.append(f"**Line {item.get('line', 'N/A')}** | {item.get('category', 'general')}")
                lines.append(f"- {item.get('description', 'No description')}")
                lines.append(f"- **Fix:** {item.get('fix', 'No fix suggested')}\n")

    state["report"] = "\n".join(lines)
    return state