from __future__ import annotations

from pydantic import BaseModel, Field


class ProceduralBehavior(BaseModel):
    """Procedural behavior memory: how the assistant should act or respond in recurring situation."""

    rules: str=Field(..., description="Concise system-level behavior rules learnt from successful past interactions.")


class SemanticFact(BaseModel):
    """Semantic fact memory: discrete factual knowledge extracted from conversations."""

    category: str
    fact: str
    context: str=""


class UserProfile(BaseModel):
    """User profile memory: stable attributes & preferences incurred about user."""

    name: str | None=None
    communication_preferences: str | None=None
    interests_topics: str | None=None
    age: int | None=None
    gender: str | None=None
    language: str | None=None
    profession: str | None=None
    notes: str | None


class Episode(BaseModel):
    """Episode based memory: a bounded record of meaningful exchange or situation."""

    observation: str=Field(..., description="A concise description of the episode or situation that occurred. It will define what happened.")
    thoughts: str=Field(..., description="Internal reasoning that led to a good outcome.")
    action: str=Field(..., description="The action taken to address the situation. It will define what was done to resolve the situation. What the assistant did to resolve the situation.")
    result: str=Field(..., description="Outcome of the interaction and what to repeat next time.")