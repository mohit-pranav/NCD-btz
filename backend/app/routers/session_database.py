"""
NCD INAI - Session Router  (Database Version)
Session management with database integration.
"""

from fastapi import APIRouter, HTTPException, Depends, Header
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional
from uuid import UUID
import logging

from app.database.connection import get_db
from app.database import crud
from app.database.models import Session as DBSession
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


class CreateSessionRequest(BaseModel):
    """Request body for creating a session."""
    intent: Optional[str] = None


class CreateSessionResponse(BaseModel):
    session_id: str
    status: str
    message: str



class SessionStatusResponse(BaseModel):
    session_id: str
    status: str
    intent: Optional[str] = None
    domain: Optional[dict] = None
    questions: list = []
    answers: dict = {}
    blueprint: Optional[dict] = None
    blueprint_confirmed: bool = False
    created_at: str
    updated_at: str
    files_generated: list = []
    project_title: Optional[str] = None
    project_description: Optional[str] = None
    user_id: Optional[str] = None
    files_count: int = 0
    preview_url: Optional[str] = None
    index_url: Optional[str] = None


async def get_user_from_clerk_header(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db)
):
    """Extract Clerk user from Authorization header."""
    if authorization and authorization.startswith("Bearer "):
        clerk_user_id = authorization.replace("Bearer ", "")
        user = await crud.get_or_create_user(db, clerk_user_id)
        return user
    return None


@router.post("/create", response_model=CreateSessionResponse)
async def create_session(
    request: CreateSessionRequest = None,
    db: AsyncSession = Depends(get_db),
    user = Depends(get_user_from_clerk_header)
):
    """Create a new website building session with database."""
    session = await crud.create_session(
        db=db,
        user_id=user.id if user else None,
        intent=request.intent if request else None
    )
    
    return CreateSessionResponse(
        session_id=str(session.id),
        status=session.status,
        message="Session created successfully"
    )


@router.get("/{session_id}/status", response_model=SessionStatusResponse)
async def get_session_status(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get session status from database."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    # Get session with user eager loading (if relationship exists)
    stmt = select(DBSession).where(DBSession.id == session_uuid)
    result = await db.execute(stmt)
    session = result.scalar_one_or_none()
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Build files_generated array from database relationship
    files_generated = []
    if session.generated_files:
        files_generated = [file.file_name for file in session.generated_files]
        logger.info(f"✅ Session {session_id} has {len(files_generated)} files: {files_generated}")
    else:
        logger.info(f"⚠️ Session {session_id} has no generated files")
    
    # Calculate preview URL if files exist
    preview_url = None
    if files_generated and "index.html" in files_generated:
        # Use R2 public URL directly for instant loading
        preview_url = f"{settings.r2_public_url}/sessions/{session_id}/index.html"
    
    return SessionStatusResponse(
        session_id=str(session.id),
        status=session.status,
        intent=session.intent,
        domain=session.domain,
        questions=session.questions or [],
        answers=session.answers or {},
        blueprint=session.blueprint,
        blueprint_confirmed=session.blueprint_confirmed or False,
        created_at=session.created_at.isoformat(),
        updated_at=session.updated_at.isoformat(),
        files_generated=files_generated,
        project_title=session.project_title,
        project_description=session.project_description,
        user_id=str(session.user_id) if session.user_id else None,
        files_count=len(session.generated_files),
        preview_url=preview_url,
        index_url=preview_url  # Alias for convenience
    )


class SessionDeleteResponse(BaseModel):
    success: bool
    message: str


@router.delete("/{session_id}", response_model=SessionDeleteResponse)
async def delete_session(
    session_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete session from database."""
    try:
        session_uuid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID")
    
    session = await crud.get_session(db, session_uuid)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    from app.infrastructure.storage.file_store import UnifiedFileStore
    file_store = UnifiedFileStore(db)
    await file_store.delete_session_files(session_uuid)
    
    await db.delete(session)
    await db.commit()
    
    return SessionDeleteResponse(
        success=True,
        message="Session deleted successfully"
    )
