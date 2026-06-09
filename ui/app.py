import streamlit as st
import sys
import os
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="DevOps Log Analyzer",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Space+Grotesk:wght@400;600;700&display=swap');

    :root {
        --bg: #0d1117;
        --surface: #161b22;
        --surface2: #1c2128;
        --border: #30363d;
        --accent: #00d9a3;
        --text: #e6edf3;
        --muted: #7d8590;
        --critical: #ff4444;
        --error: #ff8c42;
        --warning: #ffd166;
    }

    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif;
        background: var(--bg);
        color: var(--text);
    }

    .stApp { background: var(--bg); }

    section[data-testid="stSidebar"] {
        background: var(--surface);
        border-right: 1px solid var(--border);
    }

    #MainMenu, footer, header { visibility: hidden; }

    .header-banner {
        background: linear-gradient(135deg, #0d1117 0%, #1a2332 50%, #0d1117 100%);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 32px 40px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .header-banner::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, var(--accent), transparent);
    }
    .header-title {
        font-size: 2rem;
        font-weight: 700;
        color: var(--text);
        margin: 0;
        letter-spacing: -0.5px;
    }
    .header-title span { color: var(--accent); }
    .header-sub {
        color: var(--muted);
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        margin-top: 6px;
    }

    .agent-step {
        display: flex;
        align-items: center;
        gap: 14px;
        padding: 14px 18px;
        border-radius: 8px;
        border: 1px solid var(--border);
        background: var(--surface2);
        margin-bottom: 10px;
    }
    .agent-step.active {
        border-color: var(--accent);
        background: rgba(0, 217, 163, 0.08);
        box-shadow: 0 0 16px rgba(0, 217, 163, 0.15);
    }
    .agent-step.done {
        border-color: #238636;
        background: rgba(35, 134, 54, 0.08);
    }
    .agent-step.waiting { opacity: 0.4; }
    .step-icon { font-size: 1.4rem; }
    .step-label { font-weight: 600; font-size: 0.9rem; }
    .step-desc { color: var(--muted); font-size: 0.78rem; font-family: 'JetBrains Mono', monospace; }

    .badge { display: inline-block; padding: 3px 10px; border-radius: 20px; font-size: 0.72rem; font-weight: 700; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.5px; }
    .badge-CRITICAL { background: rgba(255,68,68,0.2); color: var(--critical); border: 1px solid var(--critical); }
    .badge-ERROR    { background: rgba(255,140,66,0.2); color: var(--error);    border: 1px solid var(--error); }
    .badge-WARNING  { background: rgba(255,209,102,0.2); color: var(--warning); border: 1px solid var(--warning); }

    .issue-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 20px 24px;
        margin-bottom: 16px;
    }
    .issue-card:hover { border-color: var(--accent); }
    .issue-card.CRITICAL { border-left: 3px solid var(--critical); }
    .issue-card.ERROR    { border-left: 3px solid var(--error); }
    .issue-card.WARNING  { border-left: 3px solid var(--warning); }

    .issue-header { display: flex; align-items: center; gap: 12px; margin-bottom: 10px; flex-wrap: wrap; }
    .issue-type { font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; font-weight: 700; color: var(--text); }
    .issue-service { font-size: 0.8rem; color: var(--muted); font-family: 'JetBrains Mono', monospace; }
    .issue-msg { font-size: 0.85rem; color: var(--muted); background: var(--bg); padding: 8px 12px; border-radius: 6px; font-family: 'JetBrains Mono', monospace; margin-bottom: 12px; word-break: break-all; }

    .solution-block { background: var(--bg); border: 1px solid var(--border); border-radius: 8px; padding: 16px 20px; margin-top: 10px; }
    .solution-block h4 { color: var(--accent); font-size: 0.8rem; font-family: 'JetBrains Mono', monospace; letter-spacing: 1px; margin-bottom: 10px; }

    .source-link { display: inline-block; padding: 4px 10px; border: 1px solid var(--border); border-radius: 4px; font-size: 0.72rem; color: var(--accent); text-decoration: none; font-family: 'JetBrains Mono', monospace; margin: 3px 4px 3px 0; }

    .metric-row { display: flex; gap: 14px; margin-bottom: 24px; flex-wrap: wrap; }
    .metric-card { flex: 1; min-width: 120px; background: var(--surface); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px; text-align: center; }
    .metric-number { font-size: 2.2rem; font-weight: 700; font-family: 'JetBrains Mono', monospace; line-height: 1; }
    .metric-label { font-size: 0.75rem; color: var(--muted); margin-top: 6px; }

    .summary-box { background: var(--surface); border: 1px solid var(--border); border-left: 3px solid var(--accent); border-radius: 10px; padding: 24px 28px; margin-bottom: 28px; }
    .summary-title { font-size: 0.75rem; font-family: 'JetBrains Mono', monospace; color: var(--accent); letter-spacing: 1px; margin-bottom: 12px; }

    .multimodal-badge { display: inline-block; background: rgba(0,217,163,0.1); border: 1px solid var(--accent); color: var(--accent); font-family: 'JetBrains Mono', monospace; font-size: 0.75rem; padding: 4px 12px; border-radius: 20px; margin-top: 8px; }

    .stButton > button {
        background: var(--accent) !important;
        color: #0d1117 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 700 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 10px 24px !important;
        font-size: 0.9rem !important;
        width: 100% !important;
    }
    .stButton > button:hover { opacity: 0.85 !important; }

    [data-testid="stFileUploader"] {
        background: var(--surface2);
        border: 1.5px dashed var(--border);
        border-radius: 10px;
        padding: 8px;
    }

    .stProgress > div > div {
        background: var(--accent) !important;
        border-radius: 4px !important;
    }

    .stTabs [data-baseweb="tab"] {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.82rem;
        color: var(--muted) !important;
    }
    .stTabs [aria-selected="true"] {
        color: var(--accent) !important;
    }

    [data-testid="stExpander"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 8px !important;
    }

    .stDownloadButton > button {
        background: transparent !important;
        color: var(--accent) !important;
        border: 1px solid var(--accent) !important;
        border-radius: 8px !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-weight: 600 !important;
    }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 8px 0 20px;">
        <div style="font-size:1.3rem; font-weight:700; color:#00d9a3;">🔍 LogAnalyzer</div>
        <div style="font-size:0.72rem; color:#7d8590; font-family:'JetBrains Mono',monospace;">v2.0 · Multi-Agent + Vision</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**Agent Pipeline**")
    steps_placeholder = st.empty()

    def render_steps(active=-1, done_up_to=0):
        steps = [
            ("🔬", "Parser Agent", "extract + classify errors"),
            ("🌐", "Research Agent", "tavily web search"),
            ("📋", "Report Agent", "synthesize findings"),
        ]
        html = ""
        for i, (icon, label, desc) in enumerate(steps):
            if i < done_up_to:
                css, status = "done", "✅"
            elif i == active:
                css, status = "active", "⟳"
            else:
                css, status = "waiting", ""
            html += f"""
            <div class="agent-step {css}">
                <span class="step-icon">{icon}</span>
                <div>
                    <div class="step-label">{label} {status}</div>
                    <div class="step-desc">{desc}</div>
                </div>
            </div>"""
        steps_placeholder.markdown(html, unsafe_allow_html=True)

    render_steps()

    st.markdown("---")
    st.markdown("**Sample Logs**")
    sample_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sample_logs")
    sample_files = [f for f in os.listdir(sample_dir) if f.endswith(".log")] if os.path.exists(sample_dir) else []
    selected_sample = st.selectbox("Load a sample log:", ["None"] + sample_files)

    st.markdown("---")
    st.markdown("""
    <div style="font-size:0.72rem; color:#7d8590; font-family:'JetBrains Mono',monospace; line-height:1.8;">
        🤖 LLM: Gemma 4 31B (free)<br>
        🔍 Search: Tavily<br>
        🧩 Framework: LangGraph<br>
        👁️ Vision: Multimodal
    </div>
    """, unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-banner">
    <h1 class="header-title">DevOps <span>Log Analyzer</span></h1>
    <div class="header-sub">Multi-Agent AI Pipeline · LangGraph + Tavily + Gemma 4 31B Vision</div>
</div>
""", unsafe_allow_html=True)

# ── Upload ─────────────────────────────────────────────────────────────────────
log_content = ""
image_bytes = None

col1, col2 = st.columns([2, 1])

with col1:
    uploaded_file = st.file_uploader(
        "Upload a log file",
        type=["log", "txt"],
        label_visibility="collapsed",
    )
    if uploaded_file:
        log_content = uploaded_file.read().decode("utf-8", errors="ignore")
        st.success(f"✅ Loaded: `{uploaded_file.name}` ({len(log_content.splitlines())} lines)")
    elif selected_sample and selected_sample != "None":
        with open(os.path.join(sample_dir, selected_sample)) as f:
            log_content = f.read()
        st.success(f"✅ Sample loaded: `{selected_sample}` ({len(log_content.splitlines())} lines)")

with col2:
    analyze_btn = st.button("🚀 Analyze Logs", disabled=not log_content)

if log_content:
    with st.expander("📄 Log Preview", expanded=False):
        st.code(log_content[:2000] + ("..." if len(log_content) > 2000 else ""), language="text")

    with st.expander("👁️ Attach Screenshot — multimodal analysis (optional)", expanded=False):
        screenshot_file = st.file_uploader(
            "Upload error screenshot",
            type=["png", "jpg", "jpeg", "webp"],
            label_visibility="collapsed",
            key="screenshot"
        )
        if screenshot_file:
            image_bytes = screenshot_file.read()
            st.image(image_bytes, caption="Screenshot ready", width=320)
            st.markdown('<div class="multimodal-badge">👁️ Multimodal Active — log + screenshot will be analyzed together</div>', unsafe_allow_html=True)

# ── Pipeline ───────────────────────────────────────────────────────────────────
if analyze_btn and log_content:
    st.markdown("---")
    status_box = st.empty()
    progress_bar = st.progress(0)

    try:
        render_steps(active=0, done_up_to=0)
        status_box.info("🔬 **Parser Agent** is reading your log file..." + (" + screenshot (multimodal)" if image_bytes else ""))
        progress_bar.progress(10)
        from agents.parser_agent import run_parser_agent
        parsed_issues = run_parser_agent(log_content, image_bytes=image_bytes)
        progress_bar.progress(33)
        render_steps(active=1, done_up_to=1)

        status_box.info(f"🌐 **Research Agent** is searching the web for solutions to {len(parsed_issues)} issue(s)...")
        from agents.research_agent import run_research_agent
        enriched_issues = run_research_agent(parsed_issues)
        progress_bar.progress(66)
        render_steps(active=2, done_up_to=2)

        status_box.info("📋 **Report Agent** is writing the executive summary...")
        from agents.report_agent import run_report_agent
        final_report = run_report_agent(enriched_issues)
        progress_bar.progress(100)
        render_steps(active=-1, done_up_to=3)

        time.sleep(0.4)
        status_box.empty()
        progress_bar.empty()

        # ── Results ────────────────────────────────────────────────────────────
        st.markdown("## 📊 Analysis Results")
        sc = final_report["severity_counts"]

        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-card">
                <div class="metric-number" style="color:#e6edf3">{final_report['total_issues']}</div>
                <div class="metric-label">TOTAL ISSUES</div>
            </div>
            <div class="metric-card">
                <div class="metric-number" style="color:#ff4444">{sc.get('CRITICAL',0)}</div>
                <div class="metric-label">CRITICAL</div>
            </div>
            <div class="metric-card">
                <div class="metric-number" style="color:#ff8c42">{sc.get('ERROR',0)}</div>
                <div class="metric-label">ERRORS</div>
            </div>
            <div class="metric-card">
                <div class="metric-number" style="color:#ffd166">{sc.get('WARNING',0)}</div>
                <div class="metric-label">WARNINGS</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="summary-box"><div class="summary-title">▶ EXECUTIVE SUMMARY</div>', unsafe_allow_html=True)
        st.markdown(final_report["executive_summary"])
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("## 🐛 Issues & Solutions")
        tabs = st.tabs(["All", "🔴 Critical", "🟠 Errors", "🟡 Warnings"])

        def render_issues(issues_list):
            if not issues_list:
                st.markdown("<p style='color:#7d8590;'>No issues in this category.</p>", unsafe_allow_html=True)
                return
            for issue in issues_list:
                sev = issue.get("severity", "ERROR")
                ts = issue.get("timestamp", "")
                src = issue.get("source", "log")
                src_tag = ' <span style="font-size:0.7rem;color:#00d9a3;font-family:JetBrains Mono,monospace;">[screenshot]</span>' if src == "screenshot" else ""
                ts_html = f'<span style="color:#7d8590;font-size:0.75rem;font-family:JetBrains Mono,monospace;">{ts}</span>' if ts else ""

                st.markdown(f"""
                <div class="issue-card {sev}">
                    <div class="issue-header">
                        <span class="badge badge-{sev}">{sev}</span>
                        <span class="issue-type">{issue.get('error_type','Unknown')}{src_tag}</span>
                        <span class="issue-service">[ {issue.get('service','Unknown')} ]</span>
                        {ts_html}
                    </div>
                    <div class="issue-msg">{issue.get('message','')[:200]}</div>
                </div>
                """, unsafe_allow_html=True)

                with st.expander(f"💡 Solution — {issue.get('error_type','Unknown')}", expanded=(sev=="CRITICAL")):
                    st.markdown(issue.get("solution", "No solution generated."))
                    sources = issue.get("sources", [])
                    if sources:
                        st.markdown("**📎 Sources**")
                        chips = "".join(f'<a class="source-link" href="{s["url"]}" target="_blank">🔗 {s.get("title","Source")[:40]}</a>' for s in sources[:4] if s.get("url"))
                        st.markdown(chips, unsafe_allow_html=True)

        all_issues = final_report["issues"]
        with tabs[0]: render_issues(all_issues)
        with tabs[1]: render_issues([i for i in all_issues if i.get("severity") == "CRITICAL"])
        with tabs[2]: render_issues([i for i in all_issues if i.get("severity") == "ERROR"])
        with tabs[3]: render_issues([i for i in all_issues if i.get("severity") == "WARNING"])

        st.markdown("---")
        report_md = f"""# DevOps Log Analysis Report\n\n## Executive Summary\n{final_report['executive_summary']}\n\n## Metrics\n- Total: {final_report['total_issues']}\n- Critical: {sc.get('CRITICAL',0)}\n- Errors: {sc.get('ERROR',0)}\n- Warnings: {sc.get('WARNING',0)}\n\n---\n\n"""
        for issue in all_issues:
            report_md += f"### [{issue['severity']}] {issue['error_type']} — {issue['service']}\n**Message:** {issue['message']}\n\n{issue.get('solution','')}\n\n---\n\n"

        st.download_button("⬇️ Download Report (.md)", data=report_md, file_name="log_analysis_report.md", mime="text/markdown")

    except Exception as e:
        progress_bar.empty()
        st.error(f"❌ Pipeline error: {e}")
        st.exception(e)
        render_steps()
