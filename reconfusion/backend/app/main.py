"""Main FastAPI application."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.config import settings
from app.db.database import engine, Base
from app.api.routes import workspaces, jobs, findings, reports, uploads

# Configure logging
logging.basicConfig(level=logging.INFO if not settings.DEBUG else logging.DEBUG)
logger = logging.getLogger(__name__)

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="ReconFusion API",
    description="Web-based reconnaissance platform for security testing",
    version="1.0.0",
    debug=settings.DEBUG
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(workspaces.router, prefix="/api/v1", tags=["workspaces"])
app.include_router(jobs.router, prefix="/api/v1", tags=["jobs"])
app.include_router(findings.router, prefix="/api/v1", tags=["findings"])
app.include_router(reports.router, prefix="/api/v1", tags=["reports"])
app.include_router(uploads.router, prefix="/api/v1", tags=["uploads"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {"message": "ReconFusion API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        # Test database connection
        from app.db.database import SessionLocal
        db = SessionLocal()
        db.execute("SELECT 1")
        db.close()
        
        # Test Redis connection
        from app.jobs.queue import get_redis_connection
        redis_conn = get_redis_connection()
        redis_conn.ping()
        
        return {
            "status": "healthy",
            "database": "connected",
            "redis": "connected"
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "error": str(e)
            }
        )


@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info("ReconFusion API starting up...")
    logger.info(f"Debug mode: {settings.DEBUG}")
    logger.info(f"Artifacts path: {settings.ARTIFACTS_PATH}")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info("ReconFusion API shutting down...")
