"""
NCD INAI - Deploy Router (Updated for New Architecture)
Handles project download and preview URLs
"""

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List
from uuid import UUID
import io
import zipfile
import logging

from app.services.new_session_service import SessionService
from app.infrastructure.storage.file_store import UnifiedFileStore
from app.api.dependencies import get_session_service, get_file_store
from app.config import settings
from app.core.exceptions import SessionNotFoundError

logger = logging.getLogger(__name__)

router = APIRouter()


class DownloadResponse(BaseModel):
    session_id: str
    filename: str
    size_bytes: int


@router.get("/download/{session_id}")
async def download_project(
    session_id: str,
    session_service: SessionService = Depends(get_session_service),
    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """Download the project as a ZIP file."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # Get session
    session = await session_service.get_session(session_uuid)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get all files for this session - if files exist, allow download regardless of status
    files = await file_store.list_session_files(session_uuid)
    
    if not files:
        raise HTTPException(
            status_code=404,
            detail="No files found for this session"
        )
    
    # Create ZIP in memory
    zip_buffer = io.BytesIO()
    
    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for file_record in files:
            try:
                # Get file content from R2
                content = await file_store.get_file(session_uuid, file_record['filename'])
                
                if content:
                    # Add to ZIP
                    zip_file.writestr(file_record['filename'], content)
                    logger.info(f"Added {file_record['filename']} to ZIP")
                    
            except Exception as e:
                logger.warning(f"Failed to add {file_record['filename']} to ZIP: {e}")
                continue
    
    # Get project name from blueprint
    project_name = "website"
    if session.blueprint:
        # Try to extract name from blueprint markdown
        first_line = session.blueprint.split('\n')[0] if session.blueprint else ""
        if '#' in first_line:
            project_name = first_line.replace('#', '').strip().lower().replace(' ', '_')[:50]
    
    # Prepare response
    zip_buffer.seek(0)
    
    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={
            "Content-Disposition": f"attachment; filename={project_name}.zip"
        }
    )


class PreviewUrlResponse(BaseModel):
    session_id: str
    preview_url: str
    full_url: Optional[str] = None


@router.get("/preview-url/{session_id}", response_model=PreviewUrlResponse)
async def get_public_preview_url(
    session_id: str,
    session_service: SessionService = Depends(get_session_service),
    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """Get the public preview URL for the website."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    session = await session_service.get_session(session_uuid)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get index.html URL from R2
    preview_url = await file_store.get_file_url(session_uuid, "index.html")
    
    if not preview_url:
        raise HTTPException(
            status_code=404,
            detail="Preview not available. index.html not found."
        )
    
    return PreviewUrlResponse(
        session_id=session_id,
        preview_url=preview_url,
        full_url=preview_url
    )


class ProjectFilesResponse(BaseModel):
    session_id: str
    files: List[dict]
    total_files: int


@router.get("/project-files/{session_id}", response_model=ProjectFilesResponse)
async def list_project_files(
    session_id: str,
    session_service: SessionService = Depends(get_session_service),
    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """List all files in the project."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    session = await session_service.get_session(session_uuid)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Get all files
    files = await file_store.list_session_files(session_uuid)
    
    # Format response
    file_list = [
        {
            "filename": f['filename'],
            "file_type": f['file_type'],
            "size_bytes": f['size_bytes'],
            "created_at": f['created_at']
        }
        for f in files
    ]
    
    return ProjectFilesResponse(
        session_id=session_id,
        files=file_list,
        total_files=len(file_list)
    )
