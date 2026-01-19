"""
NCD INAI - Theme Generator Service

Generates random theme options for website customization.
"""

import random
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)


# Color palettes organized by mood/style
COLOR_PALETTES = [
    # Blues
    {"primary": "#0ea5e9", "secondary": "#0284c7", "accent": "#06b6d4", "name": "Ocean", "mood": "Professional"},
    {"primary": "#3b82f6", "secondary": "#2563eb", "accent": "#60a5fa", "name": "Sky", "mood": "Trustworthy"},
    {"primary": "#6366f1", "secondary": "#4f46e5", "accent": "#818cf8", "name": "Indigo", "mood": "Modern"},
    
    # Greens
    {"primary": "#10b981", "secondary": "#059669", "accent": "#34d399", "name": "Emerald", "mood": "Natural"},
    {"primary": "#22c55e", "secondary": "#16a34a", "accent": "#4ade80", "name": "Forest", "mood": "Fresh"},
    {"primary": "#84cc16", "secondary": "#65a30d", "accent": "#a3e635", "name": "Lime", "mood": "Energetic"},
    
    # Warm Colors
    {"primary": "#f59e0b", "secondary": "#d97706", "accent": "#fbbf24", "name": "Sunset", "mood": "Vibrant"},
    {"primary": "#f97316", "secondary": "#ea580c", "accent": "#fb923c", "name": "Orange", "mood": "Creative"},
    {"primary": "#ef4444", "secondary": "#dc2626", "accent": "#f87171", "name": "Crimson", "mood": "Bold"},
    
    # Purples & Pinks
    {"primary": "#8b5cf6", "secondary": "#7c3aed", "accent": "#a78bfa", "name": "Purple", "mood": "Elegant"},
    {"primary": "#d946ef", "secondary": "#c026d3", "accent": "#e879f9", "name": "Fuchsia", "mood": "Creative"},
    {"primary": "#ec4899", "secondary": "#db2777", "accent": "#f472b6", "name": "Rose", "mood": "Playful"},
    
    # Neutrals & Luxury
    {"primary": "#d4af37", "secondary": "#b8860b", "accent": "#ffd700", "name": "Gold", "mood": "Luxury"},
    {"primary": "#78716c", "secondary": "#57534e", "accent": "#a8a29e", "name": "Stone", "mood": "Sophisticated"},
    {"primary": "#64748b", "secondary": "#475569", "accent": "#94a3b8", "name": "Slate", "mood": "Corporate"},
    
    # Dark Themes
    {"primary": "#6366f1", "secondary": "#4f46e5", "accent": "#818cf8", "name": "Dark Indigo", "mood": "Modern Dark", "dark": True},
    {"primary": "#14b8a6", "secondary": "#0d9488", "accent": "#2dd4bf", "name": "Dark Teal", "mood": "Tech", "dark": True},
    {"primary": "#f43f5e", "secondary": "#e11d48", "accent": "#fb7185", "name": "Dark Rose", "mood": "Bold Dark", "dark": True},
]

# Design styles
DESIGN_STYLES = [
    "Glassmorphism",
    "Minimalist",
    "Modern",
    "Bold",
    "Elegant",
    "Soft",
    "Corporate",
    "Creative",
    "Playful",
    "Professional",
]


def generate_random_themes(count: int = 6, domain: str = None) -> List[Dict[str, Any]]:
    """Generate random theme options.
    
    Args:
        count: Number of themes to generate (default 6)
        domain: Optional domain to influence theme selection
    
    Returns:
        List of theme dictionaries
    """
    # Shuffle palettes and pick random ones
    shuffled_palettes = random.sample(COLOR_PALETTES, min(count, len(COLOR_PALETTES)))
    
    themes = []
    for i, palette in enumerate(shuffled_palettes):
        is_dark = palette.get("dark", False)
        
        theme = {
            "id": f"theme_{i+1}",
            "name": f"{palette['name']} {random.choice(DESIGN_STYLES)}",
            "colors": {
                "primaryColor": palette["primary"],
                "secondaryColor": palette["secondary"],
                "accentColor": palette["accent"],
                "backgroundColor": "#0f172a" if is_dark else "#ffffff",
                "textColor": "#f1f5f9" if is_dark else "#1f2937",
            },
            "mood": palette["mood"],
            "isDark": is_dark,
        }
        themes.append(theme)
    
    return themes


def get_theme_by_id(theme_id: str, themes: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """Find a theme by its ID."""
    for theme in themes:
        if theme["id"] == theme_id:
            return theme
    return None


# Default theme for fallback
DEFAULT_THEME = {
    "id": "default",
    "name": "Modern Blue",
    "colors": {
        "primaryColor": "#3b82f6",
        "secondaryColor": "#2563eb",
        "accentColor": "#60a5fa",
        "backgroundColor": "#ffffff",
        "textColor": "#1f2937",
    },
    "mood": "Professional",
    "isDark": False,
}
