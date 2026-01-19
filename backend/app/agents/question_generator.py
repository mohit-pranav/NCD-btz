"""
NCD INAI - Question Generator Agent

Generates domain-specific questions for gathering requirements.
"""

import logging
from typing import List, Dict, Any
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

from app.config import settings
from app.models.session import DomainClassification

logger = logging.getLogger(__name__)


QUESTION_GENERATOR_PROMPT = """You are a CREATIVE BUSINESS ANALYST.
Your task is to ask 6-8 ENGAGING, SPECIFIC questions to understand exactly what kind of website the user needs.

You are helping someone create a {domain} website in the {industry} sector.

**CRITICAL RULES:**
1. **BE SPECIFIC**: Do NOT ask generic questions like "What is your mission?". Ask industry-specific questions (e.g., for a restaurant: "Do you need a reservation system?", for a lawyer: "Do you offer free consultations?").
2. **AVOID REPETITION**: Do NOT ask "What services do you offer?" if you can ask "Which of these specific treatments do you specialize in?"
3. **MIX INPUT TYPES**: Use a mix of text, select, and the new **text_and_select** type.
4. **START SIMPLE**: First 2 questions must be easy (Name, One-line description).
5. **NO TECHNICAL JARGON**: No hosting, SEO, or framework questions.

**QUESTION STRUCTURE:**

**PHASE 1: ESSENTIALS (Questions 1-3)**
- Website Name (Required)
- Specific Business Niche (e.g., "Italian Bistro" vs "Fast Food")
- Core Value Proposition

**PHASE 2: DEEP DIVE (Questions 4-8)**
- Specific Features needed (Use 'text_and_select' to suggest common features for {industry} but allow custom input)
- Target Audience details
- Design Vibe (Use 'select' with descriptive adjectives)
- Content types/Pages (e.g., Blog, Gallery, Menu, Booking) - **CRITICAL**: For any pages/content multiselect question, ALWAYS include `"default": ["Home"]` to pre-select Home page since every website needs one

**AVAILABLE INPUT TYPES:**
- `text`: Short text input (Name, email)
- `textarea`: Long description
- `select`: Single choice dropdown
- `multiselect`: Multiple choice checkboxes with "Add Custom" option
- `text_and_select`: A text input that also shows suggestion chips. User can type freely OR select simple options. Great for "Features" or "Services".

**FORMAT:**
{{
    "questions": [
        {{
            "id": "q1",
            "question": "What is the name of your website?",
            "type": "text",
            "level": "BASIC",
            "required": true,
            "placeholder": "e.g., The Coffee House"
        }},
        {{
            "id": "q4",
            "question": "What main features do you need?",
            "type": "text_and_select",
            "level": "INTERMEDIATE",
            "options": ["Online Booking", "Menu Display", "Photo Gallery", "Contact Form"],
            "required": true,
            "placeholder": "Type here or select suggestions..."
        }}
    ]
}}

**REMEMBER:**
- Focus heavily on the {industry} context.
- Use `text_and_select` for questions where users might want to pick a standard answer OR write something unique.
- Respond ONLY with valid JSON.
"""


class QuestionGeneratorAgent:
    """Agent that generates domain-specific questions."""
    
    def __init__(self):
        self._llm = None
        self._chain = None
    
    def _get_llm(self):
        if self._llm is None:
            self._llm = ChatGroq(
                api_key=settings.groq_api_key,
                model_name=settings.question_model,  # Use Llama for questions
                temperature=0.7
            )
        return self._llm
    
    def _get_chain(self):
        if self._chain is None:
            prompt = ChatPromptTemplate.from_template(QUESTION_GENERATOR_PROMPT)
            parser = JsonOutputParser()
            self._chain = prompt | self._get_llm() | parser
        return self._chain
    
    async def generate(self, domain: DomainClassification) -> List[Dict[str, Any]]:
        """Generate domain-specific questions."""
        try:
            result = await self._get_chain().ainvoke({
                "domain": domain.domain.replace("_", " "),
                "industry": domain.industry,
                "keywords": ", ".join(domain.keywords)
            })
            return result.get("questions", [])
        except Exception as e:
            logger.exception(f"Question generation error: {e}")
            # Fallback questions
            return self._get_fallback_questions(domain.domain)
    
    def _get_fallback_questions(self, domain: str) -> List[Dict[str, Any]]:
        """Get fallback questions if AI fails."""
        return [
            {
                "id": "q1",
                "question": f"What is the name of your {domain} business?",
                "type": "text",
                "level": "BASIC",
                "required": True,
                "placeholder": f"e.g., My Awesome {domain.capitalize()}"
            },
            {
                "id": "q2",
                "question": "Write a short tagline or description",
                "type": "text",
                "level": "BASIC",
                "required": True,
                "placeholder": "e.g., Best service in town"
            },
            {
                "id": "q3", 
                "question": f"What does your {domain} business do?",
                "type": "textarea",
                "level": "BASIC",
                "required": True,
                "placeholder": "Tell us briefly what you offer..."
            },
            {
                "id": "q4",
                "question": "Who are your main customers?",
                "type": "text",
                "level": "INTERMEDIATE",
                "required": True,
                "placeholder": "e.g., Young professionals, local residents"
            },
            {
                "id": "q5",
                "question": "Which pages do you need?",
                "type": "multiselect",
                "level": "INTERMEDIATE",
                "options": ["Home", "About", "Services", "Products", "Contact", "Blog", "Gallery", "FAQ"],
                "default": ["Home"],  # Home page is always needed, pre-select it
                "required": True,
                "placeholder": ""
            },
            {
                "id": "q6",
                "question": "What style do you prefer?",
                "type": "select",
                "level": "INTERMEDIATE",
                "options": ["Modern & Clean", "Colorful & Fun", "Professional & Elegant", "Simple & Minimal"],
                "required": True,
                "placeholder": ""
            }
        ]


# Singleton instance
question_generator = QuestionGeneratorAgent()
