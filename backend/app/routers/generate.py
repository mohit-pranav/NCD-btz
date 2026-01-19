"""
NCD INAI - Generate Router (Refactored with New Architecture)
Complete rewrite using SessionService and UnifiedFileStore
"""

from typing import List, Dict, Any
from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from uuid import UUID
from bs4 import BeautifulSoup
import re
import logging

from app.services.new_session_service import SessionService
from app.infrastructure.storage.file_store import UnifiedFileStore
from app.api.dependencies import get_session_service, get_file_store
from app.agents.code_generator import code_generator
from app.agents.validator import validator
from app.services.enhanced_multipage_generator import enhanced_multi_page_generator
from app.core.exceptions import ValidationError, BlueprintNotFoundError
from app.database.models import SessionStatus
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


# ==================== Response Models ====================

class GenerateResponse(BaseModel):
    session_id: str
    success: bool
    files: List[str]
    preview_urls: Dict[str, str]  # Changed to dict of file -> URL
    message: str


class PreviewResponse(BaseModel):
    session_id: str
    preview_urls: Dict[str, str]
    files: List[str]


class FileContentResponse(BaseModel):
    file_path: str
    file_type: str
    content: str


class ValidationResult(BaseModel):
    valid: bool
    errors: dict


# ==================== Helper Functions ====================

def fix_html_structure(html_code: str) -> str:
    """
    Fix HTML structure issues:
    - Ensure correct CSS/JS paths
    - Add Tailwind CDN
    - Fix asset paths
    - Fix navigation links
    """
    soup = BeautifulSoup(html_code, 'html.parser')
    
    # Get head element
    head = soup.find('head')
    if not head:
        logger.warning("No <head> tag found in HTML")
        return html_code
    
    # CRITICAL FIX: Ensure Tailwind CDN script exists
    tailwind_script = soup.find('script', src=re.compile(r'cdn\.tailwindcss\.com'))
    if not tailwind_script:
        new_tailwind = soup.new_tag('script', src='https://cdn.tailwindcss.com')
        last_meta = head.find_all('meta')
        if last_meta:
            last_meta[-1].insert_after(new_tailwind)
        else:
            head.insert(0, new_tailwind)
        logger.info("✅ Added Tailwind CDN script")
    
    # CRITICAL FIX: Ensure CSS link tag exists
    css_link = soup.find('link', href='styles/main.css')
    if not css_link:
        any_css_link = soup.find('link', rel='stylesheet')
        if any_css_link and 'main.css' not in str(any_css_link.get('href', '')):
            any_css_link['href'] = 'styles/main.css'
            any_css_link['rel'] = 'stylesheet'
        else:
            new_css_link = soup.new_tag('link', rel='stylesheet', href='styles/main.css')
            tailwind = soup.find('script', src=re.compile(r'cdn\.tailwindcss\.com'))
            if tailwind:
                tailwind.insert_after(new_css_link)
            else:
                head.append(new_css_link)
        logger.info("✅ Fixed CSS link")
    
    # Fix scripts: Keep CDN scripts and main.js only
    scripts = soup.find_all('script')
    for script in scripts:
        src = script.get('src', '')
        if not (src == 'scripts/main.js' or 
                'cdn.tailwindcss.com' in src or
                'googleapis.com' in src or
                src.startswith('http')):
            script.decompose()
    
    # Ensure there's at least one main.js script
    if not soup.find('script', src='scripts/main.js'):
        new_script = soup.new_tag('script', src='scripts/main.js')
        if soup.body:
            soup.body.append(new_script)
        else:
            soup.append(new_script)
        logger.info("✅ Added main.js script")
    
    html_code = str(soup)
    
    # Fix asset paths (remove leading slash)
    html_code = re.sub(r'src=["\']/(assets/)', r'src="\1', html_code)
    html_code = re.sub(r'href=["\']/(assets/)', r'href="\1', html_code)
    
    # Fix navigation links for multi-page support
    def fix_nav_link(match):
        full_match = match.group(0)
        path = match.group(1)
        
        if path.endswith('.html'):
            return full_match
        
        if (path == "/" or path.startswith("http") or
            path.endswith((".css", ".js", ".jpg", ".png", ".gif", ".svg", ".webp", ".ico", ".pdf"))):
            return full_match
        
        page_names = ['about', 'services', 'contact', 'portfolio', 'products', 'blog', 'pricing', 'team', 'gallery']
        
        if path.startswith("#"):
            page_name = path.lstrip("#").lower()
            if page_name in page_names:
                return f'href="{page_name}.html"'
        elif path.startswith("/"):
            clean_path = path.lstrip("/")
            if not clean_path.endswith(".html"):
                clean_path += ".html"
            return f'href="{clean_path}"'
        
        return full_match
    
    html_code = re.sub(r'href=["\']([^"\']+)["\']', fix_nav_link, html_code)
    
    return html_code


def inject_r2_absolute_urls(html_code: str, session_id: str, r2_public_url: str) -> str:
    """
    🚀 CRITICAL FIX: Replace relative CSS/JS paths with absolute R2 URLs
    This allows HTML to work when served directly from R2 without backend proxy.
    
    Args:
        html_code: HTML string
        session_id: Session UUID
        r2_public_url: R2 public URL base
    
    Returns:
        HTML with absolute R2 URLs
    """
    # Build absolute URLs for CSS and JS
    css_r2_url = f"{r2_public_url}/sessions/{session_id}/styles/main.css"
    js_r2_url = f"{r2_public_url}/sessions/{session_id}/scripts/main.js"
    
    # Replace relative CSS path with absolute R2 URL
    html_code = re.sub(
        r'<link\s+[^>]*href=["\']styles/main\.css["\'][^>]*>',
        f'<link rel="stylesheet" href="{css_r2_url}">',
        html_code,
        flags=re.IGNORECASE
    )
    
    # Replace relative JS path with absolute R2 URL
    html_code = re.sub(
        r'<script\s+[^>]*src=["\']scripts/main\.js["\'][^>]*>',
        f'<script src="{js_r2_url}">',
        html_code,
        flags=re.IGNORECASE
    )
    
    logger.info(f"✅ Injected absolute R2 URLs (CSS: {css_r2_url}, JS: {js_r2_url})")
    
    return html_code


def parse_pages_from_markdown(blueprint_markdown: str) -> List[Dict[str, Any]]:
    """
    Parse page names from Markdown blueprint.
    
    Looks for level 3 headers (###) under the "Pages" section to extract page names.
    Returns a list of page dictionaries compatible with the old JSON format.
    
    Example Markdown:
        ## 📄 Pages
        
        ### 🏠 Home Page
        - Content...
        
        ### 📖 About Page
        - Content...
    
    Returns:
        [
            {"id": "home", "title": "Home", "slug": "/"},
            {"id": "about", "title": "About", "slug": "about"}
        ]
    """
    import re
    
    pages = []
    
    logger.info(f"🔍 Parsing blueprint (length: {len(blueprint_markdown)} chars)")
    logger.info(f"🔍 First 200 chars: {blueprint_markdown[:200]}")
    
    # Find the Pages section - improved regex
    # Match "## Pages" or "## 📄 Pages" and capture everything until next ## header or end
    pages_section_match = re.search(
        r'##\s+(?:📄\s*)?Pages.*?\n+(.*?)(?=\n##|\Z)', 
        blueprint_markdown, 
        re.DOTALL | re.IGNORECASE
    )
    
    if not pages_section_match:
        logger.warning("⚠️ No Pages section found in Markdown blueprint")
        # Fix: Cannot use backslash in f-string in Python < 3.12
        headers_found = re.findall(r'^##\s+(.+)$', blueprint_markdown, re.MULTILINE)
        logger.info(f"🔍 Blueprint headers: {headers_found}")
        return pages
    
    pages_text = pages_section_match.group(1)
    logger.info(f"🔍 Found Pages section (length: {len(pages_text)} chars)")
    logger.info(f"🔍 Pages section preview: {pages_text[:300]}")
    
    # Find all level 3 headers (###) which represent individual pages
    page_headers = re.findall(r'###\s+([^\n]+)', pages_text)
    logger.info(f"🔍 Found {len(page_headers)} page headers: {page_headers}")
    
    for header in page_headers:
        # Remove emojis and clean up the page name
        page_name = re.sub(r'[^\w\s-]', '', header).strip()
        
        # Extract the main page name (e.g., "Home Page" -> "Home")
        page_name = page_name.replace('Page', '').strip()
        
        # Generate slug and id
        page_id = page_name.lower().replace(' ', '_')
        
        # Determine slug
        # Determine slug
        is_home_candidate = page_name.lower() in ['home', 'index', 'main', 'landing', 'welcome']
        
        if is_home_candidate:
            slug = "/"
        else:
            slug = page_name.lower().replace(' ', '-')
        
        pages.append({
            "id": page_id,
            "title": page_name,
            "slug": slug,
            "sections": []
        })
    
    logger.info(f"🔍 Raw pages parsed from Markdown: {len(pages)} pages - {[p['title'] for p in pages]}")
    
    # CRITICAL FIX: Ensure we have exactly one Home page (index.html)
    # If no explicit home found, force the first page to be Home
    has_home = any(p['slug'] == '/' for p in pages)
    
    if not has_home and pages:
        logger.info(f"⚠️ No explicit Home page found, promoting first page '{pages[0]['title']}' to Home")
        pages[0]['slug'] = '/'
        pages[0]['id'] = 'home'
    elif not pages:
        # If absolutely NO pages found, inject default
        logger.warning("⚠️ No pages found at all, injecting default Home")
        pages.append({
            "id": "home",
            "title": "Home",
            "slug": "/",
            "sections": []
        })
    
    logger.info(f"📄 Final parsed pages from Markdown blueprint: {len(pages)} pages - {[p['title'] for p in pages]}")
    
    return pages


def extract_brand_name_from_markdown(blueprint_markdown: str) -> str:
    """
    Extract brand name from Markdown blueprint.
    
    Looks for the first H1 header which typically contains the business name.
    Example: "# 🌐 Restaurant Name Website Plan" -> "Restaurant Name"
    """
    import re
    
    # Find first H1 header
    h1_match = re.search(r'^#\s+([^\n]+)', blueprint_markdown, re.MULTILINE)
    
    if not h1_match:
        return "YourBrand"
    
    # Clean up the header (remove emojis and "Website Plan")
    header = h1_match.group(1)
    brand_name = re.sub(r'[^\w\s-]', '', header)  # Remove emojis
    brand_name = brand_name.replace('Website Plan', '').strip()
    
    return brand_name if brand_name else "YourBrand"


def extract_pages_from_answers(answers: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Extract pages from user's answers in the Questions step.
    
    Looks for answers containing page selections (usually question about 'which pages').
    This is more reliable than parsing from AI-generated Markdown blueprint.
    
    Args:
        answers: Dict of question_id -> answer
    
    Returns:
        List of page dictionaries
    """
    pages = []
    
    logger.info(f"🔍 Extracting pages from user answers. Total answer keys: {len(answers)}")
    logger.info(f"🔍 Answer keys: {list(answers.keys())}")
    
    # Common keys/patterns where page selection might be stored
    page_keywords = ['page', 'section', 'menu']
    
    for key, value in answers.items():
        logger.debug(f"🔍 Checking answer '{key}': type={type(value)}, value={value}")
        
        # Check if this looks like a pages question
        if isinstance(value, list) and len(value) > 0:
            # Check if values look like page names
            page_names = ['home', 'about', 'contact', 'services', 'products', 
                          'portfolio', 'gallery', 'blog', 'menu', 'team',
                          'pricing', 'faq', 'testimonials', 'destinations']
            
            # Count how many values match known page names
            matches = sum(1 for v in value if any(p in str(v).lower() for p in page_names))
            
            logger.debug(f"🔍 Answer '{key}' has {matches}/{len(value)} matches with known page names")
            
            if matches >= len(value) * 0.5:  # At least 50% match
                logger.info(f"✅ Found pages in answer '{key}': {value}")
                
                for page_name in value:
                    page_name_clean = str(page_name).strip()
                    page_id = page_name_clean.lower().replace(' ', '_')
                    
                    # Determine slug
                    if page_name_clean.lower() in ['home', 'index']:
                        slug = "/"
                    else:
                        slug = page_name_clean.lower().replace(' ', '-')
                    
                    pages.append({
                        "id": page_id,
                        "title": page_name_clean,
                        "slug": slug,
                        "sections": []
                    })
                
                break  # Found pages, stop looking
    
    if pages:
        logger.info(f"📄 Extracted {len(pages)} pages from answers: {[p['title'] for p in pages]}")
    else:
        logger.warning(f"⚠️ No pages found in user answers. Will try parsing from blueprint instead.")
    
    return pages


# ==================== Endpoints ====================

@router.post("/generate/{session_id}", response_model=GenerateResponse)
async def generate_website(
    session_id: str,
    session_service: SessionService = Depends(get_session_service),
    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """
    Generate website files from the confirmed blueprint.
    
    🔄 SYNCHRONOUS: Uploads all files to R2 before returning response
    
    This endpoint:
    1. Validates blueprint is confirmed
    2. Generates HTML/CSS/JS using AI
    3. Processes and fixes the code
    4. Generates multi-page if needed
    5. ✅ Uploads all files to R2
    6. ✅ Saves metadata to database
    7. Returns preview URLs with all files ready
    """
    # Parse UUID
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise ValidationError("session_id", "Invalid UUID format")
    
    # Get session
    session = await session_service.get_session(session_uuid)
    
    # Validate blueprint is confirmed
    if not session.blueprint_confirmed:
        raise ValidationError(
            "blueprint",
            "Blueprint not confirmed yet. Please confirm blueprint first."
        )
    
    if not session.blueprint:
        raise BlueprintNotFoundError(str(session_uuid))
    
    logger.info(f"🚀 Starting website generation for session {session_id}")
    
    # Generate code using AI
    logger.info("🤖 Generating code with AI...")
    code = await code_generator.generate(session.blueprint)
    
    # Validate code (non-blocking - just log warnings)
    validation = validator.validate_all(
        code.get("html", ""),
        code.get("css", ""),
        code.get("js", "")
    )
    
    if not validation.get("valid", False):
        logger.warning(f"⚠️ Validation warnings: {validation.get('errors', {})}")
    
    # Fix HTML structure
    if "html" in code:
        logger.info("🔧 Fixing HTML structure...")
        code["html"] = fix_html_structure(code["html"])
    
    # Generate multi-page if needed
    logger.info("=" * 60)
    logger.info("📄 STEP 1: DETECTING PAGES TO GENERATE")
    logger.info("=" * 60)
    pages = {}
    
    # PRIORITY 1: Try to extract pages from user's answers (most reliable)
    blueprint_pages = []
    if session.answers:
        logger.info(f"🔍 Attempting to extract pages from user answers...")
        blueprint_pages = extract_pages_from_answers(session.answers)
        if blueprint_pages:
            logger.info(f"✅ SUCCESS: Extracted pages from user answers")
    else:
        logger.info(f"⚠️ No user answers available, skipping answer extraction")
    
    # PRIORITY 2: If no pages from answers, try parsing from blueprint
    if not blueprint_pages:
        logger.info(f"🔍 No pages from answers, attempting to parse from blueprint...")
        if isinstance(session.blueprint, dict):
            # Old JSON format
            blueprint_pages = session.blueprint.get("pages", [])
            logger.info(f"📋 JSON blueprint: found {len(blueprint_pages)} pages")
        else:
            # New Markdown format - parse pages from markdown
            logger.info(f"📝 Markdown blueprint detected, parsing pages...")
            blueprint_pages = parse_pages_from_markdown(session.blueprint)
    
    logger.info("=" * 60)
    logger.info(f"📄 FINAL RESULT: {len(blueprint_pages)} pages to generate")
    logger.info(f"📄 Page details:")
    for i, p in enumerate(blueprint_pages, 1):
        logger.info(f"   {i}. {p.get('title', 'Untitled')} (slug: {p.get('slug', '/')}, filename: {'index.html' if p.get('slug') == '/' else p.get('slug', 'page').strip('/').replace('/', '-') + '.html'})")
    logger.info("=" * 60)
    
    if len(blueprint_pages) > 1:
        # Multi-page site - use enhanced generator for unique pages
        logger.info(f"🎨 Generating {len(blueprint_pages)} unique pages using PARALLEL generation...")
        
        # Extract theme - use default for Markdown blueprints
        if isinstance(session.blueprint, dict):
            theme = session.blueprint.get("theme", {})
            brand_name = session.blueprint.get("name", "YourBrand")
        else:
            # Markdown blueprint - use default theme and extract brand name
            theme = {
                "primaryColor": "#3B82F6",
                "secondaryColor": "#1E40AF",
                "accentColor": "#10B981",
                "backgroundColor": "#FFFFFF",
                "textColor": "#1F2937",
                "fontFamily": "Inter",
                "style": "modern"
            }
            brand_name = extract_brand_name_from_markdown(session.blueprint)
            logger.info(f"📝 Extracted brand name from Markdown: '{brand_name}'")
        
        # 🚀 OPTIMIZATION: Generate all pages in parallel using asyncio.gather
        import asyncio
        
        async def generate_single_page(page: Dict[str, Any]) -> tuple[str, str]:
            """Generate a single page and return (filename, html_content)"""
            page_slug = page.get("slug", "/")
            
            # Determine filename
            if page_slug == "/" or page_slug == "index":
                filename = "index.html"
            else:
                filename = f"{page_slug.strip('/').replace('/', '-')}.html"
            
            # Generate unique content for this page
            logger.info(f"  🎯 Generating {page.get('title', filename)}...")
            page_html = await enhanced_multi_page_generator.generate_page(
                page=page,
                all_pages=blueprint_pages,
                theme=theme,
                brand_name=brand_name
            )
            logger.info(f"  ✅ Generated {filename}")
            return (filename, page_html)
        
        # Generate all pages concurrently
        page_tasks = [generate_single_page(page) for page in blueprint_pages]
        page_results = await asyncio.gather(*page_tasks)
        
        # Convert results to dictionary
        pages = dict(page_results)
        
        logger.info("=" * 60)
        logger.info(f"✅ STEP 2 COMPLETE: All {len(pages)} pages generated in parallel!")
        logger.info(f"📄 Generated HTML files:")
        for filename in sorted(pages.keys()):
            logger.info(f"   - {filename}")
        logger.info("=" * 60)
        
        # 🚀 CRITICAL FIX: Inject absolute R2 URLs for all pages
        logger.info(f"🔗 Injecting absolute R2 URLs for direct preview...")
        for filename in pages.keys():
            pages[filename] = inject_r2_absolute_urls(
                pages[filename],
                session_id,
                settings.r2_public_url
            )
    else:
        # Single page site - use base HTML
        logger.info("Single page site detected - using base HTML")
        pages = {"index.html": code.get("html", "")}
        
        # 🚀 CRITICAL FIX: Inject absolute R2 URLs for single page too
        pages["index.html"] = inject_r2_absolute_urls(
            pages["index.html"],
            session_id,
            settings.r2_public_url
        )

    
    # 🔄 SYNCHRONOUS UPLOAD: Save all files to R2 immediately
    logger.info(f"📤 Uploading files to R2...")
    
    # Upload all files to R2 in parallel
    import asyncio
    import io
    
    async def upload_single_file(filename: str, content: str, file_type: str) -> Dict[str, Any]:
        """Upload a single file to R2 and return metadata"""
        # Convert string to bytes
        if isinstance(content, str):
            content_bytes = content.encode('utf-8')
        else:
            content_bytes = content
        
        file_size = len(content_bytes)
        
        # Generate R2 key
        r2_key = f"sessions/{session_uuid}/{filename}"
        
        # Determine MIME type
        ext = filename.split('.')[-1].lower()
        mime_types = {
            'html': 'text/html', 'css': 'text/css', 'js': 'application/javascript',
            'json': 'application/json', 'jpg': 'image/jpeg', 'png': 'image/png'
        }
        mime_type = mime_types.get(ext, 'application/octet-stream')
        
        # Upload to R2
        file_obj = io.BytesIO(content_bytes)
        r2_result = file_store.r2.upload_fileobj(file_obj, r2_key, mime_type)
        
        return {
            'filename': filename,
            'file_type': file_type,
            'r2_key': r2_result['r2_key'],
            'r2_url': r2_result['r2_url'],
            'size_bytes': r2_result['size_bytes'],
            'mime_type': mime_type
        }
    
    # Prepare upload tasks
    upload_tasks = []
    
    # HTML pages
    for filename, html_content in pages.items():
        upload_tasks.append(upload_single_file(filename, html_content, "html"))
    
    # CSS
    upload_tasks.append(upload_single_file("styles/main.css", code.get("css", "/* No CSS */"), "css"))
    
    # JS
    upload_tasks.append(upload_single_file("scripts/main.js", code.get("js", "// No JS"), "js"))
    
    # Execute all uploads in parallel
    upload_results = await asyncio.gather(*upload_tasks)
    logger.info(f"✅ Uploaded {len(upload_results)} files to R2")
    
    # Save metadata to database
    files_written = []
    for file_info in upload_results:
        try:
            await file_store.file_repo.create(
                session_id=session_uuid,
                file_name=file_info['filename'],
                file_path=file_info['r2_key'],
                file_type=file_info['file_type'],
                r2_key=file_info['r2_key'],
                r2_url=file_info['r2_url'],
                size_bytes=file_info['size_bytes'],
                mime_type=file_info['mime_type']
            )
            files_written.append(file_info['filename'])
        except Exception as e:
            logger.error(f"Failed to save metadata for {file_info['filename']}: {e}")
    
    # Update session status
    await session_service.update_session(
        session_uuid,
        status=SessionStatus.WEBSITE_GENERATED.value
    )
    
    logger.info(f"✅ All {len(files_written)} files saved to R2 and database!")
    
    # Build preview URLs
    preview_urls = {}
    for file_info in upload_results:
        preview_urls[file_info['filename']] = file_info['r2_url']
    
    return GenerateResponse(
        session_id=str(session_uuid),
        success=True,
        files=list(preview_urls.keys()),
        preview_urls=preview_urls,
        message=f"✅ Website generated! {len(preview_urls)} files ready."
    )


@router.get("/preview/{session_id}", response_model=PreviewResponse)
async def get_preview_url(
    session_id: str,
    session_service: SessionService = Depends(get_session_service),
    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """
    Get the preview URLs for a generated website.
    
    Returns URLs for all generated files.
    """
    # Parse UUID
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise ValidationError("session_id", "Invalid UUID format")
    
    # Get session
    session = await session_service.get_session(session_uuid)
    
    # Get all files
    files = await file_store.list_session_files(session_uuid)
    
    if not files:
        raise ValidationError(
            "files",
            "Website not generated yet. Generate website first."
        )
    
    # Build preview URLs dict
    preview_urls = {f['filename']: f['r2_url'] for f in files}
    filenames = [f['filename'] for f in files]
    
    return PreviewResponse(
        session_id=str(session_uuid),
        preview_urls=preview_urls,
        files=filenames
    )


@router.get("/files/{session_id}/{file_path:path}", response_model=FileContentResponse)
async def get_file_content(
    session_id: str,
    file_path: str,
    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """
    Get the content of a specific file.
    
    Downloads file from R2 and returns its content.
    """
    # Parse UUID
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise ValidationError("session_id", "Invalid UUID format")
    
    # Get file content
    content = await file_store.get_file(session_uuid, file_path)
    
    if content is None:
        raise ValidationError("file_path", f"File not found: {file_path}")
    
    # Determine file type
    if file_path.endswith(".html"):
        file_type = "html"
    elif file_path.endswith(".css"):
        file_type = "css"
    elif file_path.endswith(".js"):
        file_type = "javascript"
    else:
        file_type = "text"
    
    # Decode bytes to string
    if isinstance(content, bytes):
        content = content.decode('utf-8')
    
    return FileContentResponse(
        file_path=file_path,
        file_type=file_type,
        content=content
    )


@router.get("/preview/{session_id}/file", response_model=FileContentResponse)
async def get_preview_file_content(
    session_id: str,
    path: str = Query(..., description="File path relative to session root"),
    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """
    Get file content for preview (Compatibility Endpoint).
    Matches frontend expectation: /preview/{session_id}/file?path=...
    """
    return await get_file_content(session_id, path, file_store)


@router.get("/validate/{session_id}", response_model=ValidationResult)
async def validate_website(
    session_id: str,

    file_store: UnifiedFileStore = Depends(get_file_store)
):
    """
    Validate the generated website code.
    
    Checks HTML/CSS/JS for common issues.
    """
    # Parse UUID
    try:
        session_uuid = UUID(session_id)
    except ValueError:
        raise ValidationError("session_id", "Invalid UUID format")
    
    # Get files
    html = await file_store.get_file(session_uuid, "index.html")
    css = await file_store.get_file(session_uuid, "styles/main.css")
    js = await file_store.get_file(session_uuid, "scripts/main.js")
    
    # Decode if bytes
    html_str = html.decode('utf-8') if html and isinstance(html, bytes) else (html or "")
    css_str = css.decode('utf-8') if css and isinstance(css, bytes) else (css or "")
    js_str = js.decode('utf-8') if js and isinstance(js, bytes) else (js or "")
    
    # Validate
    result = validator.validate_all(html_str, css_str, js_str)
    
    return ValidationResult(
        valid=result["valid"],
        errors=result
    )
