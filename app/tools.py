from pydantic import BaseModel
from typing import List, Dict, Any


# ------------------------
# Pydantic Schemas
# ------------------------

class Project(BaseModel):
    name: str
    description: str


class Brand(BaseModel):
    name: str
    description: str


class KrishData(BaseModel):
    skills: List[str]
    projects: List[Project]
    achievements: List[str]
    experience: List[str]
    research: List[str]
    brand: Brand


# ------------------------
# Raw Data (static for now)
# ------------------------

DATA = KrishData(
    skills=[
        "AI Engineering",
        "Full Stack Development",
        "LangChain",
        "LangGraph",
        "OpenAI AgentKit",
        "Google ADK",
        "Python",
        "FastAPI",
        "Node.js",
        "React.js",
        "Vector Databases",
        "Agentic Systems"
    ],

    projects=[
        Project(
            name="CineFlow",
            description="AI video pipeline that extends short clips into full sequences using Veo 3 and GPT-4o with consistent character stitching."
        ),
        Project(
            name="MiniNugget",
            description="Automated complaint classification and ticketing system (FastAPI + LangChain + SQLite + image validation)."
        ),
        Project(
            name="LearnX Series",
            description="AI-powered structured mentors teaching topics step-by-step."
        ),
        Project(
            name="InstantGPT",
            description="Clipboard OCR + GPT-4o instant assistant for desktop."
        ),
        Project(
            name="Free LLM Chat",
            description="Local LLaMA/LLaVA-based free chat interface using Flask."
        )
    ],

    achievements=[
        "Cited researcher in economics",
        "Built multiple open-source AI tools",
        "Creator of LearnX and VybeCode",
        "Built agentic workflows using OpenAI AgentKit + LangGraph"
    ],

    experience=[
        "AI engineering and agentic systems",
        "Full stack web development",
        "Building production AI tools",
        "Video generation pipelines",
        "Automation workflows",
        "FastAPI + Node.js backend work"
    ],

    research=[
        "Economic modeling & public expenditure",
        "Open banking cybersecurity analysis",
        "CNN-based oral carcinoma review paper"
    ],

    brand=Brand(
        name="VybeCode",
        description="Creator-first brand focused on AI tools and engineering systems."
    )
)


# ------------------------
# Tool Function
# ------------------------

def krish_lookup(category: str) -> Dict[str, Any]:
    """
    Returns strongly typed structured data for the AI to use.
    """
    category = category.lower().strip()

    if category == "skills":
        return {"skills": DATA.skills}

    if category == "projects":
        return {"projects": [p.dict() for p in DATA.projects]}

    if category == "achievements":
        return {"achievements": DATA.achievements}

    if category == "experience":
        return {"experience": DATA.experience}

    if category == "research":
        return {"research": DATA.research}

    if category == "brand":
        return {"brand": DATA.brand.dict()}

    return {"error": "invalid category"}
