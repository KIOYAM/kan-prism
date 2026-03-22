# SKILL: Frontend React
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/frontend_react`
**Version:** 1.0.0
**Scope:** Production React/Next.js Web Application — Full UI, State, API Integration

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/architecture/SKILL.md` — Backend URL configuration
- `deployment/agent_visualization/SKILL.md` — React Flow agent graph integrated here
- `deployment/backend_fastapi/SKILL.md` — API contract this frontend consumes

---

## PROJECT STRUCTURE

```
amadis-frontend/
├── app/
│   ├── layout.tsx
│   ├── page.tsx                   # Landing / input page
│   ├── analyze/
│   │   └── page.tsx               # Analysis results page
│   ├── history/
│   │   └── page.tsx               # Past sessions
│   └── agents/
│       └── page.tsx               # Agent registry visualization
│
├── components/
│   ├── InputPanel/
│   │   ├── InputPanel.tsx          # Main user input form
│   │   └── InputPanel.css
│   ├── ResultPanel/
│   │   ├── ResultPanel.tsx         # Full analysis output display
│   │   ├── ConfidenceBar.tsx       # Visual confidence/risk bars
│   │   └── TimelineView.tsx        # Step-by-step timeline
│   ├── AgentGraph/
│   │   └── AgentGraph.tsx          # React Flow visualization
│   ├── DebateView/
│   │   └── DebateView.tsx          # Cross-agent debate transcript
│   └── shared/
│       ├── LoadingState.tsx        # Animated loading with agent names
│       └── ErrorBoundary.tsx
│
├── lib/
│   ├── api.ts                     # API client
│   ├── types.ts                   # TypeScript interfaces
│   └── store.ts                   # Zustand state store
│
├── styles/
│   └── globals.css
│
├── next.config.js
├── tailwind.config.js
└── package.json
```

---

## API CLIENT

```typescript
// lib/api.ts

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface AnalyzeRequest {
  user_input: string;
  user_id?: string;
  context?: Record<string, unknown>;
}

export interface AnalyzeResponse {
  session_id: string;
  executive_summary: string;
  recommended_path: {
    steps: { step: number; action: string; timeline: string; success_metric: string }[];
    total_timeline: string;
    first_action_today: string;
  };
  alternative_paths: { path: string; pros: string[]; cons: string[] }[];
  risks: { risk: string; probability: string; impact: string; mitigation: string }[];
  time_simulations: Record<string, unknown>;
  failure_scenarios: Record<string, unknown>;
  confidence_score: number;
  risk_score: number;
  feasibility_score: number;
  agents_used: string[];
  execution_time_ms: number;
  knowledge_gaps: string[];
  debate_summary: string;
}

class AmadisApiClient {
  private readonly baseUrl: string;
  private readonly defaultHeaders: Record<string, string>;

  constructor() {
    this.baseUrl = API_BASE;
    this.defaultHeaders = {
      "Content-Type": "application/json",
      "X-Source": "web",
    };
  }

  async analyze(request: AnalyzeRequest): Promise<AnalyzeResponse> {
    const response = await fetch(`${this.baseUrl}/api/v1/analyze`, {
      method: "POST",
      headers: this.defaultHeaders,
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: "Unknown error" }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  async submitFeedback(sessionId: string, rating: number, text?: string): Promise<void> {
    await fetch(`${this.baseUrl}/api/v1/feedback`, {
      method: "POST",
      headers: this.defaultHeaders,
      body: JSON.stringify({ session_id: sessionId, rating, feedback_text: text }),
    });
  }

  async getAgents(): Promise<unknown[]> {
    const response = await fetch(`${this.baseUrl}/api/v1/agents`, {
      headers: this.defaultHeaders,
    });
    return response.json();
  }
}

export const amadisApi = new AmadisApiClient();
```

---

## MAIN INPUT PANEL

```tsx
// components/InputPanel/InputPanel.tsx

"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { amadisApi, AnalyzeResponse } from "@/lib/api";
import { useAmadisStore } from "@/lib/store";

const EXAMPLE_INPUTS = [
  "I want to become a doctor. I'm in 11th grade with 87% in science subjects.",
  "I have ₹5L savings and want to start a food delivery business in Coimbatore.",
  "I'm a software engineer with 3 years experience. Should I switch to product management?",
  "I want to study abroad for a masters in AI. My GRE is 320.",
];

export default function InputPanel() {
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [loadingStage, setLoadingStage] = useState("");
  const [error, setError] = useState<string | null>(null);
  const router = useRouter();
  const setResult = useAmadisStore((s) => s.setResult);

  const LOADING_STAGES = [
    "Extracting intent and context...",
    "Selecting relevant agents...",
    "Running parallel agent analysis...",
    "Cross-agent debate in progress...",
    "Self-critic loop refining output...",
    "Running time and failure simulations...",
    "Synthesizing final decision intelligence...",
  ];

  const handleAnalyze = async () => {
    if (input.trim().length < 10) {
      setError("Please provide more detail — at least 10 characters.");
      return;
    }

    setIsLoading(true);
    setError(null);

    // Cycle through loading stages for UX
    let stageIdx = 0;
    setLoadingStage(LOADING_STAGES[0]);
    const stageInterval = setInterval(() => {
      stageIdx = (stageIdx + 1) % LOADING_STAGES.length;
      setLoadingStage(LOADING_STAGES[stageIdx]);
    }, 2500);

    try {
      const result = await amadisApi.analyze({ user_input: input });
      clearInterval(stageInterval);
      setResult(result);
      router.push("/analyze");
    } catch (err: unknown) {
      clearInterval(stageInterval);
      setError(err instanceof Error ? err.message : "Analysis failed. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto px-4 py-12">
      <div className="text-center mb-10">
        <h1 className="text-4xl font-bold text-white mb-3">AMADIS</h1>
        <p className="text-gray-400 text-lg">
          Multi-Agent Decision Intelligence — Deep, honest analysis for any decision.
        </p>
      </div>

      <div className="bg-gray-900 rounded-2xl border border-gray-700 p-6">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Describe your situation, goal, or decision in detail..."
          className="w-full bg-gray-800 text-white rounded-xl p-4 h-40 resize-none outline-none border border-gray-600 focus:border-blue-500 transition-colors"
          disabled={isLoading}
        />

        {error && (
          <p className="text-red-400 mt-2 text-sm">{error}</p>
        )}

        <button
          onClick={handleAnalyze}
          disabled={isLoading || input.trim().length < 10}
          className="mt-4 w-full bg-blue-600 hover:bg-blue-500 disabled:bg-gray-700 text-white font-semibold py-3 rounded-xl transition-all"
        >
          {isLoading ? (
            <span className="flex items-center justify-center gap-2">
              <span className="animate-spin">⟳</span>
              {loadingStage}
            </span>
          ) : (
            "Analyze with AMADIS"
          )}
        </button>

        <div className="mt-6">
          <p className="text-gray-500 text-sm mb-3">Try an example:</p>
          <div className="flex flex-wrap gap-2">
            {EXAMPLE_INPUTS.map((ex, i) => (
              <button
                key={i}
                onClick={() => setInput(ex)}
                className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-400 rounded-lg px-3 py-2 text-left transition-colors"
              >
                {ex.slice(0, 60)}...
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
```

---

## RESULT PANEL

```tsx
// components/ResultPanel/ResultPanel.tsx

"use client";

import { AnalyzeResponse } from "@/lib/types";
import ConfidenceBar from "./ConfidenceBar";
import TimelineView from "./TimelineView";
import { useState } from "react";

interface ResultPanelProps {
  result: AnalyzeResponse;
}

export default function ResultPanel({ result }: ResultPanelProps) {
  const [activeTab, setActiveTab] = useState<"plan" | "risks" | "alternatives" | "debate">("plan");

  const tabs = [
    { key: "plan", label: "📋 Plan" },
    { key: "risks", label: "⚠️ Risks" },
    { key: "alternatives", label: "🔀 Alternatives" },
    { key: "debate", label: "⚔️ Debate" },
  ] as const;

  return (
    <div className="max-w-4xl mx-auto px-4 py-8">
      {/* Score header */}
      <div className="grid grid-cols-3 gap-4 mb-8">
        <ConfidenceBar label="Confidence" value={result.confidence_score} color="blue" />
        <ConfidenceBar label="Risk" value={result.risk_score} color="red" />
        <ConfidenceBar label="Feasibility" value={result.feasibility_score} color="green" />
      </div>

      {/* Executive summary */}
      <div className="bg-gray-900 rounded-2xl border border-gray-700 p-6 mb-6">
        <h2 className="text-white font-bold text-xl mb-3">Executive Summary</h2>
        <p className="text-gray-300 leading-relaxed">{result.executive_summary}</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-2 mb-4">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={`px-4 py-2 rounded-lg font-medium text-sm transition-colors ${
              activeTab === tab.key
                ? "bg-blue-600 text-white"
                : "bg-gray-800 text-gray-400 hover:bg-gray-700"
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="bg-gray-900 rounded-2xl border border-gray-700 p-6">
        {activeTab === "plan" && (
          <TimelineView
            steps={result.recommended_path.steps}
            firstAction={result.recommended_path.first_action_today}
            totalTimeline={result.recommended_path.total_timeline}
          />
        )}
        {activeTab === "risks" && (
          <div className="space-y-4">
            {result.risks.map((risk, i) => (
              <div key={i} className="border border-gray-700 rounded-xl p-4">
                <div className="flex items-center gap-2 mb-2">
                  <span className={`text-xs px-2 py-1 rounded ${
                    risk.impact === "catastrophic" ? "bg-red-900 text-red-300" :
                    risk.impact === "high" ? "bg-orange-900 text-orange-300" :
                    "bg-yellow-900 text-yellow-300"
                  }`}>{risk.impact.toUpperCase()}</span>
                  <span className="text-white font-medium">{risk.risk}</span>
                </div>
                <p className="text-gray-400 text-sm">Mitigation: {risk.mitigation}</p>
              </div>
            ))}
          </div>
        )}
        {activeTab === "alternatives" && (
          <div className="space-y-4">
            {result.alternative_paths.map((alt, i) => (
              <div key={i} className="border border-gray-700 rounded-xl p-4">
                <h3 className="text-white font-medium mb-3">{alt.path}</h3>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <p className="text-green-400 text-xs font-semibold mb-1">PROS</p>
                    {alt.pros.map((p, j) => <p key={j} className="text-gray-300 text-sm">• {p}</p>)}
                  </div>
                  <div>
                    <p className="text-red-400 text-xs font-semibold mb-1">CONS</p>
                    {alt.cons.map((c, j) => <p key={j} className="text-gray-300 text-sm">• {c}</p>)}
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
        {activeTab === "debate" && (
          <div>
            <p className="text-gray-300">{result.debate_summary}</p>
          </div>
        )}
      </div>

      {/* Agents used */}
      <div className="mt-4 text-gray-500 text-xs">
        Agents used: {result.agents_used.join(", ")} •
        {result.execution_time_ms}ms
      </div>
    </div>
  );
}
```

---

## STATE MANAGEMENT

```typescript
// lib/store.ts

import { create } from "zustand";
import { AnalyzeResponse } from "@/lib/types";

interface AmadisStore {
  result: AnalyzeResponse | null;
  setResult: (result: AnalyzeResponse) => void;
  clearResult: () => void;
}

export const useAmadisStore = create<AmadisStore>((set) => ({
  result: null,
  setResult: (result) => set({ result }),
  clearResult: () => set({ result: null }),
}));
```

---

## PACKAGE.JSON

```json
{
  "name": "amadis-frontend",
  "version": "1.0.0",
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  },
  "dependencies": {
    "next": "14.2.0",
    "react": "18.3.0",
    "react-dom": "18.3.0",
    "reactflow": "11.11.3",
    "zustand": "4.5.2",
    "tailwindcss": "3.4.3"
  },
  "devDependencies": {
    "typescript": "5.4.5",
    "@types/react": "18.3.1"
  }
}
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| `X-Source: web` header | Always sent so backend knows the source |
| TypeScript strict | All types defined; no `any` types |
| API errors shown to user | Never silently swallow API errors |
| Loading state always shown | User always sees progress during analysis |
| No API keys in frontend | All secrets are backend-only |

---

## RELATED SKILLS

- `deployment/agent_visualization/SKILL.md` — React Flow agent graph component
- `deployment/architecture/SKILL.md` — backend URL configuration
- `deployment/backend_fastapi/SKILL.md` — API contract definition
