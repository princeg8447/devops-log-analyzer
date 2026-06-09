import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

# Explicitly find .env from project root
_root = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=_root / ".env")

def get_llm(temperature: float = 0.2):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError(f".env file not found or OPENROUTER_API_KEY missing. Looking in: {_root / '.env'}")

    return ChatOpenAI(
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key,
        model="google/gemma-4-31b-it:free",
        temperature=temperature,
        default_headers={
            "HTTP-Referer": "https://devops-log-analyzer.local",
            "X-Title": "DevOps Log Analyzer",
        },
    )