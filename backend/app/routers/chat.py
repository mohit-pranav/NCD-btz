"""
NCD INAI - Chat Router

Handles chat-based interactions for dynamic page creation and editing
with persistence and memory support.
"""

import logging
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from uuid import UUID

from app.services.new_session_service import SessionService
from app.api.dependencies import get_session_service
from app.agents.page_creator import page_creator

router = APIRouter()
logger = logging.getLogger(__name__)


class ChatMessageRequest(BaseModel):
    session_id: str
    message: str


class ChatHistoryResponse(BaseModel):
    id: str
    role: str
    content: str
    timestamp: str


class ChatResponse(BaseModel):
    success: bool
    action: str  # "page_created", "page_updated", "general_response"
    data: Dict[str, Any]
    message: str


@router.post("/message", response_model=ChatResponse)
async def handle_chat_message(
    request: ChatMessageRequest,
    session_service: SessionService = Depends(get_session_service)
):
    """Handle chat messages and perform appropriate actions."""
    try:
        session_uuid = UUID(request.session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
    
    session = await session_service.get_session(session_uuid)
    
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # SAVE USER MESSAGE
    await session_service.save_chat_message(
        session_id=session_uuid,
        role="user",
        content=request.message
    )
    
    # Detect intent
    intent = _detect_intent(request.message)
    
    response = None
    
    if intent == "create_page":
        response = await _handle_page_creation(request.session_id, request.message, session, session_service)
    else:
        # General response for now
        response = ChatResponse(
            success=True,
            action="general_response",
            data={},
            message="I'm not sure how to help with that yet. Try asking me to create a page like 'Create a contact page'."
        )
    
    # SAVE AI RESPONSE
    await session_service.save_chat_message(
        session_id=session_uuid,
        role="ai",
        content=response.message,
        metadata={"action": response.action, "data": response.data}
    )
    
    return response


@router.get("/history/{session_id}", response_model=List[ChatHistoryResponse])
async def get_chat_history(
    session_id: str,
    session_service: SessionService = Depends(get_session_service)
):
    """Get chat history for a session."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
        
    messages = await session_service.get_chat_history(session_uuid)
    
    return [
        ChatHistoryResponse(
            id=str(msg.id),
            role=msg.role,
            content=msg.content,
            timestamp=msg.created_at.isoformat()
        )
        for msg in messages
    ]


@router.delete("/history/{session_id}")
async def clear_chat_history(
    session_id: str,
    session_service: SessionService = Depends(get_session_service)
):
    """Clear chat history for a session."""
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid session ID format")
        
    await session_service.clear_chat_history(session_uuid)
    
    return {"success": True, "message": "Chat history cleared"}


def _detect_intent(message: str) -> str:
    """Detect user intent from message."""
    message_lower = message.lower()
    
    # Page creation keywords
    create_keywords = [
        "page बनाओ", "create page", "add page",
        "चाहिए", "need", "want",
        "form", "pricing", "about", "contact",
        "gallery", "portfolio", "faq",
        "create", "add", "bana do"
    ]
    
    if any(keyword in message_lower for keyword in create_keywords):
        return "create_page"
    
    return "general"


async def _handle_page_creation(
    session_id: str,
    message: str,
    session: Any,
    session_service: SessionService
) -> ChatResponse:
    """Handle page creation request."""
    try:
        # Get existing theme from blueprint
        theme = session.blueprint.get("theme", {}) if session.blueprint else {}
        
        if not theme:
            # Fallback theme
            theme = {
                "primaryColor": "#3B82F6",
                "backgroundColor": "#FFFFFF",
                "textColor": "#1F2937",
                "fontFamily": "Inter",
                "style": "modern"
            }
        
        # Create page using AI
        page_data = await page_creator.create_page(message, theme)
        
        # Save the page file using UnifiedFileStore via SessionService
        session_uuid = UUID(session_id)
        
        # Save HTML
        await session_service.file_store.save_file(
            session_id=session_uuid,
            filename=page_data['filename'],
            content=page_data['html_content'],
            content_type="text/html"
        )
        
        # NOTE: Nav updater is temporarily disabled as we migrate architecture
        # Future TODO: Implement NavUpdater using new architecture
        updated_count = 0
        
        preview_url = await session_service.file_store.get_file_url(session_uuid, page_data['filename'])
        
        return ChatResponse(
            success=True,
            action="page_created",
            data={
                "filename": page_data['filename'],
                "title": page_data['page_title'],
                "preview_url": preview_url,
                "nav_updated_count": updated_count
            },
            message=f"✅ {page_data['page_title']} page created ({page_data['filename']})! Check the preview."
        )
        
    except Exception as e:
        logger.exception("Page creation failed", extra={
            "session_id": session_id,
            "message": message,
            "error": str(e)
        })
        return ChatResponse(
            success=False,
            action="error",
            data={},
            message=f"Failed to create page: {str(e)}"
        )
