from agents.llm_config import get_llm
import json
import base64

SYSTEM_PROMPT = """You are a DevOps log analysis expert. Your job is to analyze raw log content and optionally an error screenshot, then extract all errors, warnings, and critical issues.

For each issue found, return a JSON array with this exact structure:
[
  {
    "id": 1,
    "severity": "CRITICAL" | "ERROR" | "WARNING",
    "timestamp": "extracted timestamp or null",
    "service": "service/component name or Unknown",
    "error_type": "short error category e.g. OOMKilled, ConnectionRefused, SegFault",
    "message": "the actual error message",
    "raw_line": "original log line",
    "source": "log" | "screenshot" | "both"
  }
]

Rules:
- Extract ALL errors, warnings, and critical issues from BOTH log file and screenshot
- If screenshot shows additional errors not in log, include them with source: "screenshot"
- Classify severity strictly: CRITICAL = system down/crash/OOM, ERROR = failures, WARNING = degraded
- Be precise with error_type — this will be used to search for solutions
- Return ONLY valid JSON array, no explanation, no markdown fences"""

def _encode_image(image_bytes: bytes) -> str:
    return base64.b64encode(image_bytes).decode("utf-8")

def run_parser_agent(log_content: str, image_bytes: bytes = None) -> list[dict]:
    """Agent 1: Parse log file and optional screenshot, extract structured issues."""
    llm = get_llm(temperature=0.1)

    # Build message content
    if image_bytes:
        # Multimodal — text + image
        b64 = _encode_image(image_bytes)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"Analyze this log file AND the attached screenshot. Extract all issues from both.\n\nLog file content:\n{log_content}"
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/png;base64,{b64}"
                        }
                    }
                ]
            }
        ]
    else:
        # Text only
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Analyze this log file and extract all issues:\n\n{log_content}"
            }
        ]

    result = llm.invoke(messages)
    raw = result.content.strip()

    # Strip markdown fences if model adds them
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()

    try:
        issues = json.loads(raw)
        for i, issue in enumerate(issues):
            issue["id"] = i + 1
            if "source" not in issue:
                issue["source"] = "log"
        return issues
    except json.JSONDecodeError:
        return [{
            "id": 1,
            "severity": "ERROR",
            "timestamp": None,
            "service": "Unknown",
            "error_type": "ParseFailure",
            "message": "Could not parse log structure. Raw content attached.",
            "raw_line": log_content[:500],
            "source": "log"
        }]
