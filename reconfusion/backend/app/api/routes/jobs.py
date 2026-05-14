"""Job API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.db.database import get_db
from app.db.models import Job, Artifact
from app.db.schemas import (
    JobCreate,
    JobResponse,
    JobDetailResponse,
    ArtifactResponse
)
from app.core.authz import AuthorizationService
from app.jobs.queue import enqueue_job, cancel_job

router = APIRouter()


@router.post("/workspaces/{workspace_id}/jobs", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    workspace_id: str,
    job_data: JobCreate,
    db: Session = Depends(get_db)
):
    """
    Create and enqueue a new job.
    Requires workspace authorization.
    """
    # Check authorization
    AuthorizationService.check_authorization(db, workspace_id)
    
    # Enqueue job
    job_id = enqueue_job(
        db=db,
        workspace_id=workspace_id,
        module_id=job_data.module_id,
        config=job_data.config
    )
    
    # Return created job
    job = db.query(Job).filter(Job.id == job_id).first()
    return job


@router.get("/workspaces/{workspace_id}/jobs", response_model=List[JobResponse])
async def list_jobs(
    workspace_id: str,
    status: Optional[str] = None,
    module_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List jobs for a workspace with optional filters."""
    query = db.query(Job).filter(Job.workspace_id == workspace_id)
    
    if status:
        query = query.filter(Job.status == status)
    
    if module_id:
        query = query.filter(Job.module_id == module_id)
    
    jobs = query.order_by(Job.created_at.desc()).offset(skip).limit(limit).all()
    return jobs


@router.get("/jobs/{job_id}", response_model=JobDetailResponse)
async def get_job(
    job_id: str,
    db: Session = Depends(get_db)
):
    """Get detailed job information including logs."""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )
    
    return job


@router.get("/jobs/{job_id}/artifacts", response_model=List[ArtifactResponse])
async def list_job_artifacts(
    job_id: str,
    db: Session = Depends(get_db)
):
    """List artifacts produced by a job."""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )
    
    artifacts = db.query(Artifact).filter(Artifact.job_id == job_id).all()
    return artifacts


@router.post("/jobs/{job_id}/cancel")
async def cancel_job_endpoint(
    job_id: str,
    db: Session = Depends(get_db)
):
    """Cancel a running or queued job."""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Job {job_id} not found"
        )
    
    if job.status not in ["queued", "running"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel job with status: {job.status}"
        )
    
    success = cancel_job(job_id)
    
    if success:
        return {"message": f"Job {job_id} cancelled successfully"}
    else:
        return {"message": f"Job {job_id} cancellation requested (may complete before cancellation)"}
