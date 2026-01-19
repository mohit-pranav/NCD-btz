"""
NCD INAI - Google Fonts Router

Fetches and serves Google Fonts for website customization.
"""

import httpx
import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Cache for fonts (to avoid repeated API calls)
_fonts_cache: Optional[List[Dict[str, Any]]] = None


class FontInfo(BaseModel):
    family: str
    category: str
    variants: List[str]
    subsets: List[str]


class FontsResponse(BaseModel):
    fonts: List[FontInfo]
    total: int


# Popular fonts fallback (if API fails or no key)
POPULAR_FONTS = [
    {"family": "Inter", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Roboto", "category": "sans-serif", "variants": ["400", "500", "700"], "subsets": ["latin"]},
    {"family": "Poppins", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Outfit", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Montserrat", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Open Sans", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Lato", "category": "sans-serif", "variants": ["400", "700"], "subsets": ["latin"]},
    {"family": "Nunito", "category": "sans-serif", "variants": ["400", "600", "700"], "subsets": ["latin"]},
    {"family": "Raleway", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Playfair Display", "category": "serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Merriweather", "category": "serif", "variants": ["400", "700"], "subsets": ["latin"]},
    {"family": "Source Sans Pro", "category": "sans-serif", "variants": ["400", "600", "700"], "subsets": ["latin"]},
    {"family": "Ubuntu", "category": "sans-serif", "variants": ["400", "500", "700"], "subsets": ["latin"]},
    {"family": "Oswald", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Quicksand", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Work Sans", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Fira Sans", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "DM Sans", "category": "sans-serif", "variants": ["400", "500", "700"], "subsets": ["latin"]},
    {"family": "Lexend", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
    {"family": "Space Grotesk", "category": "sans-serif", "variants": ["400", "500", "600", "700"], "subsets": ["latin"]},
]


async def fetch_google_fonts(limit: int = 50) -> List[Dict[str, Any]]:
    """Fetch fonts from Google Fonts API.
    
    Falls back to popular fonts list if API key not configured or request fails.
    """
    global _fonts_cache
    
    # Return cached fonts if available
    if _fonts_cache is not None:
        return _fonts_cache[:limit]
    
    google_fonts_api_key = getattr(settings, 'google_fonts_api_key', None)
    
    if not google_fonts_api_key:
        logger.info("No Google Fonts API key configured, using fallback fonts")
        _fonts_cache = POPULAR_FONTS
        return POPULAR_FONTS[:limit]
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                "https://www.googleapis.com/webfonts/v1/webfonts",
                params={
                    "key": google_fonts_api_key,
                    "sort": "popularity"
                },
                timeout=10.0
            )
            response.raise_for_status()
            data = response.json()
            
            fonts = []
            for item in data.get("items", [])[:limit]:
                fonts.append({
                    "family": item["family"],
                    "category": item["category"],
                    "variants": item["variants"],
                    "subsets": item["subsets"],
                })
            
            _fonts_cache = fonts
            return fonts
            
    except Exception as e:
        logger.warning(f"Failed to fetch Google Fonts: {e}, using fallback")
        _fonts_cache = POPULAR_FONTS
        return POPULAR_FONTS[:limit]


@router.get("/fonts", response_model=FontsResponse)
async def get_fonts(limit: int = 20):
    """Get list of available Google Fonts.
    
    Args:
        limit: Maximum number of fonts to return (default 20, max 50)
    """
    limit = min(limit, 50)
    fonts = await fetch_google_fonts(limit)
    
    return FontsResponse(
        fonts=[FontInfo(**f) for f in fonts],
        total=len(fonts)
    )


@router.get("/fonts/{font_family}/css")
async def get_font_css(font_family: str, weights: str = "400,500,600,700"):
    """Get the CSS import URL for a specific font.
    
    Args:
        font_family: Font family name (e.g., "Inter")
        weights: Comma-separated font weights
    """
    # Format font family for URL (replace spaces with +)
    formatted_family = font_family.replace(" ", "+")
    
    # Build Google Fonts URL
    css_url = f"https://fonts.googleapis.com/css2?family={formatted_family}:wght@{weights.replace(',', ';')}&display=swap"
    
    return {
        "family": font_family,
        "css_url": css_url,
        "css_import": f'@import url("{css_url}");',
        "link_tag": f'<link href="{css_url}" rel="stylesheet">'
    }
