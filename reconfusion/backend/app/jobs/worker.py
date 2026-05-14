"""RQ Worker for executing reconnaissance jobs."""
import logging
import sys
from datetime import datetime
from rq import Worker
import os

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

from app.config import settings
from app.db.database import SessionLocal
from app.db.models import Job, JobStatus
from app.core.storage import StorageService
from app.jobs.queue import get_redis_connection


def execute_job(job_id: str):
    """
    Execute a reconnaissance job.
    
    Args:
        job_id: Job ID to execute
    """
    db = SessionLocal()
    
    try:
        logger.info(f"Starting execution of job {job_id}")
        
        # Get job from database
        job = db.query(Job).filter(Job.id == job_id).first()
        if not job:
            logger.error(f"Job {job_id} not found in database")
            return
        
        # Check if job was cancelled
        if job.status == JobStatus.CANCELED:
            logger.info(f"Job {job_id} was cancelled before execution")
            return
        
        # Update job status to running
        job.status = JobStatus.RUNNING
        job.started_at = datetime.utcnow()
        db.commit()
        
        # Create artifact directory
        artifact_dir = StorageService.create_job_artifact_dir(job.workspace_id, job.id)
        logger.info(f"Artifact directory: {artifact_dir}")
        
        # Load module and execute
        module_id = job.module_id
        logger.info(f"Executing module: {module_id}")
        
        # Import the appropriate module runner
        try:
            if module_id == "nmap_scan":
                from app.jobs.modules.nmap_scan.nmap_runner import run_nmap_scan
                result = run_nmap_scan(db, job, artifact_dir)
            elif module_id == "dns_interrogation":
                from app.jobs.modules.dns_interrogation.dns_runner import run_dns_interrogation
                result = run_dns_interrogation(db, job, artifact_dir)
            elif module_id == "amass_enum":
                from app.jobs.modules.amass_enum.amass_runner import run_amass_enum
                result = run_amass_enum(db, job, artifact_dir)
            elif module_id == "web_crawl":
                from app.jobs.modules.web_crawl.web_crawl_runner import run_web_crawl
                result = run_web_crawl(db, job, artifact_dir)
            elif module_id == "gobuster":
                from app.jobs.modules.gobuster.gobuster_runner import run_gobuster
                result = run_gobuster(db, job, artifact_dir)
            elif module_id == "nikto":
                from app.jobs.modules.nikto.nikto_runner import run_nikto
                result = run_nikto(db, job, artifact_dir)
            elif module_id == "github_scan":
                from app.jobs.modules.github_scan.github_runner import run_github_scan
                result = run_github_scan(db, job, artifact_dir)
            elif module_id == "wayback":
                from app.jobs.modules.wayback.wayback_runner import run_wayback
                result = run_wayback(db, job, artifact_dir)
            elif module_id == "harvester":
                from app.jobs.modules.harvester.harvester_runner import run_harvester
                result = run_harvester(db, job, artifact_dir)
            elif module_id == "shodan":
                from app.jobs.modules.shodan.shodan_runner import run_shodan
                result = run_shodan(db, job, artifact_dir)
            elif module_id == "pcap_analyze":
                from app.jobs.modules.pcap_analyze.pcap_runner import run_pcap_analyze
                result = run_pcap_analyze(db, job, artifact_dir)
            elif module_id == "wireless_import":
                from app.jobs.modules.wireless_import.wireless_runner import run_wireless_import
                result = run_wireless_import(db, job, artifact_dir)
            else:
                raise ValueError(f"Unknown module: {module_id}")
            
            # Update job with results
            job.status = JobStatus.SUCCESS
            job.ended_at = datetime.utcnow()
            job.stdout_log = result.get("stdout", "")
            job.stderr_log = result.get("stderr", "")
            job.execution_info = result.get("execution_info", {})
            job.tool_info = result.get("tool_info", {})
            job.entities_created = result.get("entities_created", 0)
            job.relationships_created = result.get("relationships_created", 0)
            job.findings_created = result.get("findings_created", 0)
            
            db.commit()
            logger.info(f"Job {job_id} completed successfully")
            
        except Exception as module_error:
            logger.error(f"Module execution failed for job {job_id}: {module_error}", exc_info=True)
            job.status = JobStatus.FAILED
            job.ended_at = datetime.utcnow()
            job.stderr_log = str(module_error)
            job.execution_info = {"error": str(module_error)}
            db.commit()
            
    except Exception as e:
        logger.error(f"Job execution failed for {job_id}: {e}", exc_info=True)
        try:
            job = db.query(Job).filter(Job.id == job_id).first()
            if job:
                job.status = JobStatus.FAILED
                job.ended_at = datetime.utcnow()
                job.stderr_log = str(e)
                db.commit()
        except Exception as db_error:
            logger.error(f"Failed to update job status: {db_error}")
    finally:
        db.close()


def main():
    """Main worker entrypoint."""
    logger.info("Starting ReconFusion RQ Worker")
    logger.info(f"Redis URL: {settings.REDIS_URL}")
    
    try:
        redis_conn = get_redis_connection()
        redis_conn.ping()
        logger.info("Successfully connected to Redis")
    except Exception as e:
        logger.error(f"Failed to connect to Redis: {e}")
        sys.exit(1)
    
    try:
        from rq import Worker
        worker = Worker(['default'], connection=redis_conn)
        logger.info("Worker started, waiting for jobs...")
        worker.work()
    except KeyboardInterrupt:
        logger.info("Worker stopped by user")
    except Exception as e:
        logger.error(f"Worker failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
