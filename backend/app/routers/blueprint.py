"""
NCD INAI - Blueprint Router (Markdown Version)
Returns Markdown blueprint and random themes
"""

from typing import Dict, Any, List, Optional
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from uuid import UUID
import logging

from app.services.new_session_service import SessionService
from app.api.dependencies import get_session_service
from app.agents.blueprint_architect import blueprint_architect
from app.services.theme_generator import generate_random_themes, DEFAULT_THEME
from app.core.exceptions import ValidationError, BlueprintAlreadyConfirmedError
from app.database.models import SessionStatus

logger = logging.getLogger(__name__)

router = APIRouter()


# ==================== Request/Response Models ====================

class BlueprintResponse(BaseModel):
    session_id: str
    blueprint_markdown: str  # Changed from Dict to str
    editable: bool = True


class ThemeColors(BaseModel):
    primaryColor: str
    secondaryColor: str
    accentColor: str
    backgroundColor: str
    textColor: str


class ThemeOption(BaseModel):
    id: str
    name: str
    colors: ThemeColors
    mood: str
    isDark: bool = False


class ThemesResponse(BaseModel):
    session_id: str
    themes: List[ThemeOption]


class SelectedThemeRequest(BaseModel):
    theme: ThemeOption
    fontFamily: str


class BlueprintConfirmRequest(BaseModel):
    theme: Optional[ThemeOption] = None
    fontFamily: Optional[str] = "Inter"


class BlueprintConfirmResponse(BaseModel):
    session_id: str
    status: str
    message: str


# ==================== Endpoints ====================

@router.get("/blueprint/{session_id}", response_model=BlueprintResponse)
async def get_blueprint(
    session_id: str,
    session_service: SessionService = Depends(get_session_service)
):
    """
    Get or generate the website blueprint in Markdown format.
    """
    # Parse UUID
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise ValidationError("session_id", "Invalid UUID format")
    
    # Get session
    session = await session_service.get_session(session_uuid)
    
    # Validate that answers exist
    if not session.answers:
        raise ValidationError(
            "answers",
            "Answers not collected yet. Submit answers first."
        )
    
    # Check if blueprint already exists (stored as string now)
    if session.blueprint:
        logger.info(f"Returning existing blueprint for session {session_id}")
        # Handle both old JSON and new Markdown formats
        blueprint_md = session.blueprint
        if isinstance(blueprint_md, dict):
            # Convert old JSON to simple markdown for compatibility
            blueprint_md = f"# Website Plan\n\n{str(blueprint_md)}"
        return BlueprintResponse(
            session_id=str(session.id),
            blueprint_markdown=blueprint_md,
            editable=not session.blueprint_confirmed
        )
    
    # Generate new blueprint in Markdown
    logger.info(f"Generating Markdown blueprint for session {session_id}")
    
    from app.models.session import DomainClassification
    domain_obj = DomainClassification(**session.domain)
    
    blueprint_markdown = await blueprint_architect.create_blueprint(
        domain=domain_obj,
        intent=session.intent,
        answers=session.answers
    )
    
    # Save Markdown blueprint to session
    await session_service.update_session(
        session_uuid,
        blueprint=blueprint_markdown,
        status=SessionStatus.BLUEPRINT_GENERATED.value
    )
    
    logger.info(f"✅ Markdown blueprint generated for session {session_id}")
    
    return BlueprintResponse(
        session_id=str(session.id),
        blueprint_markdown=blueprint_markdown,
        editable=True
    )


@router.get("/blueprint/{session_id}/themes", response_model=ThemesResponse)
async def get_random_themes(
    session_id: str,
    session_service: SessionService = Depends(get_session_service)
):
    """
    Get 6 random theme options for the website.
    """
    # Parse UUID
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise ValidationError("session_id", "Invalid UUID format")
    
    # Verify session exists
    session = await session_service.get_session(session_uuid)
    
    # Generate random themes
    themes_data = generate_random_themes(count=6)
    themes = [ThemeOption(**t) for t in themes_data]
    
    return ThemesResponse(
        session_id=str(session.id),
        themes=themes
    )

@router.post("/blueprint/{session_id}/confirm", response_model=BlueprintConfirmResponse)
async def confirm_blueprint(
    session_id: str,
    request: BlueprintConfirmRequest = None,
    session_service: SessionService = Depends(get_session_service)
):
    """
    Confirm the blueprint with selected theme and font.
    
    Once confirmed, the blueprint cannot be modified and
    the system will proceed to generate website code.
    """
    # Parse UUID
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise ValidationError("session_id", "Invalid UUID format")
    
    # Get session
    session = await session_service.get_session(session_uuid)
    
    # Validate blueprint exists
    if not session.blueprint:
        raise ValidationError(
            "blueprint",
            "Blueprint not generated yet."
        )
    
    # Build theme data for code generation
    # If theme provided, use it; otherwise use default
    theme_data = None
    if request and request.theme:
        theme_data = {
            "primaryColor": request.theme.colors.primaryColor,
            "secondaryColor": request.theme.colors.secondaryColor,
            "accentColor": request.theme.colors.accentColor,
            "backgroundColor": request.theme.colors.backgroundColor,
            "textColor": request.theme.colors.textColor,
            "fontFamily": request.fontFamily or "Inter",
            "style": request.theme.mood,
        }
    else:
        # Default theme
        theme_data = {
            "primaryColor": "#3b82f6",
            "secondaryColor": "#2563eb", 
            "accentColor": "#60a5fa",
            "backgroundColor": "#ffffff",
            "textColor": "#1f2937",
            "fontFamily": "Inter",
            "style": "Modern",
        }
    
    # Log theme data (TODO: pass to code generator in future)
    logger.info(f"Theme selected: {theme_data}")
    
    # Confirm blueprint
    updated_session = await session_service.confirm_blueprint(session_uuid)
    
    logger.info(f"✅ Blueprint confirmed for session {session_id} with theme: {theme_data.get('style', 'default')}")
    
    return BlueprintConfirmResponse(
        session_id=str(updated_session.id),
        status=updated_session.status,
        message="Blueprint confirmed. Ready to generate website."
    )

