"""Authorization enforcement."""
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from datetime import datetime
import uuid

from app.db.models import Workspace, AuditLog


class AuthorizationService:
    """Service for handling authorization checks."""
    
    @staticmethod
    def check_authorization(db: Session, workspace_id: str) -> bool:
        """
        Check if a workspace is authorized for reconnaissance.
        
        Args:
            db: Database session
            workspace_id: Workspace ID to check
            
        Returns:
            True if authorized, raises HTTPException otherwise
        """
        workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
        
        if not workspace:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace {workspace_id} not found"
            )
        
        if not workspace.authorization_timestamp:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Workspace is not authorized. Please complete the authorization checkbox before running reconnaissance."
            )
        
        return True
    
    @staticmethod
    def record_authorization(
        db: Session,
        workspace_id: str,
        authorization_note: str = None
    ) -> Workspace:
        """
        Record authorization for a workspace.
        
        Args:
            db: Database session
            workspace_id: Workspace ID to authorize
            authorization_note: Optional note about authorization (e.g., lab name, permission source)
            
        Returns:
            Updated workspace
        """
        workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
        
        if not workspace:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Workspace {workspace_id} not found"
            )
        
        # Update authorization
        workspace.authorization_timestamp = datetime.utcnow()
        workspace.authorization_note = authorization_note
        
        # Create audit log entry
        audit_log = AuditLog(
            id=f"audit_{uuid.uuid4().hex[:16]}",
            workspace_id=workspace_id,
            action="AUTHORIZE",
            details={
                "authorization_note": authorization_note,
                "timestamp": workspace.authorization_timestamp.isoformat()
            }
        )
        db.add(audit_log)
        db.commit()
        db.refresh(workspace)
        
        return workspace
    
    @staticmethod
    def validate_scope(workspace: Workspace) -> bool:
        """
        Validate that workspace has at least one scoped target.
        
        Args:
            workspace: Workspace to validate
            
        Returns:
            True if valid, raises HTTPException otherwise
        """
        has_scope = bool(
            workspace.domains or
            workspace.ips or
            workspace.cidrs
        )
        
        if not has_scope:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Workspace must have at least one target (domain, IP, or CIDR) defined"
            )
        
        return True


def requires_authorization(func):
    """
    Decorator to require authorization for endpoint.
    
    Usage:
        @requires_authorization
        async def create_job(workspace_id: str, db: Session = Depends(get_db)):
            ...
    """
    async def wrapper(*args, **kwargs):
        # Extract workspace_id from kwargs
        workspace_id = kwargs.get('workspace_id')
        db = kwargs.get('db')
        
        if not workspace_id or not db:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Authorization decorator requires workspace_id and db parameters"
            )
        
        # Check authorization
        AuthorizationService.check_authorization(db, workspace_id)
        
        # Call the original function
        return await func(*args, **kwargs)
    
    return wrapper
