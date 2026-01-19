"""
NCD INAI - Theme Router

Handles theme customization.
"""

import logging
import re
from typing import Optional, Dict
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from uuid import UUID

from app.services.new_session_service import SessionService
from app.api.dependencies import get_session_service
# safe_edit_engine might still use old services, so we might need to be careful.
# For now, we'll implement theme update logic directly or check safe_edit_engine later.
# from app.services.safe_edit_engine import safe_edit_engine 

router = APIRouter()
logger = logging.getLogger(__name__)


class ThemeColors(BaseModel):
    primaryColor: Optional[str] = None
    secondaryColor: Optional[str] = None
    backgroundColor: Optional[str] = None
    textColor: Optional[str] = None
    accentColor: Optional[str] = None


class ThemeUpdate(BaseModel):
    colors: Optional[ThemeColors] = None
    fontFamily: Optional[str] = None
    style: Optional[str] = None


class ThemeResponse(BaseModel):
    success: bool
    theme: dict
    preview_url: str


@router.get("/theme/{session_id}")
async def get_theme(
    session_id: str,
    session_service: SessionService = Depends(get_session_service)
):
    """Get current theme."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")

    session = await session_service.get_session(session_uuid)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # In new Session model, blueprint is a JSON field
    blueprint = session.blueprint or {}
    theme = blueprint.get("theme", {})
    
    return {
        "session_id": session_id,
        "theme": theme
    }


@router.post("/theme/{session_id}", response_model=ThemeResponse)
async def update_theme(
    session_id: str,
    theme_update: ThemeUpdate,
    session_service: SessionService = Depends(get_session_service)
):
    """Update theme colors and styles."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")

    session = await session_service.get_session(session_uuid)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Check if files generated (simple check based on files_generated list or similar)
    # The new session model has files_generated as a list[str] (JSON)
    if not session.files_generated:
        raise HTTPException(status_code=400, detail="Website not generated yet")
    
    # Get current CSS file
    try:
        css_content = await session_service.file_store.get_file(session_uuid, "styles/main.css")
        if not css_content:
             # Try without 'styles/' prefix just in case
            css_content = await session_service.file_store.get_file(session_uuid, "main.css")
            if not css_content:
                raise HTTPException(status_code=404, detail="CSS file not found")
            css_filename = "main.css"
        else:
            css_filename = "styles/main.css"
            
        css_text = css_content.decode('utf-8')
    except Exception as e:
        logger.error(f"Failed to read CSS: {e}")
        raise HTTPException(status_code=500, detail="Failed to read CSS file")
    
    # Update CSS variables
    if theme_update.colors:
        colors = theme_update.colors.dict(exclude_none=True)
        
        for var_name, color_value in colors.items():
            # Convert camelCase to kebab-case
            css_var = var_name.replace('Color', '').lower()
            if css_var == 'background':
                css_var = 'background' # map to --background
            elif css_var == 'text':
                css_var = 'text' # map to --text
            
            # Map to CSS variable names found in typical generated CSS
            var_map = {
                'primary': '--primary',
                'secondary': '--secondary',
                'background': '--background',
                'text': '--text',
                'accent': '--accent'
            }
            
            css_variable = var_map.get(css_var)
            if css_variable:
                # Update in :root or anywhere definition exists
                # Regex looks for: --variable: (value);
                pattern = rf'({re.escape(css_variable)}:\s*)[^;]+;'
                replacement = rf'\g<1>{color_value};'
                css_text = re.sub(pattern, replacement, css_text)
    
    if theme_update.fontFamily:
        pattern = r'(--font-family:\s*)[^;]+;'
        replacement = rf"\g<1>'{theme_update.fontFamily}', sans-serif;"
        css_text = re.sub(pattern, replacement, css_text)
    
    # Write updated CSS
    await session_service.file_store.save_file(
        session_id=session_uuid,
        filename=css_filename,
        content=css_text,
        content_type="text/css"
    )
    
    # Update blueprint in DB
    blueprint = session.blueprint or {}
    if "theme" not in blueprint:
        blueprint["theme"] = {}
    
    if theme_update.colors:
        blueprint["theme"].update(theme_update.colors.dict(exclude_none=True))
    
    if theme_update.fontFamily:
        blueprint["theme"]["fontFamily"] = theme_update.fontFamily
    
    if theme_update.style:
        blueprint["theme"]["style"] = theme_update.style
    
    # Save updated session
    await session_service.update_session(session_uuid, blueprint=blueprint)
    
    # Get preview URL
    preview_url = await session_service.file_store.get_file_url(session_uuid, "index.html")
    
    return ThemeResponse(
        success=True,
        theme=blueprint["theme"],
        preview_url=preview_url or ""
    )


@router.get("/theme/{session_id}/presets")
async def get_theme_presets():
    """Get predefined theme presets."""
    presets = [
        {
            "name": "Ocean Blue",
            "colors": {
                "primaryColor": "#0ea5e9",
                "secondaryColor": "#0284c7",
                "backgroundColor": "#ffffff",
                "textColor": "#1e293b",
                "accentColor": "#06b6d4"
            },
            "fontFamily": "Inter",
            "style": "modern"
        },
        {
            "name": "Forest Green",
            "colors": {
                "primaryColor": "#10b981",
                "secondaryColor": "#059669",
                "backgroundColor": "#ffffff",
                "textColor": "#1f2937",
                "accentColor": "#34d399"
            },
            "fontFamily": "Inter",
            "style": "natural"
        },
        {
            "name": "Sunset Orange",
            "colors": {
                "primaryColor": "#f59e0b",
                "secondaryColor": "#d97706",
                "backgroundColor": "#ffffff",
                "textColor": "#1f2937",
                "accentColor": "#fbbf24"
            },
            "fontFamily": "Poppins",
            "style": "vibrant"
        },
        {
            "name": "Royal Purple",
            "colors": {
                "primaryColor": "#8b5cf6",
                "secondaryColor": "#7c3aed",
                "backgroundColor": "#ffffff",
                "textColor": "#1f2937",
                "accentColor": "#a78bfa"
            },
            "fontFamily": "Outfit",
            "style": "elegant"
        },
        {
            "name": "Dark Mode",
            "colors": {
                "primaryColor": "#6366f1",
                "secondaryColor": "#4f46e5",
                "backgroundColor": "#0f172a",
                "textColor": "#f1f5f9",
                "accentColor": "#818cf8"
            },
            "fontFamily": "Inter",
            "style": "dark"
        }
    ]
    
    return {"presets": presets}
