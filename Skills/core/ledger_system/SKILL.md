---
name: ledger-system
description: >
  The AMADIS Ledger System — immutable run-by-run audit trail. Every build session,
  agent execution, code change, and error is recorded. Read this skill when 
  implementing the ledger, writing ledger entries, or querying run history.
  The ledger is the first thing new AI agents read. Always read MASTER_SKILL.md first.
---

# Ledger System
## Skill: core/ledger_system

**Prerequisites:** `MASTER_SKILL.md`
**Used by:** Every skill — ledger entries are MANDATORY
**References:** `integration/database_schema`

---

## 1. PURPOSE

The Ledger is an append-only, immutable audit trail that tracks:
- Every pipeline run (what happened, what agents ran, what changed)
- Every code change (which AI agent made it, what file, what diff)
- Every error (what failed, why, how it was fixed)
- Agent performance over time
- Prompt evolution history

When a new AI session starts building AMADIS, the **FIRST thing it reads is the ledger**.
This gives it full context on the current system state without needing to re-analyze the codebase.

---

## 2. LEDGER ENTRY SCHEMA

```python
@dataclass
class LedgerEntry:
    # Identity
    entry_id: str              # UUID
    run_id: str                # Parent run this entry belongs to
    entry_type: LedgerEntryType  # See enum below
    
    # Timing
    timestamp: str             # ISO 8601 UTC
    duration_ms: int | None    # How long this step took
    
    # Content
    description: str           # Human-readable description of what happened
    details: dict              # Structured details (type-specific)
    
    # Agent context
    ai_agent_id: str | None    # Which AI agent (Anthropic/Gemini) made this entry
    amadis_agent_ids: list[str]  # Which AMADIS agents were involved
    
    # Code changes (for code modification entries)
    files_modified: list[FileChange] | None
    
    # Error tracking
    error_type: str | None
    error_message: str | None
    error_resolved: bool = False
    resolution: str | None = None
    
    # Quality
    output_quality_score: float | None  # 0.0-1.0
    

class LedgerEntryType(Enum):
    RUN_OPEN = "run_open"           # New pipeline run started
    RUN_CLOSE = "run_close"         # Pipeline run completed
    AGENT_EXECUTED = "agent_executed"  # Single agent ran
    CODE_MODIFIED = "code_modified"    # Code file was changed
    ERROR_OCCURRED = "error_occurred"  # Something failed
    ERROR_RESOLVED = "error_resolved"  # Error was fixed
    PROMPT_EVOLVED = "prompt_evolved"  # Agent prompt was updated
    AGENT_CREATED = "agent_created"    # New dynamic agent was created
    AGENT_DELETED = "agent_deleted"    # Agent was removed (too many failures)
    DB_MIGRATION = "db_migration"      # Database schema change
    DEPLOYMENT_EVENT = "deployment_event"  # Deployment action


@dataclass
class FileChange:
    file_path: str
    change_type: str  # created, modified, deleted
    lines_added: int
    lines_removed: int
    diff_summary: str  # Brief description of what changed
```

---

## 3. LEDGER SYSTEM CLASS

```python
class LedgerSystem:
    """
    Manages all ledger entries. Thread-safe, async-compatible.
    Writes are non-blocking (fire-and-forget with queue).
    Reads are synchronous (always fresh).
    """
    
    def __init__(self, db: DatabaseConnection):
        self.db = db
        self._write_queue: asyncio.Queue = asyncio.Queue()
        self._write_task: asyncio.Task | None = None
    
    async def start(self):
        """Start background write worker"""
        self._write_task = asyncio.create_task(self._write_worker())
    
    async def _write_worker(self):
        """Drain the write queue continuously"""
        while True:
            entry = await self._write_queue.get()
            try:
                await self._persist(entry)
            except Exception as e:
                # Never let ledger failures crash the main pipeline
                print(f"LEDGER WRITE FAILED: {e}")
            self._write_queue.task_done()
    
    async def open_run(self, user_input: UserInput) -> str:
        """
        Create a new run in the ledger.
        Called at the START of every pipeline execution.
        Returns run_id.
        """
        run_id = str(uuid.uuid4())
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.RUN_OPEN,
            timestamp=datetime.utcnow().isoformat(),
            description=f"Pipeline run started for query: {user_input.text[:100]}",
            details={
                "raw_input": user_input.text,
                "user_id": user_input.user_id,
                "session_id": user_input.session_id,
                "input_length": len(user_input.text),
                "form_data_provided": user_input.form_data is not None
            },
            ai_agent_id=None,
            amadis_agent_ids=[]
        )
        
        await self._write_queue.put(entry)
        return run_id
    
    async def close_run(
        self, 
        run_id: str, 
        output: SystemOutput
    ) -> None:
        """
        Close a run entry with final results.
        Called at the END of every pipeline execution.
        """
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.RUN_CLOSE,
            timestamp=datetime.utcnow().isoformat(),
            description=f"Pipeline run completed. Score: {output.confidence_score:.2f}",
            details={
                "agents_executed": output.agents_executed,
                "agents_successful": output.agents_successful,
                "total_duration_ms": output.total_duration_ms,
                "gemini_calls_total": output.gemini_calls_total,
                "tokens_used_total": output.tokens_used_total,
                "confidence_score": output.confidence_score,
                "risk_score": output.risk_score,
                "debate_rounds": output.debate_rounds_completed,
                "critic_loops": output.critic_loop_iterations,
                "output_word_count": len(output.final_text.split())
            },
            output_quality_score=output.confidence_score,
            amadis_agent_ids=output.agents_executed
        )
        
        await self._write_queue.put(entry)
    
    async def record_agent_execution(
        self,
        run_id: str,
        agent: AgentDefinition,
        output: AgentOutput,
        duration_ms: int
    ) -> None:
        """Record individual agent execution"""
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.AGENT_EXECUTED,
            timestamp=datetime.utcnow().isoformat(),
            duration_ms=duration_ms,
            description=f"Agent {agent.name} executed",
            details={
                "agent_id": agent.agent_id,
                "agent_cluster": agent.cluster.value,
                "confidence_score": output.confidence_score,
                "key_findings_count": len(output.key_findings),
                "risks_identified_count": len(output.risks_identified),
                "data_gaps_count": len(output.data_gaps),
                "gemini_calls": output.gemini_calls_made,
                "tokens": output.tokens_used
            },
            amadis_agent_ids=[agent.agent_id],
            output_quality_score=output.confidence_score
        )
        
        await self._write_queue.put(entry)
    
    async def record_error(
        self, 
        run_id: str,
        error: Exception,
        context: str = ""
    ) -> str:
        """Record an error. Returns error_entry_id for later resolution."""
        
        error_id = str(uuid.uuid4())
        
        entry = LedgerEntry(
            entry_id=error_id,
            run_id=run_id,
            entry_type=LedgerEntryType.ERROR_OCCURRED,
            timestamp=datetime.utcnow().isoformat(),
            description=f"Error in {context}: {type(error).__name__}",
            details={"context": context, "traceback": traceback.format_exc()},
            error_type=type(error).__name__,
            error_message=str(error),
            error_resolved=False
        )
        
        await self._write_queue.put(entry)
        return error_id
    
    async def record_error_resolution(
        self,
        error_entry_id: str,
        resolution: str,
        ai_agent_id: str
    ) -> None:
        """Mark an error as resolved with explanation"""
        
        await self.db.execute("""
            UPDATE ledger_entries
            SET error_resolved = true, resolution = $1, 
                resolved_by = $2, resolved_at = $3
            WHERE entry_id = $4
        """, resolution, ai_agent_id, datetime.utcnow().isoformat(), error_entry_id)
    
    async def record_code_change(
        self,
        run_id: str,
        files: list[FileChange],
        ai_agent_id: str,
        reason: str
    ) -> None:
        """Record code modifications made during a build session"""
        
        entry = LedgerEntry(
            entry_id=str(uuid.uuid4()),
            run_id=run_id,
            entry_type=LedgerEntryType.CODE_MODIFIED,
            timestamp=datetime.utcnow().isoformat(),
            description=f"{ai_agent_id} modified {len(files)} files: {reason}",
            details={
                "reason": reason,
                "files_changed": len(files),
                "total_lines_added": sum(f.lines_added for f in files),
                "total_lines_removed": sum(f.lines_removed for f in files)
            },
            ai_agent_id=ai_agent_id,
            files_modified=files
        )
        
        await self._write_queue.put(entry)
    
    async def get_recent_runs(self, limit: int = 10) -> list[dict]:
        """Retrieve recent run summaries for new AI session context"""
        
        rows = await self.db.fetch("""
            SELECT 
                le_open.run_id,
                le_open.timestamp as started_at,
                le_open.details->'raw_input' as query,
                le_close.details->'confidence_score' as confidence,
                le_close.details->'agents_executed' as agents_count,
                le_close.details->'total_duration_ms' as duration_ms,
                COUNT(le_err.entry_id) as error_count
            FROM ledger_entries le_open
            LEFT JOIN ledger_entries le_close ON le_close.run_id = le_open.run_id 
                AND le_close.entry_type = 'run_close'
            LEFT JOIN ledger_entries le_err ON le_err.run_id = le_open.run_id
                AND le_err.entry_type = 'error_occurred'
            WHERE le_open.entry_type = 'run_open'
            GROUP BY le_open.run_id, le_open.timestamp, le_open.details, 
                     le_close.details
            ORDER BY le_open.timestamp DESC
            LIMIT $1
        """, limit)
        
        return [dict(row) for row in rows]
    
    async def get_unresolved_errors(self) -> list[dict]:
        """Get all unresolved errors — first thing new AI session should check"""
        
        rows = await self.db.fetch("""
            SELECT entry_id, run_id, timestamp, error_type, 
                   error_message, details
            FROM ledger_entries
            WHERE entry_type = 'error_occurred'
              AND error_resolved = false
            ORDER BY timestamp DESC
        """)
        
        return [dict(row) for row in rows]
    
    async def generate_session_summary(self) -> str:
        """
        Generate a human-readable summary for new AI sessions.
        This is what the next AI agent reads first.
        """
        
        recent = await self.get_recent_runs(5)
        errors = await self.get_unresolved_errors()
        
        summary = f"""=== AMADIS LEDGER SUMMARY ===
Generated: {datetime.utcnow().isoformat()}

RECENT RUNS ({len(recent)}):
"""
        for run in recent:
            summary += f"""
  Run {run['run_id'][:8]}...
    Query: {str(run.get('query', ''))[:80]}
    Confidence: {run.get('confidence', 'N/A')}
    Agents: {run.get('agents_count', 'N/A')}
    Duration: {run.get('duration_ms', 0)}ms
    Errors: {run.get('error_count', 0)}
"""
        
        if errors:
            summary += f"\nUNRESOLVED ERRORS ({len(errors)}):\n"
            for err in errors:
                summary += f"  [{err['error_type']}] {err['error_message']}\n"
        else:
            summary += "\nNO UNRESOLVED ERRORS ✓\n"
        
        return summary
```

---

## 4. LEDGER DATABASE SCHEMA

```sql
-- See: integration/database_schema for full schema
CREATE TABLE ledger_entries (
    entry_id        UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    run_id          UUID NOT NULL REFERENCES pipeline_runs(run_id),
    entry_type      VARCHAR(50) NOT NULL,
    timestamp       TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    duration_ms     INTEGER,
    description     TEXT NOT NULL,
    details         JSONB,
    ai_agent_id     VARCHAR(100),
    amadis_agent_ids TEXT[] DEFAULT ARRAY[]::TEXT[],
    files_modified  JSONB,
    error_type      VARCHAR(200),
    error_message   TEXT,
    error_resolved  BOOLEAN DEFAULT FALSE,
    resolution      TEXT,
    resolved_by     VARCHAR(100),
    resolved_at     TIMESTAMPTZ,
    output_quality_score FLOAT
);

CREATE INDEX idx_ledger_run_id ON ledger_entries(run_id);
CREATE INDEX idx_ledger_entry_type ON ledger_entries(entry_type);
CREATE INDEX idx_ledger_timestamp ON ledger_entries(timestamp DESC);
CREATE INDEX idx_ledger_unresolved_errors ON ledger_entries(error_resolved) 
    WHERE entry_type = 'error_occurred' AND error_resolved = FALSE;
```

---

## 5. CROSS-REFERENCES

- For DB schema → `integration/database_schema`
- Used by → Every single skill (ledger entries are mandatory per CONSTRAINT-004)
- For agent performance data → `memory/agent_evolution_system`
- For run coordination → `core/meta_controller`
