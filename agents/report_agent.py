from langchain_core.prompts import ChatPromptTemplate
from agents.llm_config import get_llm

REPORT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a DevOps incident report writer. Given a list of analyzed log issues, write a clear executive summary report.

Your report must follow this structure exactly:

## Executive Summary
2-3 sentences: overall health status, total issues found, most critical problems.

## Critical Issues Overview
Only CRITICAL severity issues. List each with a one-line impact statement.

## Recommended Priority Actions
Top 3-5 actions the team should take immediately, numbered by priority.

## System Health Assessment
One paragraph: overall assessment of system stability and risk level.

Keep it professional, concise, and actionable. This report goes to engineering leads."""),
    ("human", """Log Analysis Complete. Here are all {total} issues found:

{issues_summary}

Write the executive summary report.""")
])

def _summarize_issues(enriched_issues: list[dict]) -> str:
    lines = []
    for issue in enriched_issues:
        lines.append(
            f"[{issue['severity']}] ID#{issue['id']} | {issue['service']} | "
            f"{issue['error_type']}: {issue['message'][:120]}"
        )
    return "\n".join(lines)

def run_report_agent(enriched_issues: list[dict]) -> dict:
    """Agent 3: Generate executive summary from all analyzed issues."""
    llm = get_llm(temperature=0.3)
    chain = REPORT_PROMPT | llm

    issues_summary = _summarize_issues(enriched_issues)

    try:
        response = chain.invoke({
            "total": len(enriched_issues),
            "issues_summary": issues_summary,
        })
        summary = response.content
    except Exception as e:
        summary = f"Could not generate report summary: {e}"

    # Build severity counts
    severity_counts = {"CRITICAL": 0, "ERROR": 0, "WARNING": 0}
    for issue in enriched_issues:
        sev = issue.get("severity", "ERROR")
        if sev in severity_counts:
            severity_counts[sev] += 1

    return {
        "executive_summary": summary,
        "total_issues": len(enriched_issues),
        "severity_counts": severity_counts,
        "issues": enriched_issues,
    }
