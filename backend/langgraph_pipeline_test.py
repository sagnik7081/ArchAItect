"""
LangGraph test harness for the ArchAItect agents.

Chains the existing agents as graph nodes:

  requirements -> architecture -> diagram -> score -> improve -> cost -> explain

For every node it records:
  * latency (seconds)
  * whether the output was valid (no error dict / not an empty result)
and it prints the total pipeline time at the end. The graph stops early if a
node fails, so one bad LLM response does not cascade into the next agent.

Setup (run from the backend/ folder, where .env with GROQ_API_KEY lives):
    pip install langgraph
    python langgraph_pipeline_test.py
    python langgraph_pipeline_test.py "Your own project requirements here"
"""
import sys
import time
from typing import Any, Callable, Dict, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.requirement_agent import analyze_requirements
from app.agents.architecture_agent import generate_architecture
from app.agents.diagram_agent import generate_mermaid_diagram
from app.agents.architecture_scorer_agent import score_architecture
from app.agents.architecture_improver_agent import improve_architecture
from app.agents.cloud_cost_agent import estimate_cloud_cost
from app.agents.architecture_explainer_agent import explain_architecture

DEFAULT_REQUIREMENTS = (
    "An online food-delivery platform for 100k daily users with real-time order "
    "tracking, payments, restaurant dashboards and push notifications."
)


# which state field each node writes its output to
NODE_KEYS = {
    "requirements": "analysis",
    "architecture": "architecture",
    "diagram": "diagram",
    "score": "score",
    "improve": "improved_architecture",
    "cost": "cost",
    "explain": "explanation",
}


class PipelineState(TypedDict, total=False):
    requirements: str
    analysis: Dict[str, Any]
    architecture: Dict[str, Any]
    diagram: str
    score: Dict[str, Any]
    improved_architecture: Dict[str, Any]
    cost: Dict[str, Any]
    explanation: str
    timings: Dict[str, float]
    valid: Dict[str, bool]
    failed: Optional[str]  # name of the node that failed, if any


def _is_valid(output: Any) -> bool:
    """A node output counts as valid if it is non-empty and not an error dict."""
    if output is None or output == "" or output == {}:
        return False
    if isinstance(output, dict):
        if "error" in output:
            return False
        # scorer fallbacks: every score zero, or the 'safe' default verdicts
        scores = [v for k, v in output.items() if k.endswith("_score")]
        if scores and all(v == 0 for v in scores):
            return False
        if output.get("risks") in (["LLM error"], ["Invalid LLM response"]):
            return False
    return True


def make_node(name: str, state_key: str, fn: Callable[[PipelineState], Any]):
    """Wrap an agent call: time it, check validity, record the result in state."""

    def node(state: PipelineState) -> PipelineState:
        print(f"  [{name}] running...", flush=True)
        t0 = time.perf_counter()
        try:
            output = fn(state)
        except Exception as exc:  # network error, rate limit, bad key...
            output = {"error": f"{type(exc).__name__}: {exc}"}
        dt = time.perf_counter() - t0

        ok = _is_valid(output)
        print(f"  [{name}] {dt:.1f}s  {'ok' if ok else 'FAILED'}", flush=True)
        update: PipelineState = {
            state_key: output,
            "timings": {**state.get("timings", {}), name: dt},
            "valid": {**state.get("valid", {}), name: ok},
        }
        if not ok:
            update["failed"] = name
        return update

    return node


def stop_if_failed(next_node: str):
    def router(state: PipelineState) -> str:
        return "stop" if state.get("failed") else "continue"

    return router, {"continue": next_node, "stop": END}


def build_graph():
    g = StateGraph(PipelineState)

    g.add_node("requirements", make_node(
        "requirements", "analysis", lambda s: analyze_requirements(s["requirements"])))
    g.add_node("architecture", make_node(
        "architecture", "architecture", lambda s: generate_architecture(s["analysis"])))
    g.add_node("diagram", make_node(
        "diagram", "diagram", lambda s: generate_mermaid_diagram(s["architecture"])))
    g.add_node("score", make_node(
        "score", "score", lambda s: score_architecture(s["architecture"])))
    g.add_node("improve", make_node(
        "improve", "improved_architecture",
        lambda s: improve_architecture(s["architecture"], s["score"])))
    g.add_node("cost", make_node(
        "cost", "cost", lambda s: estimate_cloud_cost(s["improved_architecture"])))
    g.add_node("explain", make_node(
        "explain", "explanation",
        lambda s: explain_architecture(s["analysis"], s["improved_architecture"])))

    g.add_edge(START, "requirements")
    order = ["requirements", "architecture", "diagram", "score", "improve", "cost", "explain"]
    for current, nxt in zip(order, order[1:]):
        router, mapping = stop_if_failed(nxt)
        g.add_conditional_edges(current, router, mapping)
    g.add_edge("explain", END)

    return g.compile()


def main():
    requirements = " ".join(sys.argv[1:]).strip() or DEFAULT_REQUIREMENTS
    graph = build_graph()

    print(f"Requirements: {requirements}\n")
    t0 = time.perf_counter()
    final = graph.invoke({"requirements": requirements, "timings": {}, "valid": {}, "failed": None})
    total = time.perf_counter() - t0

    print(f"{'node':<14}{'seconds':>9}  valid")
    print("-" * 32)
    for name, secs in final.get("timings", {}).items():
        print(f"{name:<14}{secs:>9.2f}  {'yes' if final['valid'].get(name) else 'NO'}")
    print("-" * 32)
    print(f"{'total':<14}{total:>9.2f}")

    n_ok = sum(final.get("valid", {}).values())
    n_run = len(final.get("valid", {}))
    print(f"\nNodes with valid output: {n_ok}/{n_run}")
    if final.get("failed"):
        failed = final["failed"]
        print(f"Pipeline stopped at node '{failed}'. Agent output was:\n{final.get(NODE_KEYS[failed])}")
    else:
        print("All 7 nodes completed with valid output.")
        print("\nMermaid diagram:\n" + final["diagram"])


if __name__ == "__main__":
    main()
