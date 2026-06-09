from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from agents.parser_agent import run_parser_agent
from agents.research_agent import run_research_agent
from agents.report_agent import run_report_agent

# ── State schema ──────────────────────────────────────────────────────────────

class AnalyzerState(TypedDict):
    log_content: str
    parsed_issues: list[dict]
    enriched_issues: list[dict]
    final_report: dict
    current_step: str
    error: str

# ── Node functions ─────────────────────────────────────────────────────────────

def parse_node(state: AnalyzerState) -> AnalyzerState:
    try:
        issues = run_parser_agent(state["log_content"])
        return {
            **state,
            "parsed_issues": issues,
            "current_step": "parsing_done",
        }
    except Exception as e:
        return {**state, "error": f"Parser Agent failed: {e}", "current_step": "error"}

def research_node(state: AnalyzerState) -> AnalyzerState:
    if state.get("error"):
        return state
    try:
        enriched = run_research_agent(state["parsed_issues"])
        return {
            **state,
            "enriched_issues": enriched,
            "current_step": "research_done",
        }
    except Exception as e:
        return {**state, "error": f"Research Agent failed: {e}", "current_step": "error"}

def report_node(state: AnalyzerState) -> AnalyzerState:
    if state.get("error"):
        return state
    try:
        report = run_report_agent(state["enriched_issues"])
        return {
            **state,
            "final_report": report,
            "current_step": "report_done",
        }
    except Exception as e:
        return {**state, "error": f"Report Agent failed: {e}", "current_step": "error"}

# ── Conditional edge ───────────────────────────────────────────────────────────

def should_continue(state: AnalyzerState) -> str:
    if state.get("error"):
        return "end"
    return "continue"

# ── Build graph ────────────────────────────────────────────────────────────────

def build_graph():
    graph = StateGraph(AnalyzerState)

    graph.add_node("parser", parse_node)
    graph.add_node("research", research_node)
    graph.add_node("report", report_node)

    graph.set_entry_point("parser")

    graph.add_conditional_edges(
        "parser",
        should_continue,
        {"continue": "research", "end": END}
    )
    graph.add_conditional_edges(
        "research",
        should_continue,
        {"continue": "report", "end": END}
    )
    graph.add_edge("report", END)

    return graph.compile()

# ── Public runner ──────────────────────────────────────────────────────────────

def run_pipeline(log_content: str) -> dict:
    """Run the full 3-agent pipeline and return the final report."""
    app = build_graph()

    initial_state: AnalyzerState = {
        "log_content": log_content,
        "parsed_issues": [],
        "enriched_issues": [],
        "final_report": {},
        "current_step": "starting",
        "error": "",
    }

    final_state = app.invoke(initial_state)
    return final_state
