"""Workspace API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import uuid

from app.db.database import get_db
from app.db.models import Workspace
from app.db.schemas import (
    WorkspaceCreate,
    WorkspaceUpdate,
    WorkspaceAuthorize,
    WorkspaceResponse
)
from app.core.authz import AuthorizationService

router = APIRouter()


@router.post("/workspaces", response_model=WorkspaceResponse, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    workspace_data: WorkspaceCreate,
    db: Session = Depends(get_db)
):
    """Create a new workspace."""
    workspace = Workspace(
        id=f"ws_{uuid.uuid4().hex[:16]}",
        name=workspace_data.name,
        domains=workspace_data.domains,
        ips=workspace_data.ips,
        cidrs=workspace_data.cidrs,
        org_name=workspace_data.org_name,
        notes=workspace_data.notes
    )
    
    db.add(workspace)
    db.commit()
    db.refresh(workspace)
    
    return workspace


@router.get("/workspaces", response_model=List[WorkspaceResponse])
async def list_workspaces(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all workspaces."""
    workspaces = db.query(Workspace).offset(skip).limit(limit).all()
    return workspaces


@router.get("/workspaces/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(
    workspace_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific workspace."""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workspace {workspace_id} not found"
        )
    
    return workspace


@router.patch("/workspaces/{workspace_id}", response_model=WorkspaceResponse)
async def update_workspace(
    workspace_id: str,
    workspace_data: WorkspaceUpdate,
    db: Session = Depends(get_db)
):
    """Update a workspace."""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workspace {workspace_id} not found"
        )
    
    # Update fields if provided
    update_data = workspace_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(workspace, field, value)
    
    db.commit()
    db.refresh(workspace)
    
    return workspace


@router.post("/workspaces/{workspace_id}/authorize", response_model=WorkspaceResponse)
async def authorize_workspace(
    workspace_id: str,
    auth_data: WorkspaceAuthorize,
    db: Session = Depends(get_db)
):
    """
    Record authorization for a workspace.
    This is required before any reconnaissance jobs can be run.
    """
    workspace = AuthorizationService.record_authorization(
        db=db,
        workspace_id=workspace_id,
        authorization_note=auth_data.authorization_note
    )
    
    return workspace


@router.delete("/workspaces/{workspace_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_workspace(
    workspace_id: str,
    db: Session = Depends(get_db)
):
    """Delete a workspace and all associated data."""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    
    if not workspace:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Workspace {workspace_id} not found"
        )
    
    db.delete(workspace)
    db.commit()
    
    return None


@router.post("/workspaces/{workspace_id}/run-recommended")
async def run_recommended_recon(
    workspace_id: str,
    db: Session = Depends(get_db)
):
    """
    Run recommended reconnaissance modules in sequence.
    This is a convenience endpoint that chains multiple jobs.
    """
    # Check authorization first
    AuthorizationService.check_authorization(db, workspace_id)
    
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    AuthorizationService.validate_scope(workspace)
    
    from app.jobs.queue import enqueue_job
    
    job_ids = []
    
    # Module sequence with configurations
    recommended_modules = [
        {
            "module_id": "dns_interrogation",
            "config": {
                "targets": workspace.domains,
                "record_types": ["A", "AAAA", "CNAME", "MX", "TXT", "NS"]
            }
        },
        {
            "module_id": "amass_enum",
            "config": {
                "domains": workspace.domains,
                "passive": True
            }
        },
        {
            "module_id": "nmap_scan",
            "config": {
                "targets": workspace.ips + workspace.cidrs,
                "profile": "standard"
            }
        }
    ]
    
    for module_config in recommended_modules:
        # Skip if no targets for this module
        if module_config["module_id"] == "dns_interrogation" and not workspace.domains:
            continue
        if module_config["module_id"] == "nmap_scan" and not (workspace.ips or workspace.cidrs):
            continue
        
        job_id = enqueue_job(
            db=db,
            workspace_id=workspace_id,
            module_id=module_config["module_id"],
            config=module_config["config"]
        )
        job_ids.append(job_id)
    
    return {
        "message": f"Enqueued {len(job_ids)} recommended reconnaissance jobs",
        "job_ids": job_ids
    }
