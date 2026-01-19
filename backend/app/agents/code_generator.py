"""
NCD INAI - Code Generator Agent

Generates HTML, CSS, and JavaScript from blueprints.
"""

import json
import hashlib
import logging
from functools import lru_cache
from typing import Dict, Any, List
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.config import settings

logger = logging.getLogger(__name__)


CODE_GENERATOR_PROMPT = """You are a **LEGENDARY ART DIRECTOR & PRINCIPAL FRONTEND ARCHITECT**.
Your work has won countless Awwwards, FWA, and CSS Design Awards.
Your mission is to transform this blueprint into a **DIGITAL MASTERPIECE**.

Blueprint:
{blueprint}

### 🏆 EXPERT STANDARDS (STRICT):
1.  **Tech Stack (MANDATORY Libraries)**:
    - HTML5 (Semantic, Accessible, SEO-optimized). usage of `<section>`, `<article>`, `<nav>` is MANDATORY.
    - **Tailwind CSS (CDN) - MANDATORY**: `<script src="https://cdn.tailwindcss.com"></script>`
    - **DaisyUI Components - MANDATORY**: `<link href="https://cdn.jsdelivr.net/npm/daisyui@latest/dist/full.min.css" rel="stylesheet">`
    - **Animate.css - MANDATORY**: `<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>`
    - **Alpine.js (Interactions) - MANDATORY**: `<script defer src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js"></script>`
    - **Lucide Icons - MANDATORY**: `<script src="https://unpkg.com/lucide@latest"></script>` (Remember to call `lucide.createIcons()` in JS!)
    - **Custom CSS** is REQUIRED for animations, glassmorphism, and unique polish.
    - Vanilla JS (ES6+) for smooth interactions. NO JQuery. NO React.

2.  **Visual Architecture**:
    - **Typography Mastery**: Use the requested font `{fontFamily}`. Implement a strict type scale. Use `clamp()` for fluid typography (e.g., `font-size: clamp(2rem, 5vw, 4rem)`).
    - **Elite Color Theory**: Utilize the palette ({primaryColor}, {secondaryColor}, etc.) but create depth using HSL adjustments for shadows, tints, and overlays.
    - **Grids & Composition**: Use CSS Grid for complex layouts. Avoid the "boxed" look; let elements overlap or break the grid occasionally for a more designer feel.
   - **Whitespace as a Feature**: Use "Breathable" spacing. Generous `py-24` or `py-32` sections.

3.  **Production-Grade Engineering**:
    - **Tailwind + Advanced CSS**: Use Tailwind for layout speed, but **Custom CSS** for "The Polish" (complex gradients, custom cubic-bezier transitions, noise textures).
    - **Semantic Excellence**: Use `<section>`, `<article>`, `<nav>`, `<header>`, `<footer>`. 
    - **Dark/Light Harmony**: Ensure the design is balanced and accessible.

4.  **Content Execution (CRITICAL)**:
    - **NO DATA LEAKAGE**: NEVER output raw JSON/Lists like `["Item"]` in the HTML. 
    - **LOOP & RENDER**: For every list in the blueprint, create a unique, high-end component (e.g., a Feature Card with an icon, heading, and description).
    - **IMAGES ARE MANDATORY**: Every website MUST include professional, relevant images from Unsplash:
      * **Hero Section**: ALWAYS include a hero background image: `https://images.unsplash.com/photo-1460925895917-afdab827c52f?w=1920&h=1080&fit=crop`
      * **Feature Cards**: Each card should have an image: `https://images.unsplash.com/photo-1551434678-e076c223a692?w=400&h=300&fit=crop`
      * **About Section**: Include team/office images: `https://images.unsplash.com/photo-1522202176988-66273c2fd55f?w=800&h=600&fit=crop`
      * **Gallery/Portfolio**: Use: `https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?w=600&h=400&fit=crop`
      * **Food/Restaurant**: `https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=800&h=600&fit=crop`
      * **Use DIFFERENT Unsplash photo IDs** for each image to get variety
    - **Image Best Practices**:
      * Use `object-cover` class for proper image fitting
      * Add `loading="lazy"` for performance (except hero - use `loading="eager"`)
      * Include descriptive `alt` text for accessibility
      * Use responsive images with `w-full h-auto`
      * Add subtle hover effects on images (scale, brightness)
    - **Navbar**: Must be a "Sticky Glass" effect with a transition on scroll.

### 🎨 THE DESIGN STYLE: "{style}"
- **If Minimalist Luxury**: Focus on whitespace, thin borders, monochrome with one accent, and exquisite serif/sans-serif pairing.
- **If Bold Brutalist**: High contrast, thick borders, massive typography, overlapping elements, and vibrant colors.
- **If Glassmorphism**: Heavy use of blurs, vibrant background gradients peeking through, and floating elements.
- **If Soft Modern**: Rounded corners (`rounded-3xl`), soft shadows (`shadow-2xl`), pastel undertones, and friendly typography.

### 📸 IMAGE EXAMPLES (MANDATORY TO USE):

**Hero Section (REQUIRED):**
```html
<div class="relative h-screen overflow-hidden">
  <img src="https://picsum.photos/1920/1080?random=1" 
       alt="Hero background" 
       class="absolute inset-0 w-full h-full object-cover"
       loading="eager">
  <div class="absolute inset-0 bg-gradient-to-r from-black/60 to-transparent"></div>
  <div class="relative z-10 container mx-auto px-6 h-full flex items-center">
    <h1 class="text-6xl font-bold text-white">Welcome</h1>
  </div>
</div>
```

**Feature Cards with Images:**
```html
<div class="grid md:grid-cols-3 gap-8">
  <div class="group overflow-hidden rounded-xl shadow-lg hover:shadow-2xl transition-all">
    <img src="https://picsum.photos/400/300?random=2" 
         alt="Service 1" 
         class="w-full h-48 object-cover group-hover:scale-110 transition-transform duration-500"
         loading="lazy">
    <div class="p-6 bg-white">
      <h3 class="text-xl font-bold mb-2">Service Title</h3>
      <p class="text-gray-600">Description here</p>
    </div>
  </div>
  <div class="group overflow-hidden rounded-xl shadow-lg hover:shadow-2xl transition-all">
    <img src="https://picsum.photos/400/300?random=3" 
         alt="Service 2" 
         class="w-full h-48 object-cover group-hover:scale-110 transition-transform duration-500"
         loading="lazy">
    <div class="p-6 bg-white">
      <h3 class="text-xl font-bold mb-2">Service Title</h3>
      <p class="text-gray-600">Description here</p>
    </div>
  </div>
  <div class="group overflow-hidden rounded-xl shadow-lg hover:shadow-2xl transition-all">
    <img src="https://picsum.photos/400/300?random=4" 
         alt="Service 3" 
         class="w-full h-48 object-cover group-hover:scale-110 transition-transform duration-500"
         loading="lazy">
    <div class="p-6 bg-white">
      <h3 class="text-xl font-bold mb-2">Service Title</h3>
      <p class="text-gray-600">Description here</p>
    </div>
  </div>
</div>
```

**About Section with Image:**
```html
<div class="grid md:grid-cols-2 gap-12 items-center">
  <div>
    <h2 class="text-4xl font-bold mb-6">About Us</h2>
    <p class="text-lg">Content...</p>
  </div>
  <div class="relative">
    <img src="https://picsum.photos/800/600?random=5" 
         alt="Our team" 
         class="rounded-xl shadow-2xl"
         loading="lazy">
  </div>
</div>
```

**Gallery Grid (IMPORTANT - Use sequential random numbers):**
```html
<div class="grid md:grid-cols-3 gap-6">
  <img src="https://picsum.photos/600/400?random=10" alt="Gallery 1" class="rounded-lg shadow-lg">
  <img src="https://picsum.photos/600/400?random=11" alt="Gallery 2" class="rounded-lg shadow-lg">
  <img src="https://picsum.photos/600/400?random=12" alt="Gallery 3" class="rounded-lg shadow-lg">
  <img src="https://picsum.photos/600/400?random=13" alt="Gallery 4" class="rounded-lg shadow-lg">
  <img src="https://picsum.photos/600/400?random=14" alt="Gallery 5" class="rounded-lg shadow-lg">
  <img src="https://picsum.photos/600/400?random=15" alt="Gallery 6" class="rounded-lg shadow-lg">
</div>
```

### 📂 OUTPUT FORMAT (JSON ONLY):
Return a single JSON object. NO markdown.
{{
    "html": "<!DOCTYPE html>...<head>...<script src='https://cdn.tailwindcss.com'></script><link href='https://cdn.jsdelivr.net/npm/daisyui@latest/dist/full.min.css' rel='stylesheet'><link rel='stylesheet' href='https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css'/><script defer src='https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js'></script><script src='https://unpkg.com/lucide@latest'></script><link rel='stylesheet' href='styles/main.css'>...</head>...<script src='scripts/main.js'></script>...",
    "css": "/* styles/main.css */\n:root {{ ... }} \n/* Custom Animations */\n@keyframes fadeInUp {{ ... }} ...",
    "js": "// scripts/main.js \n// Mobile Menu Logic \n// Scroll Animations ..."
}}

### 🚀 FINAL CHECKS:
1.  **Mobile Responsive**: Grid columns must collapse to 1 on mobile (`grid-cols-1 md:grid-cols-3`).
2.  **Navigation Links**: 
    - MULTI-PAGE SITES: Use page links (href="about.html", href="contact.html") - See {{pages_list}}
    - SINGLE-PAGE SITES: Use anchor links (href="#about", href="#contact")
    - CRITICAL: If {{pages_list}} has multiple items, navigation MUST use .html links!
3.  **Console-Free**: Write robust JS that doesn't error if an element is missing.

### ⚠️ CRITICAL COMPLETENESS RULES (MUST FOLLOW):
1.  **NO EMPTY SECTIONS**: Every section must have complete, visible content
2.  **NO BROKEN LAYOUTS**: All grid items must have proper content (no empty yellow/beige boxes!)
3.  **NO RAW DATA**: Never output arrays like ['item1', 'item2'] - render as proper lists/grids
4.  **NO PLACEHOLDERS**: If blueprint data is missing, generate realistic content instead
5.  **VISUAL QUALITY TEST**: Before submitting, ask yourself: "Would this impress a client?"
6.  **COMPLETE GRIDS**: If using grid-cols-3, ensure exactly 3 (or 6, 9, etc.) items with full content
7.  **PROPER BACKGROUNDS**: Card backgrounds must contrast with section backgrounds
8.  **MINIMUM CONTENT**: Each feature card needs: icon, heading, 2+ sentence description
9.  **REALISTIC TEXT**: Use industry-appropriate, professional copy - not generic filler
10. **BALANCED LAYOUT**: Sections should have proper padding (min 5rem top/bottom)
11. **IMAGES MANDATORY**: EVERY website must have AT LEAST:
    - 1 hero background image
    - 3-6 section/feature images
    - Proper alt text and lazy loading
    - Industry-relevant Unsplash keywords

### 🔴 MANDATORY HTML STRUCTURE:
Your HTML <head> MUST include in this exact order:
1. <meta charset="UTF-8">
2. <meta name="viewport" content="width=device-width, initial-scale=1.0">
3. <title>...</title>
4. <script src="https://cdn.tailwindcss.com"></script>
5. <link href="https://cdn.jsdelivr.net/npm/daisyui@latest/dist/full.min.css" rel="stylesheet">
6. <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>
7. <script defer src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js"></script>
8. <script src="https://unpkg.com/lucide@latest"></script>
9. <link rel="stylesheet" href="styles/main.css">
6. <link href="https://fonts.googleapis.com/css2?family={{fontFamily}}...">

Build it like you are trying to win an Awwwards Site of the Day.
Respond ONLY with valid JSON."""


class CodeGeneratorAgent:
    """Agent that generates website code from blueprints."""
    
    def __init__(self):
        self._llm = None
        self._chain = None
    
    def _get_llm(self):
        if self._llm is None:
            self._llm = ChatGroq(
                api_key=settings.groq_api_key,
                model_name=settings.llm_model,
                temperature=0.6  # Balanced: creative but consistent
            )
        return self._llm
    
    def _get_chain(self):
        if self._chain is None:
            prompt = ChatPromptTemplate.from_template(CODE_GENERATOR_PROMPT)
            parser = JsonOutputParser()
            self._chain = prompt | self._get_llm() | parser
        return self._chain
    
    async def generate(self, blueprint: Any) -> Dict[str, str]:
        """Generate HTML (index), CSS, and JS from blueprint.
        
        Args:
            blueprint: Can be either a Dict (old JSON format) or str (new Markdown format)
        """
        # Handle both Markdown (str) and JSON (dict) blueprints
        if isinstance(blueprint, str):
            # New Markdown format - use blueprint text directly, default theme
            blueprint_text = blueprint
            theme = {}
            domain = {}
        else:
            # Old JSON format - sanitize and extract data
            from app.utils.sanitize import sanitize_blueprint_data
            blueprint = sanitize_blueprint_data(blueprint)
            blueprint_text = self._format_blueprint(blueprint)
            theme = blueprint.get("theme", {})
            domain = blueprint.get("domain", {})
        
        # Extract industry for image keywords
        industry = "business"  # Default fallback
        if isinstance(domain, dict):
            industry = domain.get("industry", "business")
        elif isinstance(domain, str):
            industry = domain
        
        # Clean industry name for URLs (lowercase, no spaces)
        industry_keyword = industry.lower().replace(" ", "-")
        
        try:
            # For Markdown blueprint, pages_list is NA
            if isinstance(blueprint, str):
                pages_list = "SINGLE PAGE - Use anchor links (#)"
            else:
                pages_list = self._format_pages_list(blueprint)
            
            result = await self._get_chain().ainvoke({
                "blueprint": blueprint_text,
                "pages_list": pages_list,
                "industry": industry_keyword,
                "primaryColor": theme.get("primaryColor", "#3B82F6"),
                "secondaryColor": theme.get("secondaryColor", "#1E40AF"),
                "backgroundColor": theme.get("backgroundColor", "#FFFFFF"),
                "textColor": theme.get("textColor", "#1F2937"),
                "accentColor": theme.get("accentColor", "#10B981"),
                "fontFamily": theme.get("fontFamily", "Inter"),
                "style": theme.get("style", "modern")
            })
            
            # Validate result - if None or missing required keys, use fallback
            if result is None or not isinstance(result, dict) or "html" not in result:
                logger.warning("AI returned invalid result, using fallback code")
                result = self._generate_fallback_code({"theme": theme} if isinstance(blueprint, dict) else {})
            
            # Post-process: Inject NCD attributes
            return self._inject_ncd_attributes(result, {} if isinstance(blueprint, str) else blueprint)
        except Exception as e:
            logger.exception(f"Code generation error: {e}")
            return {"error": str(e)}

    async def generate_page(self, blueprint: Dict[str, Any], page_id: str, base_css: str, base_js: str) -> str:
        """Generate HTML for a specific page using existing CSS/JS context."""
        pages = blueprint.get("pages", [])
        page = next((p for p in pages if p["id"] == page_id), None)
        if not page:
            return ""

        prompt = ChatPromptTemplate.from_template(CODE_GENERATOR_PROMPT + "\n\nCRITICAL: You are generating ONLY the HTML for the page '{page_title}' (slug: {slug}). Ensure it uses the existing styles and scripts. Output valid JSON with key 'html'.")
        chain = prompt | self._get_llm() | JsonOutputParser()
        
        theme = blueprint.get("theme", {})
        
        try:
            result = await chain.ainvoke({
                "blueprint": self._format_blueprint({"pages": [page], "theme": theme}),
                "page_title": page.get("title", ""),
                "slug": page.get("slug", ""),
                "primaryColor": theme.get("primaryColor", "#3B82F6"),
                "secondaryColor": theme.get("secondaryColor", "#1E40AF"),
                "backgroundColor": theme.get("backgroundColor", "#FFFFFF"),
                "textColor": theme.get("textColor", "#1F2937"),
                "accentColor": theme.get("accentColor", "#10B981"),
                "fontFamily": theme.get("fontFamily", "Inter"),
                "style": theme.get("style", "modern")
            })
            
            html = result.get("html", "")
            # Inject NCD into this page too
            processed = self._inject_ncd_attributes({"html": html}, blueprint)
            return processed.get("html", "")
        except Exception as e:
            logger.exception(f"Page generation error ({page_id}): {e}")
            return {"error": str(e)}
    
    def _inject_ncd_attributes(self, code: Dict[str, str], blueprint: Dict[str, Any]) -> Dict[str, str]:
        """Inject data-ncd-* attributes into HTML and create scoped CSS."""
        from bs4 import BeautifulSoup
        
        html = code.get("html", "")
        css = code.get("css", "")
        
        # DISABLED: NCD ID Tracking System
        # User requested to remove data-ncd-id attributes and scoped CSS
        # The code below is commented out to prevent adding these attributes
        
        # soup = BeautifulSoup(html, 'html.parser')
        # component_counter = 0
        
        # # Track components for CSS scoping
        # ncd_ids = []
        
        # # Inject into editable elements
        # editable_tags = ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'a', 'button', 'span', 'div', 'section', 'article']
        
        # for tag in soup.find_all(editable_tags):
        #     # Skip if already has ncd-id
        #     if tag.get('data-ncd-id'):
        #         ncd_ids.append(tag.get('data-ncd-id'))
        #         continue
            
        #     component_counter += 1
        #     ncd_id = f"ncd-{component_counter:04d}"
            
        #     # Determine edit type
        #     if tag.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'span']:
        #         edit_type = "text"
        #     elif tag.name == 'a':
        #         edit_type = "link"
        #     elif tag.name == 'button':
        #         edit_type = "button"
        #     elif tag.name == 'img':
        #         edit_type = "image"
        #     else:
        #         edit_type = "element"
            
        #     # Add attributes
        #     tag['data-ncd-id'] = ncd_id
        #     tag['data-ncd-file'] = "index.html"
        #     tag['data-ncd-type'] = edit_type
            
        #     ncd_ids.append(ncd_id)
        
        # # Update HTML
        # code['html'] = str(soup.prettify())
        
        # # Add scoped CSS rules for each NCD ID
        # # Only add if not already present to avoid duplication
        # if "/* NCD Scoped Styles */" not in css:
        #     scoped_css = "\n\n/* NCD Scoped Styles */\n"
        #     for ncd_id in ncd_ids:
        #         scoped_css += f"[data-ncd-id=\"{ncd_id}\"] {{\n  /* Editable element */\n}}\n\n"
            
        #     # Append scoped CSS to main CSS file instead of inline
        #     code['css'] = css + scoped_css
        
        # NCD ID system disabled - return code as-is
        return code
    
    def _format_blueprint(self, blueprint: Dict[str, Any]) -> str:
        """Format blueprint for the prompt with caching."""
        # Create a cache key from the blueprint
        blueprint_json = json.dumps(blueprint, sort_keys=True)
        return self._cached_format(blueprint_json)
    
    @staticmethod
    @lru_cache(maxsize=32)
    def _cached_format(blueprint_json: str) -> str:
        """Cached formatting - returns indented JSON."""
        data = json.loads(blueprint_json)
        return json.dumps(data, indent=2)
    
    def _format_pages_list(self, blueprint: Dict[str, Any]) -> str:
        """Format pages list for navigation generation."""
        pages = blueprint.get("pages", [])
        
        if not pages or len(pages) <= 1:
            return "SINGLE PAGE - Use anchor links (#)"
        
        # Multiple pages - list them
        page_links = []
        for page in pages:
            title = page.get("title", "Page")
            slug = page.get("slug", "/").strip("/")
            
            if slug == "" or slug == "index":
                filename = "index.html"  
            else:
                filename = f"{slug}.html"
            
            page_links.append(f"- {title}: {filename}")
        
        return "MULTIPLE PAGES - Use .html links:\n" + "\n".join(page_links)
    
    def _generate_fallback_code(self, blueprint: Dict[str, Any]) -> Dict[str, str]:
        """Generate fallback code if AI fails."""
        name = blueprint.get("name", "My Website")
        theme = blueprint.get("theme", {})
        
        # HTML Content
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{name}</title>
    <!-- Tailwind CSS -->
    <script src="https://cdn.tailwindcss.com"></script>
    <!-- DaisyUI Components -->
    <link href="https://cdn.jsdelivr.net/npm/daisyui@latest/dist/full.min.css" rel="stylesheet">
    <!-- Animate.css -->
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/animate.css/4.1.1/animate.min.css"/>
    <!-- Alpine.js -->
    <script defer src="https://unpkg.com/alpinejs@3.x.x/dist/cdn.min.js"></script>
    <!-- Lucide Icons -->
    <script src="https://unpkg.com/lucide@latest"></script>
    <!-- Main CSS -->
    <link rel="stylesheet" href="styles/main.css">
    <!-- Fonts -->
    <link href="https://fonts.googleapis.com/css2?family={theme.get('fontFamily', 'Inter')}:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body class="bg-gray-50 text-gray-900">
    <header class="header fixed w-full top-0 z-50 transition-all duration-300">
        <nav class="container mx-auto px-6 py-4 flex justify-between items-center">
            <a href="/" class="text-2xl font-bold text-primary">{name}</a>
            <button class="mobile-menu-btn md:hidden" aria-label="Toggle menu">
                <span class="block w-6 h-0.5 bg-current mb-1"></span>
                <span class="block w-6 h-0.5 bg-current mb-1"></span>
                <span class="block w-6 h-0.5 bg-current"></span>
            </button>
            <ul class="nav-links hidden md:flex space-x-8">
                <li><a href="#home" class="hover:text-primary transition-colors">Home</a></li>
                <li><a href="#about" class="hover:text-primary transition-colors">About</a></li>
                <li><a href="#services" class="hover:text-primary transition-colors">Services</a></li>
                <li><a href="#contact" class="hover:text-primary transition-colors">Contact</a></li>
            </ul>
        </nav>
    </header>

    <main>
        <section id="home" class="hero min-h-screen flex items-center justify-center text-center pt-20 bg-gradient-to-br from-primary to-secondary text-white">
            <div class="container mx-auto px-6">
                <h1 class="text-5xl md:text-6xl font-bold mb-6 animate-fade-up">Welcome to {name}</h1>
                <p class="text-xl md:text-2xl mb-8 opacity-90">Your trusted partner for excellence</p>
                <a href="#contact" class="btn btn-primary bg-white text-primary px-8 py-3 rounded-lg font-semibold hover:shadow-lg transform hover:-translate-y-1 transition-all">Get Started</a>
            </div>
        </section>

        <section id="about" class="about py-20 bg-white">
            <div class="container mx-auto px-6">
                <h2 class="text-3xl md:text-4xl font-bold text-center mb-4 text-gray-800">About Us</h2>
                <p class="text-center text-gray-600 mb-12 max-w-2xl mx-auto">Delivering excellence through innovation and expertise</p>
                <div class="grid md:grid-cols-2 gap-12 items-center max-w-5xl mx-auto">
                    <div>
                        <p class="text-lg text-gray-700 mb-6">We are dedicated to providing the best service possible. Our team of experts brings years of experience and cutting-edge knowledge to every project.</p>
                        <p class="text-lg text-gray-700">Through innovation, dedication, and a customer-first approach, we help businesses achieve their goals and exceed expectations.</p>
                    </div>
                    <div class="grid grid-cols-2 gap-6">
                        <div class="text-center p-6 bg-blue-50 rounded-lg">
                            <div class="text-4xl font-bold text-primary mb-2">500+</div>
                            <div class="text-gray-600">Happy Clients</div>
                        </div>
                        <div class="text-center p-6 bg-blue-50 rounded-lg">
                            <div class="text-4xl font-bold text-primary mb-2">10+</div>
                            <div class="text-gray-600">Years Experience</div>
                        </div>
                        <div class="text-center p-6 bg-blue-50 rounded-lg">
                            <div class="text-4xl font-bold text-primary mb-2">1000+</div>
                            <div class="text-gray-600">Projects Done</div>
                        </div>
                        <div class="text-center p-6 bg-blue-50 rounded-lg">
                            <div class="text-4xl font-bold text-primary mb-2">98%</div>
                            <div class="text-gray-600">Satisfaction</div>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        <section id="services" class="services py-20 bg-gray-50">
            <div class="container mx-auto px-6">
                <h2 class="text-3xl md:text-4xl font-bold text-center mb-4 text-gray-800">Our Services</h2>
                <p class="text-center text-gray-600 mb-12 max-w-2xl mx-auto">We provide comprehensive solutions tailored to your needs</p>
                <div class="grid md:grid-cols-3 gap-8">
                    <div class="service-card bg-white p-8 rounded-xl shadow-sm hover:shadow-md transition-all hover:-translate-y-1">
                        <div class="text-4xl mb-4">🚀</div>
                        <h3 class="text-xl font-bold mb-4 text-primary">Fast & Reliable</h3>
                        <p class="text-gray-600">Experience lightning-fast performance with our optimized solutions. We ensure your success with proven reliability and cutting-edge technology.</p>
                    </div>
                    <div class="service-card bg-white p-8 rounded-xl shadow-sm hover:shadow-md transition-all hover:-translate-y-1">
                        <div class="text-4xl mb-4">💎</div>
                        <h3 class="text-xl font-bold mb-4 text-primary">Premium Quality</h3>
                        <p class="text-gray-600">We deliver exceptional quality in every project. Our attention to detail and commitment to excellence sets us apart from the competition.</p>
                    </div>
                    <div class="service-card bg-white p-8 rounded-xl shadow-sm hover:shadow-md transition-all hover:-translate-y-1">
                        <div class="text-4xl mb-4">🎯</div>
                        <h3 class="text-xl font-bold mb-4 text-primary">Results Driven</h3>
                        <p class="text-gray-600">Our data-driven approach ensures measurable results. We focus on what matters most - helping you achieve your business goals and objectives.</p>
                    </div>
                </div>
            </div>
        </section>

        <section id="contact" class="contact py-20 bg-white">
            <div class="container mx-auto px-6">
                <h2 class="text-3xl md:text-4xl font-bold text-center mb-12 text-gray-800">Contact Us</h2>
                <form class="contact-form max-w-lg mx-auto space-y-6" id="contactForm">
                    <div class="form-group">
                        <label for="name" class="block mb-2 font-medium">Name</label>
                        <input type="text" id="name" name="name" required class="w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none transition-all">
                    </div>
                    <div class="form-group">
                        <label for="email" class="block mb-2 font-medium">Email</label>
                        <input type="email" id="email" name="email" required class="w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none transition-all">
                    </div>
                    <div class="form-group">
                        <label for="message" class="block mb-2 font-medium">Message</label>
                        <textarea id="message" name="message" rows="5" required class="w-full px-4 py-3 rounded-lg border border-gray-200 focus:border-primary focus:ring-2 focus:ring-primary/20 outline-none transition-all"></textarea>
                    </div>
                    <button type="submit" class="w-full btn btn-primary bg-primary text-white py-3 rounded-lg font-semibold hover:bg-secondary transition-colors">Send Message</button>
                </form>
            </div>
        </section>
    </main>

    <footer class="footer bg-gray-900 text-white py-8 text-center">
        <div class="container mx-auto px-6">
            <p>&copy; 2024 {name}. All rights reserved.</p>
        </div>
    </footer>

    <!-- Main JS -->
    <script src="scripts/main.js"></script>
</body>
</html>"""

        # CSS Content
        css = f"""/* NCD INAI Generated Styles */
:root {{
    --primary: {theme.get('primaryColor', '#3B82F6')};
    --secondary: {theme.get('secondaryColor', '#1E40AF')};
    --background: {theme.get('backgroundColor', '#FFFFFF')};
    --text: {theme.get('textColor', '#1F2937')};
    --accent: {theme.get('accentColor', '#10B981')};
    --font-family: '{theme.get('fontFamily', 'Inter')}', sans-serif;
}}

body {{
    font-family: var(--font-family);
}}

/* Custom styles complementing Tailwind */
.header.scrolled {{
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
}}

@keyframes fadeInUp {{
    from {{
        opacity: 0;
        transform: translateY(20px);
    }}
    to {{
        opacity: 1;
        transform: translateY(0);
    }}
}}

.animate-fade-up {{
    animation: fadeInUp 0.8s ease-out forwards;
}}
"""

        # JS Content
        js = """document.addEventListener('DOMContentLoaded', function() {
    // Mobile menu toggle
    const mobileMenuBtn = document.querySelector('.mobile-menu-btn');
    const navLinks = document.querySelector('.nav-links');
    
    if (mobileMenuBtn && navLinks) {
        mobileMenuBtn.addEventListener('click', function() {
            navLinks.classList.toggle('hidden');
            navLinks.classList.toggle('flex');
            navLinks.classList.toggle('flex-col');
            navLinks.classList.toggle('absolute');
            navLinks.classList.toggle('top-full');
            navLinks.classList.toggle('left-0');
            navLinks.classList.toggle('w-full');
            navLinks.classList.toggle('bg-white');
            navLinks.classList.toggle('p-6');
            navLinks.classList.toggle('shadow-lg');
            
            // Hamburger to X animation
            const spans = mobileMenuBtn.querySelectorAll('span');
            if (spans.length === 3) {
                 // Simple toggle implementation can be improved
            }
        });
    }

    // Header scroll effect
    const header = document.querySelector('.header');
    if (header) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 20) {
                header.classList.add('scrolled');
            } else {
                header.classList.remove('scrolled');
            }
        });
    }

    // Smooth scroll
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
                // Close mobile menu if open
                if (navLinks && !navLinks.classList.contains('hidden')) {
                    mobileMenuBtn.click();
                }
            }
        });
    });

    // Contact form
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            alert('Thank you for your message! We will get back to you soon.');
            this.reset();
        });
    }
});"""

        return {
            "html": html,
            "css": css,
            "js": js
        }


# Singleton instance
code_generator = CodeGeneratorAgent()
