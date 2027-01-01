import time
from typing import TypedDict

from langgraph.graph import END, StateGraph


class AgentState(TypedDict, total=False):
    prompt: str
    verification_enabled: bool
    context: str
    output: str
    verification: dict
    metrics: dict
    trace: list


def research(state: AgentState) -> AgentState:
    prompt = state["prompt"].strip()
    context = (
        "Task: " + prompt
        + "\nConstraints: answer only from the supplied task; "
        "do not invent citations or tools."
    )
    return {
        **state,
        "context": context,
        "trace": state.get("trace", [])
        + [{"node": "research", "status": "completed", "detail": "Task context structured"}],
    }


def execute(state: AgentState) -> AgentState:
    prompt = state["prompt"].lower()
    if "capital of france" in prompt:
        output = "The capital of France is Paris."
    elif "reliability" in prompt:
        output = "Reliability is the ability of an AI system to perform consistently, with measurable latency, failures, safety properties, and controlled uncertainty."
    else:
        output = "The supplied task is: " + state["prompt"] + ". A deterministic demo workflow processed this task without external model credentials."
    return {
        **state,
        "output": output,
        "trace": state["trace"]
        + [{"node": "execution", "status": "completed", "detail": "Deterministic demo response generated"}],
    }


def verify(state: AgentState) -> AgentState:
    if not state.get("verification_enabled", True):
        verification = {
            "passed": None,
            "unsupported_claim_indicators": [],
            "enabled": False,
            "method": "Verification skipped by workflow configuration.",
        }
        return {
            **state,
            "verification": verification,
            "trace": state["trace"]
            + [{"node": "verification", "status": "skipped", "detail": "Verification disabled"}],
        }
    output = state["output"]
    unsupported_markers = ("definitely", "guaranteed", "proof that", "according to")
    unsupported = [marker for marker in unsupported_markers if marker in output.lower()]
    verification = {
        "passed": not unsupported,
        "unsupported_claim_indicators": unsupported,
        "method": "Deterministic marker check; not an independent factual proof.",
    }
    return {
        **state,
        "verification": verification,
        "trace": state["trace"]
        + [{"node": "verification", "status": "completed", "detail": "Output checked for explicit unsupported-claim markers"}],
    }


def evaluate(state: AgentState) -> AgentState:
    output = state["output"]
    completeness = min(1.0, len(output.split()) / 20)
    verification_passed = state.get("verification", {}).get("passed")
    verification_score = (
        None
        if verification_passed is None
        else (1.0 if verification_passed else 0.0)
    )
    metrics = {
        "instruction_following_proxy": 1.0 if state["prompt"].lower() in state["context"].lower() else 0.0,
        "completeness_proxy": round(completeness, 4),
        "verification_passed": verification_score,
    }
    return {
        **state,
        "metrics": metrics,
        "trace": state["trace"]
        + [{"node": "evaluation", "status": "completed", "detail": "Deterministic proxies calculated"}],
    }


def build_agent_graph():
    graph = StateGraph(AgentState)
    graph.add_node("research", research)
    graph.add_node("execution", execute)
    graph.add_node("verification", verify)
    graph.add_node("evaluation", evaluate)
    graph.set_entry_point("research")
    graph.add_edge("research", "execution")
    graph.add_edge("execution", "verification")
    graph.add_edge("verification", "evaluation")
    graph.add_edge("evaluation", END)
    return graph.compile()


def run_agent_workflow(prompt: str, verification_enabled: bool = True) -> dict:
    started = time.perf_counter()
    initial: AgentState = {
        "prompt": prompt,
        "verification_enabled": verification_enabled,
        "trace": [],
    }
    final = build_agent_graph().invoke(initial)
    final["trace"][-1]["duration_ms"] = round(
        (time.perf_counter() - started) * 1000, 2
    )
    return final
