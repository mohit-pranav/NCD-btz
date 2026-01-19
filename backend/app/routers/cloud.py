"""
NCD INAI - Cloud Storage Router
API endpoints for user cloud storage management
"""

import logging
import uuid
import io
from fastapi import APIRouter, HTTPException, Depends, Header, UploadFile, File, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from app.database.connection import get_db
from app.database import crud
from app.database.models import User
from app.storage.r2_client import r2_client
from app.config import settings

router = APIRouter()
logger = logging.getLogger(__name__)


# ==================== HELPER FUNCTIONS ====================

def bytes_to_mb(size_bytes: int) -> float:
    """Convert bytes to megabytes."""
    return size_bytes / (1024 * 1024)

async def get_user_quota_summary(db: AsyncSession, user_id: uuid.UUID) -> dict:
    """Get storage quota summary for user."""
    # Get user
    import uuid
    if isinstance(user_id, str):
        user_id = uuid.UUID(user_id)
        
    user = await crud.get_user_by_clerk_id(db, str(user_id)) # This might fail if ID is UUID
    # Better: fetch user by ID if we have it
    from sqlalchemy import select
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    
    if not user:
        return {"error": "User not found"}
        
    storage_used = user.storage_used_bytes or 0
    storage_limit = user.storage_limit_bytes or (500 * 1024 * 1024)  # Default 500MB
    
    # Calculate percentage
    percentage = (storage_used / storage_limit) * 100 if storage_limit > 0 else 100.0
    
    return {
        "storage_used_bytes": storage_used,
        "storage_limit_bytes": storage_limit,
        "storage_remaining_bytes": max(0, storage_limit - storage_used),
        "storage_used_mb": f"{bytes_to_mb(storage_used):.2f}",
        "storage_limit_mb": f"{bytes_to_mb(storage_limit):.2f}",
        "storage_remaining_mb": f"{bytes_to_mb(max(0, storage_limit - storage_used)):.2f}",
        "usage_percentage": round(percentage, 1),
        "is_near_limit": percentage >= 80,
        "is_at_limit": percentage >= 100
    }

async def get_user_from_clerk_header(
    authorization: Optional[str] = Header(None),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Extract and validate Clerk user from Authorization header."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Authentication required. Please sign in."
        )
    
    clerk_user_id = authorization.replace("Bearer ", "")
    user = await crud.get_or_create_user(db, clerk_user_id)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid user")
    
    return user


# ==================== PYDANTIC MODELS ====================

class AssetResponse(BaseModel):
    """Single asset response."""
    asset_id: str
    file_name: str
    file_type: str
    r2_url: str
    size_bytes: int
    mime_type: str
    created_at: str


class AssetListResponse(BaseModel):
    """List of assets."""
    assets: List[AssetResponse]
    total: int


class DeleteAssetResponse(BaseModel):
    """Response after deleting an asset."""
    success: bool
    message: str
    storage_reclaimed_mb: str


# ==================== ENDPOINTS ====================

@router.post("/upload", response_model=AssetResponse)
async def upload_asset(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_user_from_clerk_header)
):
    """
    Upload an image or video asset to cloud storage.
    
    Allowed types:
    - Images: jpg, jpeg, png, gif, webp
    - Videos: mp4, webm, mov
    
    Max size: 50MB per file
    """
    # Validate file type
    allowed_image_types = {'image/jpeg', 'image/png', 'image/gif', 'image/webp'}
    allowed_video_types = {'video/mp4', 'video/webm', 'video/quicktime'}
    allowed_types = allowed_image_types | allowed_video_types
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type: {file.content_type}. Allowed: images (jpg, png, gif, webp) and videos (mp4, webm, mov)"
        )
    
    # Validate file size (50MB max)
    MAX_SIZE = 50 * 1024 * 1024  # 50MB in bytes
    file_content = await file.read()
    file_size = len(file_content)
    
    if file_size > MAX_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: 50MB. Your file: {file_size / 1024 / 1024:.2f}MB"
        )
    
    # Check storage quota
    quota_summary = await get_user_quota_summary(db, user.id)
    if quota_summary.get('is_at_limit'):
        raise HTTPException(
            status_code=403,
            detail="Storage quota exceeded. Please delete some files to free up space."
        )
    
    # Determine file type
    file_type = 'image' if file.content_type in allowed_image_types else 'video'
    
    # Generate R2 key
    # Structure: users/{user_id}/assets/{filename}
    # To avoid filename collisions, we can prepend UUID or just rely on user knowing what they overwrite
    # Let's prepend a short UUID
    short_id = str(uuid.uuid4())[:8]
    safe_filename = file.filename.replace(" ", "_").lower()
    r2_key = f"users/{user.id}/assets/{short_id}_{safe_filename}"
    
    try:
        # Upload to R2
        file_obj = io.BytesIO(file_content)
        r2_result = r2_client.upload_fileobj(
            file_obj,
            r2_key,
            file.content_type
        )
        
        logger.info(f"✅ Uploaded asset to R2: {r2_key}")
        
        # Save to DB
        asset = await crud.create_user_asset(
            db=db,
            user_id=user.id,
            file_name=file.filename,
            file_type=file_type,
            r2_key=r2_result['r2_key'],
            r2_url=r2_result['r2_url'],
            size_bytes=r2_result['size_bytes'],
            mime_type=file.content_type
        )
        
        # Update user storage quota
        user.storage_used_bytes = (user.storage_used_bytes or 0) + file_size
        await db.commit()
        
        return AssetResponse(
            asset_id=str(asset.id),
            file_name=asset.file_name,
            file_type=asset.file_type,
            r2_url=asset.r2_url,
            size_bytes=asset.size_bytes,
            mime_type=asset.mime_type,
            created_at=asset.created_at.isoformat()
        )
        
    except Exception as e:
        logger.error(f"Failed to upload asset: {e}")
        raise HTTPException(status_code=500, detail="Failed to upload file")


@router.get("/assets", response_model=AssetListResponse)
async def get_user_assets(
    limit: int = Query(100, ge=1, le=500, description="Max assets to return"),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_user_from_clerk_header)
):
    """Get all cloud storage assets for authenticated user."""
    assets = await crud.get_user_assets(db, user.id, limit)
    
    asset_responses = [
        AssetResponse(
            asset_id=str(a.id),
            file_name=a.file_name,
            file_type=a.file_type,
            r2_url=a.r2_url,
            size_bytes=a.size_bytes,
            mime_type=a.mime_type,
            created_at=a.created_at.isoformat()
        )
        for a in assets
    ]
    
    return AssetListResponse(
        assets=asset_responses,
        total=len(assets)
    )


@router.delete("/assets/{asset_id}", response_model=DeleteAssetResponse)
async def delete_asset(
    asset_id: str,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_user_from_clerk_header)
):
    """Delete a cloud storage asset."""
    try:
        asset_uuid = uuid.UUID(asset_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid asset ID")
    
    # Get asset info before deletion for storage reclaim
    asset = await crud.get_user_asset(db, asset_uuid, user.id)
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    
    storage_reclaimed = asset.size_bytes
    
    try:
        # Delete from R2
        r2_client.delete_file(asset.r2_key)
        
        # Delete from DB
        await crud.delete_user_asset(db, asset_uuid, user.id)
        
        # Update user storage quota
        user.storage_used_bytes = max(0, (user.storage_used_bytes or 0) - storage_reclaimed)
        await db.commit()
        
        return DeleteAssetResponse(
            success=True,
            message=f"Asset '{asset.file_name}' deleted successfully",
            storage_reclaimed_mb=f"{bytes_to_mb(storage_reclaimed):.2f}"
        )
        
    except Exception as e:
        logger.error(f"Failed to delete asset {asset_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to delete asset")
