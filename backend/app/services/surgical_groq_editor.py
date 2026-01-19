"""
NCD INAI - Surgical Groq Editor Service

This service handles "surgical" edits to the website - taking the existing HTML/CSS
and modification instructions, and using an LLM to produce the updated code.
"""

import logging
import json
from typing import Dict, Any, Optional, List
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from app.config import settings

logger = logging.getLogger(__name__)

class SurgicalGroqEditor:
    """
    AI Editor that can modify existing website code based on natural language instructions.
    Supports editing multiple HTML pages.
    """
    
    def __init__(self):
        self._llm = None
        self._chain = None
        
    def _get_llm(self):
        if self._llm is None:
            # 🚀 Use faster model for chat editing (70B is much faster than 120B)
            self._llm = ChatGroq(
                api_key=settings.groq_api_key,
                model_name="llama-3.3-70b-versatile",  # Fast model for editing
                temperature=0.4  # Lower temperature for more precise editing
            )
        return self._llm
    
    def _get_chain(self):
        if self._chain is None:
            # The Prompt - updated to handle multiple HTML files
            SYSTEM_PROMPT = """You are an EXPERT FRONTEND DEVELOPER & UI DESIGNER.
Your task is to MODIFY the provided website files based on the User's Request.

### INPUTS:
1. **User Request**: What the user wants to change.
2. **HTML Files**: A dictionary of ALL HTML files in the website (filename -> content).
3. **Current CSS**: The main CSS file.

### INSTRUCTIONS:
1. **Analyze** the User Request carefully. IDENTIFY which page/file needs to be modified.
2. **If user mentions a specific page** (like "our-legacy page", "about page", "contact page"), find and modify that file.
3. **If user wants a global change** (like "change all colors to blue"), update the CSS file.
4. **Execute** the changes. You can:
   - Add new sections
   - Modify existing text/content
   - Change styles/colors/layout
   - Fix bugs
5. **Maintain** the existing structure and class naming conventions (Tailwind CSS).
6. **Ensure** responsive design (mobile-first).

### RESPONSE FORMAT (JSON ONLY):
Return a SINGLE JSON object with these keys:
{{
    "success": true,
    "message": "A short, friendly description of what you changed",
    "modified_files": {{
        "filename.html": "FULL UPDATED HTML CONTENT",
        "another-page.html": "FULL UPDATED HTML CONTENT"
    }},
    "css": "THE FULL COMPLETE UPDATED CSS CODE (or null if no css changes)"
}}

### IMPORTANT:
- **modified_files**: Only include files that YOU CHANGED. Don't include unchanged files.
- **Use exact filenames**: Use the exact filename from the input (e.g., "our-legacy.html" not "legacy.html").
- **RETURN FULL CODE**: For each modified file, return the ENTIRE file content.
- **VALID JSON**: Ensure the output is valid JSON. Escape characters properly.
- **NO MARKDOWN**: Do not wrap in ```json blocks. Just raw JSON.

"""
            prompt = ChatPromptTemplate.from_template(
                SYSTEM_PROMPT + 
                "\n\nUSER REQUEST: {user_request}\n\nHTML FILES:\n{html_files}\n\nCURRENT CSS:\n{current_css}\n"
            )
            parser = JsonOutputParser()
            self._chain = prompt | self._get_llm() | parser
            
        return self._chain

    async def modify_website(
        self, 
        user_request: str, 
        html_files: Dict[str, str],
        current_css: str,
        chat_history: List[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Apply changes to the website based on user request.
        
        Args:
            user_request: The current user request
            html_files: Dict of filename -> HTML content
            current_css: The main.css content
            chat_history: Previous conversation messages [{"role": "user/ai", "content": "..."}]
        """
        try:
            if not html_files:
                return {
                    "success": False,
                    "message": "Cannot modify empty website. Please generate one first.",
                    "modified_files": {},
                    "css": current_css
                }

            logger.info(f"Surgical Edit Request: {user_request}")
            logger.info(f"Available files: {list(html_files.keys())}")
            logger.info(f"Chat history entries: {len(chat_history) if chat_history else 0}")
            
            # 🚀 SMART FILE SELECTION - Only send relevant file(s) to AI
            request_lower = user_request.lower()
            selected_files = {}
            is_css_only = False
            
            # Check if user wants ALL pages modified
            all_pages_keywords = ['all page', 'every page', 'all file', 'every file', 'everywhere', 'whole website', 'entire website', 'all html', 'badhi file', 'badha page']
            wants_all_pages = any(kw in request_lower for kw in all_pages_keywords)
            
            if wants_all_pages:
                # User wants all pages - send all files
                selected_files = html_files
                logger.info("📄 User requested ALL pages - sending all files")
            # Detect if this is a CSS-only change (colors, styles)
            elif any(kw in request_lower for kw in ['color', 'colour', 'background', 'font', 'style', 'theme', 'dark', 'light', 'pink', 'blue', 'red', 'green', 'yellow', 'purple', 'primary']) and not any(kw in request_lower for kw in ['text', 'heading', 'title', 'add', 'remove', 'change text', 'section']):
                is_css_only = True
                # For CSS-only, just send index.html as reference
                if 'index.html' in html_files:
                    selected_files['index.html'] = html_files['index.html'][:2000]  # Truncated for context
                logger.info("🎨 Detected CSS-only change - sending minimal context")
            else:
                # Detect which page user wants to modify
                page_mapping = {
                    'home': 'index.html', 'index': 'index.html', 'main': 'index.html', 'landing': 'index.html',
                    'about': 'about.html', 'about us': 'about-us.html', 'about-us': 'about-us.html',
                    'contact': 'contact.html', 'menu': 'menu.html', 'gallery': 'gallery.html',
                    'blog': 'blog.html', 'testimonial': 'testimonials.html', 'booking': 'booking.html',
                    'event': 'events.html', 'faq': 'faq.html', 'service': 'services.html'
                }
                
                found_page = None
                for keyword, filename in page_mapping.items():
                    if keyword in request_lower:
                        # Find matching file (handle variations like about.html vs about-us.html)
                        for html_file in html_files.keys():
                            if filename.replace('.html', '') in html_file or html_file.replace('.html', '') in filename:
                                found_page = html_file
                                break
                        if found_page:
                            break
                
                if found_page and found_page in html_files:
                    selected_files[found_page] = html_files[found_page]
                    logger.info(f"📄 Smart selection: Only sending {found_page}")
                else:
                    # Default to index.html for general requests
                    if 'index.html' in html_files:
                        selected_files['index.html'] = html_files['index.html']
                        logger.info("📄 Default: Sending index.html")
                    else:
                        # Fallback: send first file only
                        first_file = list(html_files.keys())[0]
                        selected_files[first_file] = html_files[first_file]
                        logger.info(f"📄 Fallback: Sending {first_file}")
            
            # Format selected HTML files for the prompt
            html_files_str = ""
            for filename, content in selected_files.items():
                html_files_str += f"\n\n=== FILE: {filename} ===\n{content}\n"
            
            # For CSS-only, truncate CSS too
            css_for_prompt = current_css[:3000] if is_css_only else current_css
            
            # Format chat history for context (last 5 messages for speed)
            history_context = ""
            if chat_history and len(chat_history) > 0:
                recent_history = chat_history[-5:]  # Reduced from 10 to 5
                history_context = "\n\n### RECENT CONTEXT:\n"
                for msg in recent_history:
                    role = "User" if msg.get("role") == "user" else "AI"
                    history_context += f"{role}: {msg.get('content', '')[:100]}\n"
            
            # Build the prompt with selected files
            prompt = self._build_prompt(user_request, html_files_str, css_for_prompt, history_context)
            
            # Call LLM directly for more control
            llm = self._get_llm()
            response = await llm.ainvoke(prompt)
            
            # Extract raw text from response
            raw_text = response.content if hasattr(response, 'content') else str(response)
            logger.info(f"Raw AI response length: {len(raw_text)}")
            
            # Parse JSON with fallback
            result = self._parse_json_response(raw_text)
            
            if not result:
                logger.error("Failed to parse AI response as JSON")
                return {
                    "success": False,
                    "message": "AI response could not be parsed. Please try a simpler request.",
                    "modified_files": {},
                    "css": current_css
                }
            
            # Get modified files
            modified_files = result.get("modified_files", {})
            ai_css = result.get("css")
            
            # Merge CSS changes instead of replacing
            if ai_css and ai_css != "null" and ai_css.strip():
                # Append AI CSS changes to existing CSS
                updated_css = current_css + "\n\n/* AI Changes */\n" + ai_css.strip()
                logger.info(f"✅ Merged CSS changes (added {len(ai_css)} chars)")
            else:
                updated_css = current_css
                
            # Filter out invalid files
            valid_files = {}
            for filename, content in modified_files.items():
                if content and len(content) > 50:
                    valid_files[filename] = content
                else:
                    logger.warning(f"Skipping invalid content for {filename}")

            logger.info(f"✅ Modified {len(valid_files)} files")
            
            return {
                "success": True,
                "message": result.get("message", "Updated website based on your request."),
                "modified_files": valid_files,
                "css": updated_css
            }
            
        except Exception as e:
            logger.exception(f"Surgical edit failed: {e}")
            return {
                "success": False,
                "message": f"Error: {str(e)}",
                "modified_files": {},
                "css": current_css
            }
    
    def _build_prompt(self, user_request: str, html_files_str: str, current_css: str, history_context: str = "") -> str:
        """Build the full prompt for the LLM with optional conversation history."""
        return f"""YOU ARE A WEBSITE EDITOR. Modify ONLY what user asks - nothing else!
{history_context}
USER REQUEST: {user_request}

=== AVAILABLE FILES ===
{html_files_str}

=== CURRENT CSS ===
{current_css}

=== RULES ===
1. Fix typos in request: "yelloe"→"yellow", "coloe"→"color"
2. ONLY modify files that NEED changes (usually just 1 file!)
3. If user says "heading" or "home" → modify index.html only
4. If user specifies a page → modify only that page
5. For color/style → return CSS only, empty modified_files

=== RESPONSE (JSON ONLY) ===
{{
  "success": true,
  "message": "What you changed",
  "modified_files": {{"index.html": "FULL HTML"}},
  "css": "NEW CSS RULES or null"
}}

=== CRITICAL ===
- DO NOT return all files - only the ONE you actually changed!
- NO text before JSON
- NO markdown blocks
- For CSS changes: modified_files should be empty {{}}"""

    def _parse_json_response(self, raw_text: str) -> Optional[Dict]:
        """Parse JSON from AI response with fallbacks."""
        import re
        
        logger.info(f"Attempting to parse response: {raw_text[:500]}...")
        
        # Clean up common issues
        cleaned = raw_text.strip()
        
        # Remove markdown code blocks first
        if cleaned.startswith('```'):
            first_newline = cleaned.find('\n')
            if first_newline != -1:
                cleaned = cleaned[first_newline + 1:]
            if cleaned.endswith('```'):
                cleaned = cleaned[:-3]
            cleaned = cleaned.strip()
        
        # Try direct parse
        try:
            result = json.loads(cleaned)
            logger.info("✅ Direct JSON parse successful")
            return result
        except Exception as e:
            logger.debug(f"Direct parse failed: {e}")
        
        # Try to find JSON object with proper string handling
        try:
            start = raw_text.find('{')
            if start != -1:
                depth = 0
                in_string = False
                escape_next = False
                
                for i, char in enumerate(raw_text[start:]):
                    if escape_next:
                        escape_next = False
                        continue
                    
                    if char == '\\':
                        escape_next = True
                        continue
                    
                    if char == '"' and not escape_next:
                        in_string = not in_string
                        continue
                    
                    if not in_string:
                        if char == '{':
                            depth += 1
                        elif char == '}':
                            depth -= 1
                            if depth == 0:
                                json_str = raw_text[start:start + i + 1]
                                result = json.loads(json_str)
                                logger.info("✅ JSON parsed via smart brace matching")
                                return result
        except Exception as e:
            logger.debug(f"Smart brace matching failed: {e}")
        
        # Fallback: try first { to last }
        try:
            start = raw_text.find('{')
            end = raw_text.rfind('}')
            if start != -1 and end != -1 and end > start:
                json_str = raw_text[start:end + 1]
                result = json.loads(json_str)
                logger.info("✅ JSON extracted via first-last braces")
                return result
        except Exception as e:
            logger.debug(f"First-last brace extraction failed: {e}")
        
        logger.error(f"❌ All JSON parsing methods failed. Raw text preview: {raw_text[:300]}")
        return None

# Singleton instance
surgical_editor = SurgicalGroqEditor()
