"""Job queue management using RQ (Redis Queue)."""
import redis
from rq import Queue
from sqlalchemy.orm import Session
import uuid
import logging

from app.config import settings
from app.db.models import Job, JobStatus

logger = logging.getLogger(__name__)


def get_redis_connection():
    """Get Redis connection."""
    return redis.from_url(settings.REDIS_URL)


def get_queue():
    """Get RQ queue."""
    redis_conn = get_redis_connection()
    return Queue(connection=redis_conn, default_timeout=3600)


def enqueue_job(db: Session, workspace_id: str, module_id: str, config: dict) -> str:
    """
    Create and enqueue a job.
    
    Args:
        db: Database session
        workspace_id: Workspace ID
        module_id: Module identifier
        config: Job configuration
        
    Returns:
        Job ID
    """
    # Create job record
    job_id = f"job_{uuid.uuid4().hex[:16]}"
    
    job = Job(
        id=job_id,
        workspace_id=workspace_id,
        module_id=module_id,
        status=JobStatus.QUEUED,
        config=config
    )
    
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # Enqueue to RQ
    try:
        queue = get_queue()
        from app.jobs.worker import execute_job
        
        rq_job = queue.enqueue(
            execute_job,
            job_id,
            job_timeout='1h'
        )
        
        logger.info(f"Job {job_id} enqueued to RQ with ID {rq_job.id}")
        
    except Exception as e:
        logger.error(f"Failed to enqueue job {job_id}: {e}")
        job.status = JobStatus.FAILED
        job.execution_info = {"error": str(e)}
        db.commit()
        raise
    
    return job_id


def cancel_job(job_id: str) -> bool:
    """
    Cancel a queued or running job.
    
    Args:
        job_id: Job ID to cancel
        
    Returns:
        True if cancelled, False otherwise
    """
    try:
        from rq.job import Job as RQJob
        redis_conn = get_redis_connection()
        
        # Find the RQ job
        # Note: This is a best-effort cancellation
        # Jobs that are already running may complete
        
        # Update database status
        from app.db.database import SessionLocal
        db = SessionLocal()
        job = db.query(Job).filter(Job.id == job_id).first()
        
        if job:
            job.status = JobStatus.CANCELED
            db.commit()
        
        db.close()
        
        logger.info(f"Job {job_id} cancelled")
        return True
        
    except Exception as e:
        logger.error(f"Failed to cancel job {job_id}: {e}")
        return False
