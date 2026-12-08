"""Pydantic schemas for the 8 structured AI operations."""

from pydantic import BaseModel, Field


class ResearchOutputSchema(BaseModel):
    audienceSummary: str
    painPoints: list[str] = Field(default_factory=list)
    assumedInsights: list[str] = Field(default_factory=list)
    contentOpportunities: list[str] = Field(default_factory=list)


class IdeaItemSchema(BaseModel):
    title: str
    hook: str
    angle: str
    content_pillar: str = ""
    reason: str = ""
    assumptions: list[str] = Field(default_factory=list)


class IdeasListOutputSchema(BaseModel):
    ideas: list[IdeaItemSchema] = Field(min_length=3, max_length=5)


class VariantDraftOutputSchema(BaseModel):
    hook: str
    context: str = ""
    body: str
    cta: str = ""
    hashtags: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    cover_text: str = ""
    assumptions: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class RewriteOutputSchema(BaseModel):
    proposals: list[str] = Field(min_length=1, max_length=5)
    warning: str = ""


class ImagePlanOutputSchema(BaseModel):
    image_type: str = "single"
    slide_count: int = 1
    headline: str
    supportingText: str = ""
    cta: str = ""
    keyVisual: str = ""
    layout: str = ""
    colors: dict[str, str] = Field(default_factory=dict)
    typography: str = ""
    altText: str = ""
    imagePrompts: list[str] = Field(default_factory=list)
    slides: list[dict[str, str]] = Field(default_factory=list)


class VideoSceneSchema(BaseModel):
    start: float
    end: float
    purpose: str
    narration: str
    visual: str
    overlay: str = ""
    audio: str = ""


class VideoPlanOutputSchema(BaseModel):
    title: str
    duration: float
    scenes: list[VideoSceneSchema] = Field(min_length=1)


class ReviewCriterionOutputSchema(BaseModel):
    key: str
    score: int
    feedback: str


class ReviewOutputSchema(BaseModel):
    criteria: list[ReviewCriterionOutputSchema] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class MetricsAnalysisOutputSchema(BaseModel):
    summary: str
    hypotheses: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
