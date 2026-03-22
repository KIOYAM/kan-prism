# SKILL: Agent Visualization
**AMADIS — Autonomous Multi-Agent Decision Intelligence System**
**Skill ID:** `deployment/agent_visualization`
**Version:** 1.0.0
**Scope:** Live React Flow Agent Graph — Real-Time Agent Activity, Communication, Debate Animation

---

## CROSS-REFERENCES (Read These Skills First)
- `deployment/frontend_react/SKILL.md` — This component integrates into the React web app
- `core/agent_cluster_architecture/SKILL.md` — Cluster structure defines node groupings
- `core/parallel_execution_engine/SKILL.md` — Parallel execution creates the animation events
- `reasoning/cross_agent_debate/SKILL.md` — Debate produces bidirectional edge animations

---

## PURPOSE

The Agent Visualization is what makes AMADIS **visually unique**. It shows users that this is not a single AI response — it is a network of intelligence actively debating, analyzing, and synthesizing.

Users see:
- Nodes appearing as agents activate
- Edges lighting up as agents communicate
- Nodes pulsing when actively processing
- Debate edges animating bidirectionally
- Final synthesis node glowing when complete

**Technology:** React Flow (`reactflow` package) — the production-grade graph library for React.

---

## FULL COMPONENT

```tsx
// components/AgentGraph/AgentGraph.tsx

"use client";

import React, { useCallback, useEffect, useState, useRef } from "react";
import ReactFlow, {
  Node,
  Edge,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  BackgroundVariant,
  MarkerType,
  NodeTypes,
} from "reactflow";
import "reactflow/dist/style.css";

// ─────────────────────────────────────────────────────
// TYPES
// ─────────────────────────────────────────────────────

interface AgentNodeData {
  label: string;
  cluster: string;
  status: "idle" | "activating" | "running" | "completed" | "debating" | "synthesizing";
  confidence?: number;
}

interface AgentGraphProps {
  activeAgents: string[];
  completedAgents: string[];
  debatingPairs: [string, string][];
  synthesizing: boolean;
  onComplete?: () => void;
}

// ─────────────────────────────────────────────────────
// CLUSTER COLORS
// ─────────────────────────────────────────────────────

const CLUSTER_COLORS: Record<string, { bg: string; border: string; text: string }> = {
  KNOWLEDGE:   { bg: "#1e3a5f", border: "#2d6cdf", text: "#93c5fd" },
  REASONING:   { bg: "#3b1f5f", border: "#8b5cf6", text: "#c4b5fd" },
  RISK:        { bg: "#5f1f1f", border: "#dc2626", text: "#fca5a5" },
  ANALYSIS:    { bg: "#1f4a2f", border: "#16a34a", text: "#86efac" },
  SIMULATION:  { bg: "#4a3000", border: "#d97706", text: "#fcd34d" },
  IMPROVEMENT: { bg: "#1f3f4a", border: "#0891b2", text: "#67e8f9" },
  META:        { bg: "#2f1f1f", border: "#f59e0b", text: "#fde68a" },
};

// ─────────────────────────────────────────────────────
// CUSTOM NODE
// ─────────────────────────────────────────────────────

function AgentNode({ data }: { data: AgentNodeData }) {
  const colors = CLUSTER_COLORS[data.cluster] || CLUSTER_COLORS.KNOWLEDGE;

  const statusStyles = {
    idle: "opacity-30",
    activating: "opacity-70 animate-pulse",
    running: "opacity-100 shadow-lg",
    completed: "opacity-100",
    debating: "opacity-100 ring-2 ring-yellow-400 animate-pulse",
    synthesizing: "opacity-100 ring-2 ring-white animate-ping",
  };

  return (
    <div
      className={`px-3 py-2 rounded-lg border text-xs font-mono min-w-[120px] text-center transition-all duration-500 ${statusStyles[data.status]}`}
      style={{
        backgroundColor: colors.bg,
        borderColor: colors.border,
        color: colors.text,
        boxShadow: data.status === "running"
          ? `0 0 12px ${colors.border}66`
          : data.status === "synthesizing"
          ? `0 0 24px ${colors.border}`
          : "none"
      }}
    >
      <div className="font-semibold">{data.label}</div>
      <div className="text-xs opacity-60 mt-0.5">{data.cluster}</div>
      {data.confidence !== undefined && (
        <div className="mt-1 text-xs">
          {Math.round(data.confidence * 100)}% conf
        </div>
      )}
      {data.status === "running" && (
        <div className="mt-1 flex justify-center">
          <span className="animate-bounce">⟳</span>
        </div>
      )}
    </div>
  );
}

const nodeTypes: NodeTypes = { agentNode: AgentNode };

// ─────────────────────────────────────────────────────
// PRE-DEFINED LAYOUT: Agent positions by cluster
// ─────────────────────────────────────────────────────

const CLUSTER_LAYOUTS: Record<string, { x: number; y: number }[]> = {
  META:        [{ x: 400, y: 20 }],
  KNOWLEDGE:   [{ x: 50, y: 150 }, { x: 200, y: 150 }, { x: 350, y: 150 }, { x: 500, y: 150 }, { x: 650, y: 150 }],
  REASONING:   [{ x: 100, y: 320 }, { x: 300, y: 320 }, { x: 500, y: 320 }, { x: 700, y: 320 }],
  RISK:        [{ x: 150, y: 490 }, { x: 400, y: 490 }, { x: 650, y: 490 }],
  ANALYSIS:    [{ x: 100, y: 650 }, { x: 350, y: 650 }, { x: 600, y: 650 }],
  SIMULATION:  [{ x: 200, y: 800 }, { x: 500, y: 800 }],
  IMPROVEMENT: [{ x: 300, y: 940 }, { x: 550, y: 940 }],
};

function getNodePosition(cluster: string, index: number): { x: number; y: number } {
  const positions = CLUSTER_LAYOUTS[cluster];
  if (positions && index < positions.length) {
    return positions[index];
  }
  // Auto-layout overflow agents
  return { x: 100 + (index % 6) * 150, y: 100 + Math.floor(index / 6) * 120 };
}

// ─────────────────────────────────────────────────────
// MAIN COMPONENT
// ─────────────────────────────────────────────────────

export default function AgentGraph({
  activeAgents,
  completedAgents,
  debatingPairs,
  synthesizing,
  onComplete,
}: AgentGraphProps) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const clusterCounters = useRef<Record<string, number>>({});

  // Build or update nodes as agents change state
  useEffect(() => {
    setNodes((currentNodes) => {
      const existingIds = new Set(currentNodes.map((n) => n.id));
      const newNodes = [...currentNodes];

      // Add new active agents
      for (const agentId of activeAgents) {
        if (!existingIds.has(agentId)) {
          const parts = agentId.split("_");
          const cluster = parts[0]?.toUpperCase() || "KNOWLEDGE";
          const count = (clusterCounters.current[cluster] || 0);
          clusterCounters.current[cluster] = count + 1;

          const pos = getNodePosition(cluster, count);
          newNodes.push({
            id: agentId,
            type: "agentNode",
            position: pos,
            data: {
              label: agentId.replace(/_/g, " "),
              cluster,
              status: "activating",
            } as AgentNodeData,
          });
          existingIds.add(agentId);
        }
      }

      // Update statuses
      return newNodes.map((node) => {
        let status: AgentNodeData["status"] = "idle";
        if (completedAgents.includes(node.id)) {
          status = synthesizing ? "completed" : "completed";
        } else if (activeAgents.includes(node.id)) {
          const isDebating = debatingPairs.some(([a, b]) => a === node.id || b === node.id);
          status = isDebating ? "debating" : "running";
        }
        if (synthesizing && node.id === "meta_synthesizer") {
          status = "synthesizing";
        }
        return { ...node, data: { ...node.data, status } };
      });
    });
  }, [activeAgents, completedAgents, debatingPairs, synthesizing]);

  // Build debate edges
  useEffect(() => {
    const debateEdges: Edge[] = debatingPairs.map(([a, b], i) => ({
      id: `debate-${a}-${b}-${i}`,
      source: a,
      target: b,
      animated: true,
      style: { stroke: "#f59e0b", strokeWidth: 2 },
      markerEnd: { type: MarkerType.Arrow, color: "#f59e0b" },
      markerStart: { type: MarkerType.Arrow, color: "#f59e0b" },
      label: "debating",
      labelStyle: { fill: "#f59e0b", fontSize: 10 },
    }));

    // Build communication edges (meta to active agents)
    const commEdges: Edge[] = activeAgents.slice(0, 10).map((agentId, i) => ({
      id: `comm-meta-${agentId}`,
      source: "meta_controller",
      target: agentId,
      animated: true,
      style: { stroke: "#6366f1", strokeWidth: 1, strokeDasharray: "4 2" },
    }));

    setEdges([...commEdges, ...debateEdges]);
  }, [debatingPairs, activeAgents]);

  return (
    <div className="w-full h-[600px] bg-gray-950 rounded-2xl border border-gray-800 overflow-hidden">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        minZoom={0.3}
        maxZoom={2}
        attributionPosition="bottom-left"
      >
        <Background
          variant={BackgroundVariant.Dots}
          gap={20}
          size={1}
          color="#374151"
        />
        <Controls className="bg-gray-900 border-gray-700" />
        <MiniMap
          style={{ backgroundColor: "#111827", border: "1px solid #374151" }}
          nodeColor={(node) => {
            const colors = CLUSTER_COLORS[(node.data as AgentNodeData).cluster];
            return colors?.border || "#4b5563";
          }}
        />
      </ReactFlow>

      {/* Legend */}
      <div className="absolute bottom-4 right-4 bg-gray-900 border border-gray-700 rounded-xl p-3">
        <p className="text-gray-400 text-xs font-semibold mb-2">Clusters</p>
        {Object.entries(CLUSTER_COLORS).map(([name, colors]) => (
          <div key={name} className="flex items-center gap-2 mb-1">
            <div className="w-3 h-3 rounded-full" style={{ backgroundColor: colors.border }} />
            <span className="text-xs text-gray-400">{name}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
```

---

## INTEGRATION INTO RESULT PAGE

```tsx
// app/analyze/page.tsx (relevant section)

import AgentGraph from "@/components/AgentGraph/AgentGraph";

// During analysis, emit events from backend via WebSocket or SSE
// For polling version:

const [graphState, setGraphState] = useState({
  activeAgents: [],
  completedAgents: [],
  debatingPairs: [],
  synthesizing: false
});

// Update graph state from result
useEffect(() => {
  if (result) {
    setGraphState({
      activeAgents: result.agents_used,
      completedAgents: result.agents_used,
      debatingPairs: [],
      synthesizing: false
    });
  }
}, [result]);

// In JSX:
<AgentGraph
  activeAgents={graphState.activeAgents}
  completedAgents={graphState.completedAgents}
  debatingPairs={graphState.debatingPairs}
  synthesizing={graphState.synthesizing}
/>
```

---

## CONSTRAINTS (NEVER VIOLATE)

| Rule | Detail |
|------|--------|
| React Flow only | Do not replace with D3.js or canvas-based solutions |
| Custom node type | Always use `agentNode` type — never default React Flow nodes |
| Cluster color mapping | Every cluster must have a defined color; never use default grey |
| Debate edges bidirectional | Both `markerEnd` and `markerStart` required for debate edges |
| `fitView` always on | Users must always see all active agents without manual zoom |

---

## RELATED SKILLS

- `deployment/frontend_react/SKILL.md` — this component lives inside the React app
- `core/agent_cluster_architecture/SKILL.md` — cluster definitions used for node coloring
- `reasoning/cross_agent_debate/SKILL.md` — debate events drive bidirectional edge animations
