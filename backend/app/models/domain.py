from datetime import datetime, timezone
import enum
from sqlalchemy import Column, Integer, BigInteger, String, Enum, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from app.db.base import Base

def utcnow():
    return datetime.now(timezone.utc)

class AgentRunStatus(str, enum.Enum):
    RECEIVED = "RECEIVED"
    CLONING_REPOSITORY = "CLONING_REPOSITORY"
    SCANNING_REPOSITORY = "SCANNING_REPOSITORY"
    ANALYZING_ISSUE = "ANALYZING_ISSUE"
    PLANNING = "PLANNING"
    PLAN_READY = "PLAN_READY"
    FAILED = "FAILED"

class Repository(Base):
    __tablename__ = "repositories"
    
    id = Column(Integer, primary_key=True, index=True)
    github_id = Column(BigInteger, unique=True, index=True)
    owner = Column(String)
    name = Column(String)
    full_name = Column(String, unique=True)
    clone_url = Column(String)
    created_at = Column(DateTime, default=utcnow)
    
    issues = relationship("Issue", back_populates="repository")

class Issue(Base):
    __tablename__ = "issues"
    
    id = Column(Integer, primary_key=True, index=True)
    github_issue_id = Column(BigInteger, unique=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id"))
    title = Column(String)
    body = Column(Text)
    state = Column(String)
    labels = Column(JSON, default=list)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
    
    repository = relationship("Repository", back_populates="issues")
    agent_runs = relationship("AgentRun", back_populates="issue")

class AgentRun(Base):
    __tablename__ = "agent_runs"
    
    id = Column(Integer, primary_key=True, index=True)
    issue_id = Column(Integer, ForeignKey("issues.id"))
    status = Column(Enum(AgentRunStatus), default=AgentRunStatus.RECEIVED)
    current_step = Column(String, nullable=True)
    issue_analysis = Column(JSON, nullable=True)
    solution_plan = Column(JSON, nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=utcnow)
    updated_at = Column(DateTime, default=utcnow, onupdate=utcnow)
    
    issue = relationship("Issue", back_populates="agent_runs")
