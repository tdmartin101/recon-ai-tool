"""Artifact storage management."""
import os
import hashlib
import json
from typing import Optional
from pathlib import Path

from app.config import settings


class StorageService:
    """Service for managing artifact storage."""
    
    @staticmethod
    def create_job_artifact_dir(workspace_id: str, job_id: str) -> str:
        """
        Create artifact directory for a job.
        
        Args:
            workspace_id: Workspace ID
            job_id: Job ID
            
        Returns:
            Path to the artifact directory
        """
        artifact_dir = os.path.join(
            settings.ARTIFACTS_PATH,
            workspace_id,
            "jobs",
            job_id
        )
        
        os.makedirs(artifact_dir, exist_ok=True)
        return artifact_dir
    
    @staticmethod
    def save_artifact(job_dir: str, filename: str, content: bytes) -> tuple[str, str]:
        """
        Save an artifact file and compute its SHA-256 hash.
        
        Args:
            job_dir: Job artifact directory
            filename: Filename to save
            content: File content as bytes
            
        Returns:
            Tuple of (file_path, sha256_hash)
        """
        file_path = os.path.join(job_dir, filename)
        
        # Save file
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # Compute SHA-256
        sha256 = hashlib.sha256(content).hexdigest()
        
        return file_path, sha256
    
    @staticmethod
    def save_text_artifact(job_dir: str, filename: str, content: str) -> tuple[str, str]:
        """
        Save a text artifact.
        
        Args:
            job_dir: Job artifact directory
            filename: Filename to save
            content: Text content
            
        Returns:
            Tuple of (file_path, sha256_hash)
        """
        return StorageService.save_artifact(job_dir, filename, content.encode('utf-8'))
    
    @staticmethod
    def save_json_artifact(job_dir: str, filename: str, data: dict) -> tuple[str, str]:
        """
        Save a JSON artifact.
        
        Args:
            job_dir: Job artifact directory
            filename: Filename to save
            data: Data to serialize to JSON
            
        Returns:
            Tuple of (file_path, sha256_hash)
        """
        content = json.dumps(data, indent=2)
        return StorageService.save_text_artifact(job_dir, filename, content)
    
    @staticmethod
    def generate_artifacts_manifest(job_dir: str) -> dict:
        """
        Generate manifest of all artifacts in a job directory.
        
        Args:
            job_dir: Job artifact directory
            
        Returns:
            Manifest dictionary
        """
        manifest = {
            "artifacts": []
        }
        
        if not os.path.exists(job_dir):
            return manifest
        
        for filename in os.listdir(job_dir):
            file_path = os.path.join(job_dir, filename)
            
            if os.path.isfile(file_path):
                # Compute hash
                with open(file_path, 'rb') as f:
                    content = f.read()
                    sha256 = hashlib.sha256(content).hexdigest()
                
                manifest["artifacts"].append({
                    "filename": filename,
                    "path": file_path,
                    "size": len(content),
                    "sha256": sha256
                })
        
        # Save manifest
        manifest_path = os.path.join(job_dir, "artifacts_manifest.json")
        with open(manifest_path, 'w') as f:
            json.dump(manifest, f, indent=2)
        
        return manifest
    
    @staticmethod
    def get_artifact_path(workspace_id: str, job_id: str, filename: str) -> Optional[str]:
        """
        Get the full path to an artifact.
        
        Args:
            workspace_id: Workspace ID
            job_id: Job ID
            filename: Artifact filename
            
        Returns:
            Full path to artifact if it exists, None otherwise
        """
        path = os.path.join(
            settings.ARTIFACTS_PATH,
            workspace_id,
            "jobs",
            job_id,
            filename
        )
        
        return path if os.path.exists(path) else None
