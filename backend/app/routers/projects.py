"""
NCD INAI - Projects Router
Compatibility layer for frontend - maps /api/projects/ to session endpoints
"""

import logging
from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from app.database.connection import get_db
from app.database import crud
from app.database.models import User

router = APIRouter()
logger = logging.getLogger(__name__)


# ==================== HELPER FUNCTIONS ====================

async def get_user_from_clerk_header(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """Extract and validate Clerk user from Authorization header."""
    if not authorization or not authorization.startswith("Bearer "):
        return None
    
    clerk_user_id = authorization.replace("Bearer ", "")
    user = await crud.get_or_create_user(db, clerk_user_id)
    return user


class ProjectCreateRequest(BaseModel):
    """Request for creating a new project."""
    name: str
    vision: Optional[str] = None


class ProjectResponse(BaseModel):
    """Response after creating a project."""
    id: str
    project_id: str
    session_id: str
    status: str
    created_at: str
    updated_at: str
    files_generated: list = []
    blueprint_confirmed: bool = False
    preview_url: Optional[str] = None


@router.post("/", response_model=ProjectResponse)
async def create_project(
    request: ProjectCreateRequest,
    db: AsyncSession = Depends(get_db),
    user: Optional[User] = Depends(get_user_from_clerk_header)
):
    """
    Create a new project (compatibility endpoint).
    Maps to database session creation with user authentication.
    """
    logger.info(f"Creating project via compatibility endpoint: {request.name}")
    
    # If user is not authenticated, raise error
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Please sign in to create a project."
        )
    
    # Create session with authenticated user
    session = await crud.create_session(
        db=db,
        user_id=user.id,
        intent=request.vision
    )
    
    # Map session response to project response format
    return ProjectResponse(
        id=str(session.id),
        project_id=str(session.id),
        session_id=str(session.id),
        status=session.status,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat(),
        files_generated=[],
        blueprint_confirmed=False
    )


@router.get("/{project_id}")
async def get_project(
    project_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get project by ID (compatibility endpoint).
    Maps to database session retrieval
    """
    logger.info(f"Getting project via compatibility endpoint: {project_id}")
    
    import uuid
    try:
        session_uuid = uuid.UUID(project_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid project ID")
    
    # Get session using crud
    session = await crud.get_session(db, session_uuid, load_relationships=True)
    
    if not session:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Extract generated files
    files_generated = []
    preview_url = None
    
    if session.generated_files:
        files_generated = [f.file_path for f in session.generated_files]
        
        # Find index.html for preview URL
        for f in session.generated_files:
            if f.file_path == 'index.html' or f.file_path.endswith('/index.html'):
                preview_url = f.r2_url
                break
    
    # Map session response to project response format
    return ProjectResponse(
        id=str(session.id),
        project_id=str(session.id),
        session_id=str(session.id),
        status=session.status,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat(),
        files_generated=files_generated,
        blueprint_confirmed=session.blueprint_confirmed,
        preview_url=preview_url
    )

