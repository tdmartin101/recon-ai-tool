"""Upload API routes for PCAP and wireless files."""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
import os
import uuid

from app.db.database import get_db
from app.config import settings
from app.core.authz import AuthorizationService

router = APIRouter()


@router.post("/workspaces/{workspace_id}/upload/pcap")
async def upload_pcap(
    workspace_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a PCAP file for analysis."""
    # Check authorization
    AuthorizationService.check_authorization(db, workspace_id)
    
    # Validate file extension
    if not file.filename.endswith(('.pcap', '.pcapng', '.cap')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Must be .pcap, .pcapng, or .cap"
        )
    
    # Create upload directory
    upload_dir = os.path.join(settings.ARTIFACTS_PATH, workspace_id, "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_id = uuid.uuid4().hex[:16]
    file_ext = os.path.splitext(file.filename)[1]
    save_path = os.path.join(upload_dir, f"pcap_{file_id}{file_ext}")
    
    # Save file
    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Enqueue PCAP analysis job
    from app.jobs.queue import enqueue_job
    
    job_id = enqueue_job(
        db=db,
        workspace_id=workspace_id,
        module_id="pcap_analyze",
        config={
            "pcap_path": save_path,
            "original_filename": file.filename
        }
    )
    
    return {
        "message": "PCAP file uploaded and analysis job enqueued",
        "file_id": file_id,
        "job_id": job_id
    }


@router.post("/workspaces/{workspace_id}/upload/wireless")
async def upload_wireless(
    workspace_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """Upload a wireless scan file (Kismet logs or PCAP) for analysis."""
    # Check authorization
    AuthorizationService.check_authorization(db, workspace_id)
    
    # Validate file extension
    valid_extensions = ('.pcap', '.pcapng', '.kismet', '.netxml', '.csv', '.log')
    if not file.filename.endswith(valid_extensions):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type. Must be one of: {', '.join(valid_extensions)}"
        )
    
    # Create upload directory
    upload_dir = os.path.join(settings.ARTIFACTS_PATH, workspace_id, "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename
    file_id = uuid.uuid4().hex[:16]
    file_ext = os.path.splitext(file.filename)[1]
    save_path = os.path.join(upload_dir, f"wireless_{file_id}{file_ext}")
    
    # Save file
    with open(save_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # Enqueue wireless analysis job
    from app.jobs.queue import enqueue_job
    
    job_id = enqueue_job(
        db=db,
        workspace_id=workspace_id,
        module_id="wireless_import",
        config={
            "file_path": save_path,
            "original_filename": file.filename,
            "file_type": file_ext.lstrip('.')
        }
    )
    
    return {
        "message": "Wireless file uploaded and analysis job enqueued",
        "file_id": file_id,
        "job_id": job_id
    }
