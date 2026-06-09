# 🔍 DevOps Log Analyzer — Multi-Agent AI System

An intelligent log analysis tool powered by a **3-agent LangGraph pipeline** that reads log files, searches the web for solutions, and generates a full remediation report — all through an interactive Streamlit UI.

---

## 🏗️ Architecture

```
Log File → [Parser Agent] → [Research Agent] → [Report Agent] → Streamlit UI
               ↓                   ↓                  ↓
         Extract errors      Tavily web search    Executive summary
         Classify severity   Find solutions       Severity metrics
         Structured JSON      Source links        Downloadable report
```

## 🤖 Agent Stack

| Agent | Role | Model |
|---|---|---|
| **Parser Agent** | Reads log, extracts & classifies all errors | Gemma 4 31B |
| **Research Agent** | Searches Tavily for root cause + fix per error | Gemma 4 31B |
| **Report Agent** | Synthesizes executive summary report | Gemma 4 31B |

## 🛠️ Tech Stack

- **LLM**: `google/gemma-4-31b-it:free` via OpenRouter (free)
- **Agent Framework**: LangChain + LangGraph
- **Web Search**: Tavily (1000 free credits/month)
- **UI**: Streamlit

---

## ⚡ Quick Start

### 1. Clone & Install

```bash
git clone <your-repo>
cd devops-log-analyzer
pip install -r requirements.txt
```

### 2. Set up API Keys

```bash
cp .env.example .env
```

Edit `.env`:
```
OPENROUTER_API_KEY=sk-or-your-key-here
TAVILY_API_KEY=tvly-your-key-here
```

### 3. Run

```bash
streamlit run ui/app.py
```

Open `http://localhost:8501` in your browser.

---

## 📁 Project Structure

```
devops-log-analyzer/
├── agents/
│   ├── llm_config.py       # OpenRouter LLM setup
│   ├── parser_agent.py     # Agent 1: Log parsing
│   ├── research_agent.py   # Agent 2: Web research
│   └── report_agent.py     # Agent 3: Report writing
├── graph/
│   └── workflow.py         # LangGraph StateGraph orchestration
├── ui/
│   └── app.py              # Streamlit interactive UI
├── sample_logs/
│   ├── nginx_error.log
│   ├── k8s_crashloop.log
│   └── docker_oom.log
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🎯 Features

- **Upload any .log file** or use included sample logs
- **Live agent progress** tracker in sidebar
- **Severity classification** — CRITICAL / ERROR / WARNING
- **Per-issue solution cards** with root cause, fix steps, and source links
- **Executive summary** with priority action items
- **Export** full report as Markdown
- **Filter** issues by severity tab

---

## 📝 Supported Log Types

- Nginx / Apache access & error logs
- Kubernetes (kubectl, kubelet, kube-apiserver)
- Docker / Docker Compose
- Systemd / journald
- Any structured or semi-structured log file
