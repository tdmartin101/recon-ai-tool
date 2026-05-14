"""Reports API routes."""
from fastapi import APIRouter, Depends, HTTPException, status, Response
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import os

from app.db.database import get_db
from app.db.schemas import ReportGenerate

router = APIRouter()


@router.post("/workspaces/{workspace_id}/reports/generate")
async def generate_reports(
    workspace_id: str,
    options: ReportGenerate,
    db: Session = Depends(get_db)
):
    """Generate all report formats (PDF, Markdown, JSON) for a workspace."""
    from app.core.exports.markdown import generate_markdown_report
    from app.core.exports.pdf import generate_pdf_report
    from app.core.exports.bundle_json import generate_json_bundle
    
    try:
        # Generate reports
        markdown_path = await generate_markdown_report(db, workspace_id, options.include_artifacts)
        pdf_path = await generate_pdf_report(db, workspace_id, markdown_path)
        json_path = await generate_json_bundle(db, workspace_id, options.include_raw_data)
        
        return {
            "message": "Reports generated successfully",
            "reports": {
                "markdown": markdown_path,
                "pdf": pdf_path,
                "json": json_path
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate reports: {str(e)}"
        )


@router.get("/workspaces/{workspace_id}/reports/markdown")
async def download_markdown_report(
    workspace_id: str,
    db: Session = Depends(get_db)
):
    """Download the Markdown report for a workspace."""
    from app.config import settings
    
    report_path = os.path.join(
        settings.ARTIFACTS_PATH,
        workspace_id,
        "reports",
        f"{workspace_id}_report.md"
    )
    
    if not os.path.exists(report_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Markdown report not found. Generate reports first."
        )
    
    return FileResponse(
        report_path,
        media_type="text/markdown",
        filename=f"{workspace_id}_report.md"
    )


@router.get("/workspaces/{workspace_id}/reports/pdf")
async def download_pdf_report(
    workspace_id: str,
    db: Session = Depends(get_db)
):
    """Download the PDF report for a workspace."""
    from app.config import settings
    
    report_path = os.path.join(
        settings.ARTIFACTS_PATH,
        workspace_id,
        "reports",
        f"{workspace_id}_report.pdf"
    )
    
    if not os.path.exists(report_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="PDF report not found. Generate reports first."
        )
    
    return FileResponse(
        report_path,
        media_type="application/pdf",
        filename=f"{workspace_id}_report.pdf"
    )


@router.get("/workspaces/{workspace_id}/reports/json")
async def download_json_report(
    workspace_id: str,
    db: Session = Depends(get_db)
):
    """Download the JSON bundle for a workspace."""
    from app.config import settings
    
    report_path = os.path.join(
        settings.ARTIFACTS_PATH,
        workspace_id,
        "reports",
        f"{workspace_id}_bundle.json"
    )
    
    if not os.path.exists(report_path):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="JSON bundle not found. Generate reports first."
        )
    
    return FileResponse(
        report_path,
        media_type="application/json",
        filename=f"{workspace_id}_bundle.json"
    )
