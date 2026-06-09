import os
from tavily import TavilyClient
from langchain_core.prompts import ChatPromptTemplate
from agents.llm_config import get_llm
from dotenv import load_dotenv

load_dotenv()

RESEARCH_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a senior DevOps/SRE engineer. Given an error from a log file and web search results, produce a clear, actionable solution.

Your response must follow this exact structure (use these exact headers):

## Root Cause
2-3 sentences explaining WHY this error happens.

## Fix Steps
Numbered list of exact commands or config changes to resolve it.

## Prevention
1-2 sentences on how to prevent this in future.

Be specific, practical, and concise. No fluff."""),
    ("human", """Error Details:
- Type: {error_type}
- Service: {service}
- Message: {message}
- Severity: {severity}

Web Search Results:
{search_results}

Provide the solution.""")
])

def _format_search_results(results: list) -> str:
    if not results:
        return "No search results found."
    
    formatted = []
    for i, r in enumerate(results[:4], 1):
        formatted.append(
            f"[{i}] {r.get('title', 'No title')}\n"
            f"URL: {r.get('url', '')}\n"
            f"Content: {r.get('content', '')[:400]}"
        )
    return "\n\n".join(formatted)

def run_research_agent(issues: list[dict]) -> list[dict]:
    """Agent 2: For each issue, search Tavily and generate a solution."""
    tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
    llm = get_llm(temperature=0.2)
    chain = RESEARCH_PROMPT | llm

    enriched = []
    for issue in issues:
        # Build a targeted search query
        query = f"{issue['error_type']} {issue['service']} error fix devops {issue['message'][:80]}"

        try:
            search_response = tavily.search(
                query=query,
                search_depth="basic",
                max_results=4
            )
            search_results = search_response.get("results", [])
        except Exception as e:
            search_results = []
            print(f"[Research Agent] Tavily search failed for issue {issue['id']}: {e}")

        formatted_results = _format_search_results(search_results)

        try:
            solution_response = chain.invoke({
                "error_type": issue["error_type"],
                "service": issue["service"],
                "message": issue["message"],
                "severity": issue["severity"],
                "search_results": formatted_results,
            })
            solution = solution_response.content
        except Exception as e:
            solution = f"Could not generate solution: {e}"

        sources = [
            {"title": r.get("title", "Source"), "url": r.get("url", "")}
            for r in search_results if r.get("url")
        ]

        enriched.append({
            **issue,
            "solution": solution,
            "sources": sources,
        })

    return enriched
