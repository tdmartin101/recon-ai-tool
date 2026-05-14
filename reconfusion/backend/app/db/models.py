"""Database models."""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Boolean, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum

from app.db.database import Base


class JobStatus(str, enum.Enum):
    """Job status enumeration."""
    QUEUED = "queued"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELED = "canceled"


class Severity(str, enum.Enum):
    """Finding severity enumeration."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class Workspace(Base):
    """Workspace model."""
    __tablename__ = "workspaces"
    
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    domains = Column(JSON, default=list)  # List of domain strings
    ips = Column(JSON, default=list)  # List of IP/CIDR strings
    cidrs = Column(JSON, default=list)  # List of CIDR strings
    org_name = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    authorization_timestamp = Column(DateTime, nullable=True)
    authorization_note = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    jobs = relationship("Job", back_populates="workspace", cascade="all, delete-orphan")
    entities = relationship("Entity", back_populates="workspace", cascade="all, delete-orphan")
    relationships = relationship("EntityRelationship", back_populates="workspace", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="workspace", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="workspace", cascade="all, delete-orphan")


class Job(Base):
    """Job model."""
    __tablename__ = "jobs"
    
    id = Column(String, primary_key=True)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=False)
    module_id = Column(String, nullable=False)
    status = Column(SQLEnum(JobStatus), default=JobStatus.QUEUED)
    config = Column(JSON, default=dict)  # Job configuration
    tool_info = Column(JSON, default=dict)  # Tool name, version, container image
    execution_info = Column(JSON, default=dict)  # Command, exit code, duration
    stdout_log = Column(Text, nullable=True)
    stderr_log = Column(Text, nullable=True)
    started_at = Column(DateTime, nullable=True)
    ended_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    
    # Statistics
    entities_created = Column(Integer, default=0)
    relationships_created = Column(Integer, default=0)
    findings_created = Column(Integer, default=0)
    
    # Relationships
    workspace = relationship("Workspace", back_populates="jobs")
    artifacts = relationship("Artifact", back_populates="job", cascade="all, delete-orphan")
    findings = relationship("Finding", back_populates="job", cascade="all, delete-orphan")


class Entity(Base):
    """Entity model (normalized reconnaissance findings)."""
    __tablename__ = "entities"
    
    id = Column(String, primary_key=True)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=False)
    type = Column(String, nullable=False)  # IP, Domain, Subdomain, Port, Service, etc.
    value = Column(String, nullable=False)  # The actual value
    attributes = Column(JSON, default=dict)  # Additional attributes
    source_job_id = Column(String, ForeignKey("jobs.id"), nullable=True)
    confidence = Column(Integer, default=100)  # 0-100
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    workspace = relationship("Workspace", back_populates="entities")
    outgoing_relationships = relationship(
        "EntityRelationship",
        foreign_keys="EntityRelationship.from_entity_id",
        back_populates="from_entity",
        cascade="all, delete-orphan"
    )
    incoming_relationships = relationship(
        "EntityRelationship",
        foreign_keys="EntityRelationship.to_entity_id",
        back_populates="to_entity",
        cascade="all, delete-orphan"
    )


class EntityRelationship(Base):
    """Relationship between entities."""
    __tablename__ = "entity_relationships"
    
    id = Column(String, primary_key=True)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=False)
    type = Column(String, nullable=False)  # RESOLVES_TO, HAS_PORT, RUNS_SERVICE, etc.
    from_entity_id = Column(String, ForeignKey("entities.id"), nullable=False)
    to_entity_id = Column(String, ForeignKey("entities.id"), nullable=False)
    attributes = Column(JSON, default=dict)
    confidence = Column(Integer, default=100)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    workspace = relationship("Workspace", back_populates="relationships")
    from_entity = relationship("Entity", foreign_keys=[from_entity_id], back_populates="outgoing_relationships")
    to_entity = relationship("Entity", foreign_keys=[to_entity_id], back_populates="incoming_relationships")


class Finding(Base):
    """Finding model (security findings, discoveries, observations)."""
    __tablename__ = "findings"
    
    id = Column(String, primary_key=True)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=False)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=True)
    category = Column(String, nullable=False)  # Web, Network, OSINT, etc.
    severity = Column(SQLEnum(Severity), default=Severity.INFO)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    evidence_refs = Column(JSON, default=list)  # References to artifacts/entities
    user_notes = Column(Text, nullable=True)  # User annotations
    attributes = Column(JSON, default=dict)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    workspace = relationship("Workspace", back_populates="findings")
    job = relationship("Job", back_populates="findings")


class Artifact(Base):
    """Artifact model (files produced by jobs)."""
    __tablename__ = "artifacts"
    
    id = Column(String, primary_key=True)
    job_id = Column(String, ForeignKey("jobs.id"), nullable=False)
    filename = Column(String, nullable=False)
    path = Column(String, nullable=False)  # Relative path from artifacts root
    sha256 = Column(String, nullable=True)
    size = Column(Integer, nullable=True)  # Size in bytes
    mime_type = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    
    # Relationships
    job = relationship("Job", back_populates="artifacts")


class AuditLog(Base):
    """Audit log model (authorization and actions tracking)."""
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True)
    workspace_id = Column(String, ForeignKey("workspaces.id"), nullable=False)
    timestamp = Column(DateTime, server_default=func.now())
    action = Column(String, nullable=False)  # AUTHORIZE, CREATE_JOB, etc.
    details = Column(JSON, default=dict)
    
    # Relationships
    workspace = relationship("Workspace", back_populates="audit_logs")
