"""Findings API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.db.models import Finding, Entity, EntityRelationship
from app.db.schemas import (
    FindingResponse,
    FindingUpdate,
    EntityResponse,
    RelationshipResponse,
    GraphData,
    GraphNode,
    GraphEdge
)

router = APIRouter()


@router.get("/workspaces/{workspace_id}/findings", response_model=List[FindingResponse])
async def list_findings(
    workspace_id: str,
    category: Optional[str] = None,
    severity: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List findings for a workspace with optional filters."""
    query = db.query(Finding).filter(Finding.workspace_id == workspace_id)
    
    if category:
        query = query.filter(Finding.category == category)
    
    if severity:
        query = query.filter(Finding.severity == severity)
    
    findings = query.order_by(Finding.created_at.desc()).offset(skip).limit(limit).all()
    return findings


@router.get("/findings/{finding_id}", response_model=FindingResponse)
async def get_finding(
    finding_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific finding."""
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    
    if not finding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Finding {finding_id} not found"
        )
    
    return finding


@router.patch("/findings/{finding_id}", response_model=FindingResponse)
async def update_finding(
    finding_id: str,
    finding_data: FindingUpdate,
    db: Session = Depends(get_db)
):
    """Update a finding (e.g., add user notes)."""
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    
    if not finding:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Finding {finding_id} not found"
        )
    
    if finding_data.user_notes is not None:
        finding.user_notes = finding_data.user_notes
    
    db.commit()
    db.refresh(finding)
    
    return finding


@router.get("/workspaces/{workspace_id}/entities", response_model=List[EntityResponse])
async def list_entities(
    workspace_id: str,
    type: Optional[str] = None,
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    """List entities for a workspace with optional type filter."""
    query = db.query(Entity).filter(Entity.workspace_id == workspace_id)
    
    if type:
        query = query.filter(Entity.type == type)
    
    entities = query.order_by(Entity.created_at.desc()).offset(skip).limit(limit).all()
    return entities


@router.get("/workspaces/{workspace_id}/relationships", response_model=List[RelationshipResponse])
async def list_relationships(
    workspace_id: str,
    type: Optional[str] = None,
    skip: int = 0,
    limit: int = 1000,
    db: Session = Depends(get_db)
):
    """List relationships for a workspace with optional type filter."""
    query = db.query(EntityRelationship).filter(EntityRelationship.workspace_id == workspace_id)
    
    if type:
        query = query.filter(EntityRelationship.type == type)
    
    relationships = query.offset(skip).limit(limit).all()
    return relationships


@router.get("/workspaces/{workspace_id}/graph", response_model=GraphData)
async def get_graph_data(
    workspace_id: str,
    db: Session = Depends(get_db)
):
    """Get graph visualization data for a workspace."""
    # Get all entities
    entities = db.query(Entity).filter(Entity.workspace_id == workspace_id).all()
    
    # Get all relationships
    relationships = db.query(EntityRelationship).filter(
        EntityRelationship.workspace_id == workspace_id
    ).all()
    
    # Convert to graph format
    nodes = [
        GraphNode(
            id=entity.id,
            type=entity.type,
            label=entity.value,
            attributes=entity.attributes
        )
        for entity in entities
    ]
    
    edges = [
        GraphEdge(
            id=rel.id,
            source=rel.from_entity_id,
            target=rel.to_entity_id,
            type=rel.type,
            attributes=rel.attributes
        )
        for rel in relationships
    ]
    
    return GraphData(nodes=nodes, edges=edges)
