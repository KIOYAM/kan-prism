# SKILL: Chrome Extension
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/chrome_extension`
**Version:** 1.0.0
**Scope:** Chrome Extension — Popup UI, Background Service Worker, Content Script

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/architecture/SKILL.md` — Extension sends requests to same backend
- `deployment/backend_fastapi/SKILL.md` — API contract being called

---

## PURPOSE

The Chrome Extension brings AMADIS to **any webpage, any context**. The user is browsing a job listing, a business plan article, or a college ranking page — they select text or click the extension icon, and AMADIS analyzes it immediately in a side popup. No context switching. No tab changes.

---

## EXTENSION STRUCTURE

```
amadis-extension/
├── manifest.json
├── popup/
│   ├── popup.html
│   ├── popup.js
│   └── popup.css
├── background/
│   └── service_worker.js
├── content/
│   └── content_script.js
└── icons/
    ├── icon16.png
    ├── icon48.png
    └── icon128.png
```

---

## MANIFEST.JSON (V3)

```json
{
  "manifest_version": 3,
  "name": "AMADIS — AI Decision Intelligence",
  "version": "1.0.0",
  "description": "Multi-agent AI analysis for any decision. Career, business, education — analyzed deeply.",
  "permissions": [
    "storage",
    "activeTab",
    "contextMenus"
  ],
  "host_permissions": [
    "https://amadis-backend.onrender.com/*"
  ],
  "background": {
    "service_worker": "background/service_worker.js"
  },
  "content_scripts": [
    {
      "matches": ["<all_urls>"],
      "js": ["content/content_script.js"]
    }
  ],
  "action": {
    "default_popup": "popup/popup.html",
    "default_icon": {
      "16": "icons/icon16.png",
      "48": "icons/icon48.png",
      "128": "icons/icon128.png"
    }
  },
  "icons": {
    "16": "icons/icon16.png",
    "48": "icons/icon48.png",
    "128": "icons/icon128.png"
  }
}
```

---

## POPUP HTML

```html
<!-- popup/popup.html -->
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <title>AMADIS</title>
  <link rel="stylesheet" href="popup.css">
</head>
<body>
  <div id="app">
    <header class="header">
      <span class="logo">🧠 AMADIS</span>
      <span class="subtitle">Decision Intelligence</span>
    </header>

    <div id="input-view">
      <textarea
        id="query-input"
        placeholder="Describe your decision or paste text to analyze..."
        rows="5"
      ></textarea>
      <div class="selected-text-info" id="selected-info" style="display:none">
        <span class="chip">📎 Selected text loaded</span>
      </div>
      <button id="analyze-btn" class="btn-primary">
        Analyze with AMADIS
      </button>
    </div>

    <div id="loading-view" style="display:none">
      <div class="spinner"></div>
      <p id="loading-stage">Extracting intent...</p>
    </div>

    <div id="result-view" style="display:none">
      <div class="scores-row">
        <div class="score-pill confidence" id="conf-pill"></div>
        <div class="score-pill risk" id="risk-pill"></div>
        <div class="score-pill feasibility" id="feas-pill"></div>
      </div>
      <div class="summary-box" id="summary-text"></div>
      <div class="section">
        <div class="section-header">📋 First Steps</div>
        <div id="first-steps"></div>
      </div>
      <div class="section">
        <div class="section-header">⚠️ Key Risks</div>
        <div id="key-risks"></div>
      </div>
      <button id="view-full-btn" class="btn-secondary">View Full Analysis</button>
      <button id="new-query-btn" class="btn-ghost">New Query</button>
    </div>

    <div id="error-view" style="display:none">
      <p class="error-text" id="error-msg"></p>
      <button id="retry-btn" class="btn-ghost">Try Again</button>
    </div>
  </div>
  <script src="popup.js"></script>
</body>
</html>
```

---

## POPUP JAVASCRIPT

```javascript
// popup/popup.js

const BACKEND_URL = "https://amadis-backend.onrender.com";
const LOADING_STAGES = [
  "Extracting intent...",
  "Activating agents...",
  "Running parallel analysis...",
  "Cross-agent debate...",
  "Synthesizing output...",
];

let currentResult = null;
let stageInterval = null;

// ── DOM ELEMENTS ──────────────────────────────────────
const views = {
  input: document.getElementById("input-view"),
  loading: document.getElementById("loading-view"),
  result: document.getElementById("result-view"),
  error: document.getElementById("error-view"),
};

function showView(name) {
  Object.values(views).forEach(v => v.style.display = "none");
  views[name].style.display = "block";
}

// ── ON LOAD: Check for selected text from content script ──
document.addEventListener("DOMContentLoaded", async () => {
  const { selectedText } = await chrome.storage.session.get("selectedText");
  if (selectedText) {
    document.getElementById("query-input").value = selectedText;
    document.getElementById("selected-info").style.display = "block";
    await chrome.storage.session.remove("selectedText");
  }
});

// ── ANALYZE ──────────────────────────────────────────
document.getElementById("analyze-btn").addEventListener("click", async () => {
  const input = document.getElementById("query-input").value.trim();
  if (input.length < 10) {
    showError("Please provide more detail.");
    return;
  }
  await runAnalysis(input);
});

async function runAnalysis(userInput) {
  showView("loading");

  let stageIdx = 0;
  const stageEl = document.getElementById("loading-stage");
  stageEl.textContent = LOADING_STAGES[0];
  stageInterval = setInterval(() => {
    stageIdx = (stageIdx + 1) % LOADING_STAGES.length;
    stageEl.textContent = LOADING_STAGES[stageIdx];
  }, 2500);

  try {
    const response = await fetch(`${BACKEND_URL}/api/v1/analyze`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-Source": "chrome_ext"
      },
      body: JSON.stringify({ user_input: userInput }),
      signal: AbortSignal.timeout(300000) // 5 min timeout
    });

    clearInterval(stageInterval);

    if (!response.ok) {
      const err = await response.json().catch(() => ({ detail: "Unknown error" }));
      throw new Error(err.detail);
    }

    const data = await response.json();
    currentResult = data;
    displayResult(data);

  } catch (err) {
    clearInterval(stageInterval);
    showError(err.message || "Analysis failed. Please try again.");
  }
}

function displayResult(data) {
  // Scores
  document.getElementById("conf-pill").textContent =
    `Confidence: ${Math.round(data.confidence_score * 100)}%`;
  document.getElementById("risk-pill").textContent =
    `Risk: ${Math.round(data.risk_score * 100)}%`;
  document.getElementById("feas-pill").textContent =
    `Feasibility: ${Math.round(data.feasibility_score * 100)}%`;

  // Summary
  document.getElementById("summary-text").textContent = data.executive_summary;

  // First 3 steps
  const steps = (data.recommended_path?.steps || []).slice(0, 3);
  document.getElementById("first-steps").innerHTML = steps
    .map(s => `<div class="step-item"><strong>Step ${s.step}:</strong> ${s.action} <span class="timeline">${s.timeline}</span></div>`)
    .join("");

  // Top 2 risks
  const risks = (data.risks || []).slice(0, 2);
  document.getElementById("key-risks").innerHTML = risks
    .map(r => `<div class="risk-item risk-${r.impact}">⚠️ ${r.risk}</div>`)
    .join("");

  showView("result");
}

// ── VIEW FULL ANALYSIS IN NEW TAB ────────────────────
document.getElementById("view-full-btn")?.addEventListener("click", () => {
  if (currentResult) {
    chrome.storage.session.set({ amadisResult: currentResult });
    chrome.tabs.create({ url: `${BACKEND_URL.replace("/api", "")}/result?session=${currentResult.session_id}` });
  }
});

// ── RESET ─────────────────────────────────────────────
document.getElementById("new-query-btn")?.addEventListener("click", () => {
  document.getElementById("query-input").value = "";
  currentResult = null;
  showView("input");
});

document.getElementById("retry-btn")?.addEventListener("click", () => {
  showView("input");
});

function showError(msg) {
  document.getElementById("error-msg").textContent = msg;
  showView("error");
}
```

---

## CONTENT SCRIPT

```javascript
// content/content_script.js
// Captures selected text when user right-clicks → "Analyze with AMADIS"

document.addEventListener("mouseup", () => {
  const selected = window.getSelection()?.toString().trim();
  if (selected && selected.length > 10) {
    chrome.storage.session.set({ selectedText: selected });
  }
});
```

---

## SERVICE WORKER

```javascript
// background/service_worker.js

// Context menu — right-click on selected text
chrome.runtime.onInstalled.addListener(() => {
  chrome.contextMenus.create({
    id: "amadis-analyze",
    title: "Analyze with AMADIS 🧠",
    contexts: ["selection"]
  });
});

chrome.contextMenus.onClicked.addListener(async (info, tab) => {
  if (info.menuItemId === "amadis-analyze" && info.selectionText) {
    await chrome.storage.session.set({ selectedText: info.selectionText });
    chrome.action.openPopup();
  }
});
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| `X-Source: chrome_ext` | Must always send; backend adjusts response accordingly |
| Manifest V3 required | Chrome only accepts MV3 for new extensions |
| `host_permissions` explicit | Only allow the backend domain |
| 300s timeout | Deep analysis needs time; never set shorter |
| No inline scripts | Chrome MV3 blocks inline `onclick` — use addEventListener |

---

## RELATED SKILLS

- `deployment/architecture/SKILL.md` — backend URL config
- `deployment/backend_fastapi/SKILL.md` — the API being called
