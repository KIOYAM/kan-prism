from sqlalchemy import Column, String, Float, Integer, Text, JSON, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from kan_prism.db.connection import Base

class LedgerModel(Base):
    __tablename__ = "ledger"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.uuid_generate_v4())
    run_id = Column(UUID(as_uuid=True), nullable=False, unique=True)
    input_text = Column(Text, nullable=False)
    input_hash = Column(String, nullable=False)
    source = Column(String, server_default='api')
    user_id = Column(UUID(as_uuid=True), nullable=True)
    status = Column(String, server_default='open')
    opened_at = Column(DateTime(timezone=True), server_default=func.now())
    closed_at = Column(DateTime(timezone=True))
    confidence_score = Column(Float)
    risk_score = Column(Float)
    feasibility_score = Column(Float)
    final_synthesis = Column(Text)
    final_output_json = Column(JSONB)
    agents_selected = Column(Integer)
    agents_completed = Column(Integer)
    agents_failed = Column(Integer)
    processing_time_ms = Column(Integer)
    gemini_calls = Column(Integer)
    intent_domain = Column(String)

class AgentRunLogModel(Base):
    __tablename__ = "agent_run_log"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.uuid_generate_v4())
    run_id = Column(UUID(as_uuid=True), nullable=False)
    agent_name = Column(String, nullable=False)
    cluster = Column(String, nullable=False)
    status = Column(String, nullable=False)
    raw_output = Column(Text)
    structured_output = Column(JSONB)
    relevance_score = Column(Float)
    quality_score = Column(Float)
    confidence = Column(Float)
    execution_ms = Column(Integer)
    prompt_tokens = Column(Integer)
    error_message = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class KnowledgeGapModel(Base):
    __tablename__ = "knowledge_gaps"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.uuid_generate_v4())
    run_id = Column(UUID(as_uuid=True), nullable=False)
    gap_description = Column(Text, nullable=False)
    cluster = Column(String)
    severity = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class MetaLearningModel(Base):
    __tablename__ = "meta_learning"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default=func.uuid_generate_v4())
    run_id = Column(UUID(as_uuid=True), nullable=False)
    domain = Column(String)
    agents_used = Column(JSONB) # Array of strings
    quality_score = Column(Float)
    processing_ms = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
