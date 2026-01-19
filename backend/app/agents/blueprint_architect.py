"""
NCD INAI - Blueprint Architect Agent

Creates structured website blueprints in MARKDOWN format from user answers.
"""

import logging
from typing import Dict, Any
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from app.config import settings
from app.models.session import DomainClassification

logger = logging.getLogger(__name__)


BLUEPRINT_ARCHITECT_PROMPT = """You are a WORLD-RENOWNED WEBSITE ARCHITECT & UX VISIONARY.
Your task is to create a CLEAR, ORGANIZED WEBSITE PLAN in Markdown format.

You are designing a Premium, Award-Winning Website for:
- Domain: {domain}
- Industry: {industry}
- Client Intent: {intent}

Client Answers:
{answers}

CREATE A BEAUTIFUL MARKDOWN PLAN with the following structure:

# 🌐 [Business Name] Website Plan

## 📋 Overview
Brief description of the website vision and goals.

## 🎯 Target Audience
Who this website is designed for.

## 📄 Pages

### 🏠 Home Page
- **Hero Section**: [Compelling headline and CTA description]
- **Value Proposition**: [Key benefits]
- **Features/Services**: [What will be showcased]
- **Social Proof**: [Testimonials, logos, etc.]
- **Call to Action**: [Primary CTA]

### 📖 About Page
- [Sections and content for about page]

### [Other Pages based on domain]
- [List relevant pages like Services, Portfolio, Products, Gallery, etc.]

### 📞 Contact Page
- [Contact form fields]
- [Contact information to display]

## ✨ Special Features
- [Any special features like animations, sliders, forms, etc.]

## 🎨 Design Direction
- **Style**: [e.g., Modern, Minimalist, Bold, Elegant]
- **Mood**: [e.g., Professional, Creative, Friendly, Luxurious]

---

IMPORTANT RULES:
1. Use proper Markdown formatting (headers, bullet points, bold text)
2. Be specific and descriptive for each section
3. Tailor the pages to the specific domain/industry
4. Make it visually organized and easy to read
5. Use relevant emojis for visual appeal
6. DO NOT include any color codes or technical JSON - just the plan

Respond ONLY with the Markdown plan. Start with the # heading."""


class BlueprintArchitectAgent:
    """Agent that creates website blueprints in MARKDOWN format."""
    
    def __init__(self):
        self._llm = None
        self._chain = None
    
    def _get_llm(self):
        if self._llm is None:
            self._llm = ChatGroq(
                api_key=settings.groq_api_key,
                model_name=settings.llm_model,
                temperature=0.7  # Higher for creative Markdown generation
            )
        return self._llm
    
    def _get_chain(self):
        if self._chain is None:
            prompt = ChatPromptTemplate.from_template(BLUEPRINT_ARCHITECT_PROMPT)
            parser = StrOutputParser()  # Changed from JsonOutputParser
            self._chain = prompt | self._get_llm() | parser
        return self._chain
    
    async def create_blueprint(
        self,
        domain: DomainClassification,
        intent: str,
        answers: Dict[str, Any]
    ) -> str:
        """Create a website blueprint in Markdown format."""
        # Format answers nicely
        answers_text = self._format_answers(answers)
        
        try:
            result = await self._get_chain().ainvoke({
                "domain": domain.domain.replace("_", " "),
                "industry": domain.industry,
                "intent": intent,
                "answers": answers_text
            })
            return result  # Returns Markdown string
        except Exception as e:
            logger.warning(f"Blueprint generation error: {e}")
            return self._get_fallback_blueprint(domain, answers)
    
    def _format_answers(self, answers: Dict[str, Any]) -> str:
        """Format answers for the prompt."""

        lines = []
        for key, value in answers.items():
            if isinstance(value, list):
                value = ", ".join(str(v) for v in value)
            lines.append(f"- {key}: {value}")
        return "\n".join(lines)
    
    def _get_fallback_blueprint(
        self,
        domain: DomainClassification,
        answers: Dict[str, Any]
    ) -> str:
        """Get a fallback blueprint in Markdown format if AI fails."""
        business_name = answers.get("q1", "My Business")
        domain_name = domain.domain.replace('_', ' ').title()
        
        return f"""# 🌐 {business_name} Website Plan

## 📋 Overview
A professional {domain_name} website designed to showcase your business and attract customers.

## 🎯 Target Audience
People looking for quality {domain_name} services in your area.

## 📄 Pages

### 🏠 Home Page
- **Hero Section**: Welcome message with compelling headline
- **Value Proposition**: Key benefits of choosing your business
- **Features/Services**: Showcase of main offerings
- **Social Proof**: Customer testimonials
- **Call to Action**: Contact or booking button

### 📖 About Page
- Business history and story
- Team introduction
- Mission and values

### 📞 Contact Page
- Contact form (Name, Email, Message)
- Business address
- Phone number
- Business hours

## ✨ Special Features
- Mobile-responsive design
- Smooth animations
- Fast loading

## 🎨 Design Direction
- **Style**: Modern, Clean
- **Mood**: Professional, Trustworthy
"""


# Singleton instance
blueprint_architect = BlueprintArchitectAgent()


