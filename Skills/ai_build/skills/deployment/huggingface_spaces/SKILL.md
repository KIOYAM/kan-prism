# SKILL: HuggingFace Spaces Deployment
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/huggingface_spaces`
**Version:** 1.0.0
**Scope:** Live Demo on HuggingFace Spaces — Full Gradio Interface, Keep-Alive Pinger

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/architecture/SKILL.md` — HuggingFace is one entry point to the single backend
- `deployment/backend_fastapi/SKILL.md` — Backend API contract being called
- `deployment/agent_visualization/SKILL.md` — Simplified visualization for HF demo

---

## PURPOSE

HuggingFace Spaces is AMADIS's **public showcase**. It is the version that the world sees — researchers, recruiters, and potential users. It must:
1. Run the full AMADIS system (not a demo/lite version)
2. Show real agent activity visually
3. Provide the full output including confidence scores, risks, and timelines
4. Keep the backend warm (prevent Render cold starts)
5. Be permanently available without cost

---

## SPACE CONFIGURATION

```yaml
# README.md (HuggingFace Space header)
---
title: AMADIS — Multi-Agent Decision Intelligence
emoji: 🧠
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 4.36.0
app_file: app.py
pinned: true
license: mit
---
```

---

## GRADIO APPLICATION

```python
# app.py — HuggingFace Space main file

import gradio as gr
import asyncio
import aiohttp
import json
import os
import threading
import time
from datetime import datetime

BACKEND_URL = os.environ.get("AMADIS_BACKEND_URL", "https://amadis-backend.onrender.com")
HEADERS = {
    "Content-Type": "application/json",
    "X-Source": "huggingface"
}


# ─────────────────────────────────────────────────────
# KEEP-ALIVE BACKGROUND THREAD
# Pings backend every 10 minutes to prevent Render cold start
# ─────────────────────────────────────────────────────

def keep_alive_worker():
    while True:
        try:
            import requests
            r = requests.get(f"{BACKEND_URL}/health", timeout=10)
            print(f"[KeepAlive] Backend ping: {r.status_code} at {datetime.now().strftime('%H:%M')}")
        except Exception as e:
            print(f"[KeepAlive] Failed: {e}")
        time.sleep(600)  # Every 10 minutes

threading.Thread(target=keep_alive_worker, daemon=True).start()


# ─────────────────────────────────────────────────────
# CORE ANALYSIS FUNCTION
# ─────────────────────────────────────────────────────

def analyze_sync(user_input: str):
    """
    Synchronous wrapper for Gradio.
    Calls AMADIS backend and formats output for display.
    """
    if not user_input or len(user_input.strip()) < 10:
        return (
            "⚠️ Please provide more detail (minimum 10 characters)",
            "", "", "", "", "", ""
        )

    try:
        import requests
        response = requests.post(
            f"{BACKEND_URL}/api/v1/analyze",
            headers=HEADERS,
            json={"user_input": user_input},
            timeout=300  # 5 minute timeout for deep analysis
        )
        response.raise_for_status()
        data = response.json()

    except requests.exceptions.Timeout:
        return ("⏳ Analysis is taking longer than expected. Please try again.", "", "", "", "", "", "")
    except Exception as e:
        return (f"❌ Error: {str(e)}", "", "", "", "", "", "")

    # Format outputs
    summary = format_summary(data)
    plan = format_plan(data)
    risks = format_risks(data)
    scores = format_scores(data)
    alternatives = format_alternatives(data)
    agents_info = format_agents(data)
    gaps = format_gaps(data)

    return summary, plan, risks, scores, alternatives, agents_info, gaps


def format_summary(data: dict) -> str:
    return f"""## 🎯 Executive Summary

{data.get('executive_summary', 'N/A')}

---
**Session ID:** `{data.get('session_id', 'N/A')}`
**Analysis Time:** {data.get('execution_time_ms', 0)}ms
"""


def format_plan(data: dict) -> str:
    path = data.get("recommended_path", {})
    steps = path.get("steps", [])

    output = "## 📋 Recommended Action Plan\n\n"
    output += f"**⚡ Start Today:** {path.get('first_action_today', 'N/A')}\n\n"
    output += f"**⏱️ Total Timeline:** {path.get('total_timeline', 'N/A')}\n\n"
    output += "---\n\n"

    for step in steps:
        output += f"### Step {step['step']}: {step['action']}\n"
        output += f"- **Timeline:** {step['timeline']}\n"
        output += f"- **Success Metric:** {step['success_metric']}\n\n"

    return output


def format_risks(data: dict) -> str:
    risks = data.get("risks", [])
    if not risks:
        return "No significant risks identified."

    output = "## ⚠️ Risk Analysis\n\n"
    for risk in risks:
        impact = risk.get("impact", "unknown").upper()
        emoji = "🔴" if impact in ["HIGH", "CATASTROPHIC"] else "🟡" if impact == "MEDIUM" else "🟢"
        output += f"{emoji} **{risk.get('risk', 'Unknown risk')}**\n"
        output += f"- Probability: {risk.get('probability', 'N/A')}\n"
        output += f"- Impact: {impact}\n"
        output += f"- Mitigation: {risk.get('mitigation', 'N/A')}\n\n"

    return output


def format_scores(data: dict) -> str:
    conf = data.get("confidence_score", 0)
    risk = data.get("risk_score", 0)
    feas = data.get("feasibility_score", 0)

    def bar(val):
        filled = int(val * 20)
        return "█" * filled + "░" * (20 - filled) + f" {val*100:.0f}%"

    return f"""## 📊 Scores

**Confidence:** `{bar(conf)}`
**Risk Level:** `{bar(risk)}`
**Feasibility:** `{bar(feas)}`

---
> Confidence: how certain the analysis is
> Risk: overall risk level of the plan
> Feasibility: how achievable the goal is
"""


def format_alternatives(data: dict) -> str:
    alts = data.get("alternative_paths", [])
    if not alts:
        return "No alternative paths identified."

    output = "## 🔀 Alternative Paths\n\n"
    for alt in alts:
        output += f"### {alt.get('path', 'Alternative')}\n"
        pros = alt.get("pros", [])
        cons = alt.get("cons", [])
        if pros:
            output += "**Pros:** " + " • ".join(pros) + "\n"
        if cons:
            output += "**Cons:** " + " • ".join(cons) + "\n"
        output += "\n"

    return output


def format_agents(data: dict) -> str:
    agents = data.get("agents_used", [])
    return f"""## 🤖 Agents Activated

{len(agents)} agents participated in this analysis:

`{'` `'.join(agents)}`

---
*{data.get('debate_summary', 'No debate summary available.')}*
"""


def format_gaps(data: dict) -> str:
    gaps = data.get("knowledge_gaps", [])
    if not gaps:
        return "✅ No knowledge gaps detected."
    output = "## 🔍 Knowledge Gaps Detected\n\n"
    output += "The following information would improve this analysis:\n\n"
    for gap in gaps:
        output += f"- {gap}\n"
    return output


# ─────────────────────────────────────────────────────
# GRADIO INTERFACE
# ─────────────────────────────────────────────────────

DESCRIPTION = """
# 🧠 AMADIS — Autonomous Multi-Agent Decision Intelligence System

**Real multi-agent AI analysis. Not a chatbot. An intelligence system.**

100+ specialized agents analyze your situation from every angle:
risks, timelines, feasibility, alternatives, and honest probability assessments.

*Analysis takes 30–90 seconds. Results are deep.*
"""

EXAMPLES = [
    ["I want to become an IAS officer. I'm 21, just finished B.Sc Physics with 78% marks."],
    ["I'm thinking of starting a cloud kitchen in Chennai with ₹3L capital. Is this viable?"],
    ["I'm a 3rd year CS student. Should I focus on ML research or get industry experience?"],
    ["I want to migrate to Canada as a software engineer. I have 4 years experience."],
]

with gr.Blocks(theme=gr.themes.Base(), title="AMADIS") as demo:
    gr.Markdown(DESCRIPTION)

    with gr.Row():
        with gr.Column(scale=2):
            input_box = gr.Textbox(
                label="Your Question / Situation",
                placeholder="Describe your goal, idea, or decision in detail...",
                lines=6
            )
            submit_btn = gr.Button("🚀 Analyze with AMADIS", variant="primary")

        with gr.Column(scale=1):
            scores_output = gr.Markdown(label="Scores")
            agents_output = gr.Markdown(label="Agents")

    summary_output = gr.Markdown(label="Summary")

    with gr.Tabs():
        with gr.Tab("📋 Plan"):
            plan_output = gr.Markdown()
        with gr.Tab("⚠️ Risks"):
            risks_output = gr.Markdown()
        with gr.Tab("🔀 Alternatives"):
            alternatives_output = gr.Markdown()
        with gr.Tab("🔍 Gaps"):
            gaps_output = gr.Markdown()

    gr.Examples(
        examples=EXAMPLES,
        inputs=input_box,
        label="Example Queries"
    )

    submit_btn.click(
        fn=analyze_sync,
        inputs=input_box,
        outputs=[summary_output, plan_output, risks_output,
                 scores_output, alternatives_output, agents_output, gaps_output],
        show_progress=True
    )

if __name__ == "__main__":
    demo.launch()
```

---

## REQUIREMENTS.TXT (HuggingFace)

```
gradio==4.36.0
requests==2.31.0
aiohttp==3.9.5
```

---

## SPACE SECRETS CONFIGURATION

In HuggingFace Space settings, add these secrets (not in code):
```
AMADIS_BACKEND_URL = https://amadis-backend.onrender.com
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| Keep-alive thread required | Always running to prevent Render cold starts |
| `X-Source: huggingface` | Required header for backend source detection |
| Full output always | Never simplify or truncate results in HF demo |
| Timeout 300s | Deep analysis can take 60–90 seconds; 300s gives buffer |
| No API keys in app.py | Use Space Secrets only |

---

## RELATED SKILLS

- `deployment/architecture/SKILL.md` — full deployment topology
- `deployment/backend_fastapi/SKILL.md` — backend this connects to
