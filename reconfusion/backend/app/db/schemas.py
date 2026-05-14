"""Pydantic schemas for API request/response validation."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.db.models import JobStatus, Severity


# Workspace schemas
class WorkspaceCreate(BaseModel):
    """Schema for creating a workspace."""
    name: str
    domains: List[str] = []
    ips: List[str] = []
    cidrs: List[str] = []
    org_name: Optional[str] = None
    notes: Optional[str] = None


class WorkspaceUpdate(BaseModel):
    """Schema for updating a workspace."""
    name: Optional[str] = None
    domains: Optional[List[str]] = None
    ips: Optional[List[str]] = None
    cidrs: Optional[List[str]] = None
    org_name: Optional[str] = None
    notes: Optional[str] = None


class WorkspaceAuthorize(BaseModel):
    """Schema for authorizing a workspace."""
    authorization_note: Optional[str] = None


class WorkspaceResponse(BaseModel):
    """Schema for workspace response."""
    id: str
    name: str
    domains: List[str]
    ips: List[str]
    cidrs: List[str]
    org_name: Optional[str]
    notes: Optional[str]
    authorization_timestamp: Optional[datetime]
    authorization_note: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# Job schemas
class JobCreate(BaseModel):
    """Schema for creating a job."""
    module_id: str
    config: Dict[str, Any] = {}


class JobResponse(BaseModel):
    """Schema for job response."""
    id: str
    workspace_id: str
    module_id: str
    status: JobStatus
    config: Dict[str, Any]
    tool_info: Dict[str, Any]
    execution_info: Dict[str, Any]
    started_at: Optional[datetime]
    ended_at: Optional[datetime]
    created_at: datetime
    entities_created: int
    relationships_created: int
    findings_created: int
    
    class Config:
        from_attributes = True


class JobDetailResponse(JobResponse):
    """Schema for detailed job response with logs."""
    stdout_log: Optional[str]
    stderr_log: Optional[str]


# Entity schemas
class EntityResponse(BaseModel):
    """Schema for entity response."""
    id: str
    workspace_id: str
    type: str
    value: str
    attributes: Dict[str, Any]
    source_job_id: Optional[str]
    confidence: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Relationship schemas
class RelationshipResponse(BaseModel):
    """Schema for relationship response."""
    id: str
    workspace_id: str
    type: str
    from_entity_id: str
    to_entity_id: str
    attributes: Dict[str, Any]
    confidence: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# Finding schemas
class FindingResponse(BaseModel):
    """Schema for finding response."""
    id: str
    workspace_id: str
    job_id: Optional[str]
    category: str
    severity: Severity
    title: str
    description: Optional[str]
    evidence_refs: List[str]
    user_notes: Optional[str]
    attributes: Dict[str, Any]
    created_at: datetime
    
    class Config:
        from_attributes = True


class FindingUpdate(BaseModel):
    """Schema for updating a finding."""
    user_notes: Optional[str] = None


# Artifact schemas
class ArtifactResponse(BaseModel):
    """Schema for artifact response."""
    id: str
    job_id: str
    filename: str
    path: str
    sha256: Optional[str]
    size: Optional[int]
    mime_type: Optional[str]
    created_at: datetime
    
    class Config:
        from_attributes = True


# Audit log schemas
class AuditLogResponse(BaseModel):
    """Schema for audit log response."""
    id: str
    workspace_id: str
    timestamp: datetime
    action: str
    details: Dict[str, Any]
    
    class Config:
        from_attributes = True


# Graph data schemas
class GraphNode(BaseModel):
    """Schema for graph node."""
    id: str
    type: str
    label: str
    attributes: Dict[str, Any]


class GraphEdge(BaseModel):
    """Schema for graph edge."""
    id: str
    source: str
    target: str
    type: str
    attributes: Dict[str, Any]


class GraphData(BaseModel):
    """Schema for graph data."""
    nodes: List[GraphNode]
    edges: List[GraphEdge]


# Report schemas
class ReportGenerate(BaseModel):
    """Schema for report generation request."""
    include_artifacts: bool = True
    include_raw_data: bool = False


class ReportResponse(BaseModel):
    """Schema for report response."""
    id: str
    workspace_id: str
    format: str  # pdf, markdown, json
    filename: str
    path: str
    size: int
    created_at: datetime
