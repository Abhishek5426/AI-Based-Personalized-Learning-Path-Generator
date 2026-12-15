"""MCP server exposing the learning-path and progress tools."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from learning_path import build_learning_path, recommend_resources_for_topic
from progress_store import (
    get_progress,
    mark_topic_complete,
    save_learning_path,
)

mcp = FastMCP("personalized-learning-path-generator")


@mcp.tool()
def generate_learning_path(
    subject: str,
    skill_level: str,
    career_goal: str,
    daily_study_hours: float = 2,
    interests: list[str] | None = None,
    current_knowledge: list[str] | None = None,
    learner_id: str = "default",
) -> dict:
    """Create and save a roadmap tailored to a learner's background and goal."""
    plan = build_learning_path(
        subject=subject,
        skill_level=skill_level,
        career_goal=career_goal,
        daily_study_hours=daily_study_hours,
        interests=interests or [],
        current_knowledge=current_knowledge or [],
    )
    save_learning_path(learner_id, plan)
    return {"learner_id": learner_id, **plan}


@mcp.tool()
def recommend_resources(topic: str) -> dict:
    """Find free tutorials, documentation, and courses for a topic."""
    return recommend_resources_for_topic(topic)


@mcp.tool()
def track_progress(
    topic_id: str, completed: bool = True, learner_id: str = "default"
) -> dict:
    """Mark a roadmap topic complete or reopen it as pending."""
    return mark_topic_complete(learner_id, topic_id, completed)


@mcp.tool()
def get_learning_progress(learner_id: str = "default") -> dict:
    """Show completed and pending topics for a learner's saved roadmap."""
    return get_progress(learner_id)


@mcp.tool()
def suggest_next_topic(learner_id: str = "default") -> dict:
    """Suggest the first pending topic in the learner's roadmap."""
    progress = get_progress(learner_id)
    next_topic = next(
        (topic for topic in progress["topics"] if not topic["completed"]), None
    )
    return {
        "learner_id": learner_id,
        "next_topic": next_topic,
        "message": (
            f"Continue with: {next_topic['title']}."
            if next_topic
            else "You have completed every topic in this roadmap."
        ),
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
