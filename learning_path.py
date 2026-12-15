"""Offline curriculum and resource recommendations for learning roadmaps."""

from __future__ import annotations

import math
import re
from typing import Any


_AI_CURRICULUM = [
    {
        "id": "python-foundations",
        "title": "Python programming foundations",
        "hours": 24,
        "description": "Learn variables, collections, conditionals, loops, functions, and basic object-oriented programming.",
        "known_terms": ("python", "programming", "coding"),
    },
    {
        "id": "math-foundations",
        "title": "Math and statistics for AI",
        "hours": 20,
        "description": "Build practical intuition for linear algebra, probability, statistics, and the calculus used in model training.",
        "known_terms": ("math", "statistics", "probability", "linear algebra", "calculus"),
    },
    {
        "id": "data-fundamentals",
        "title": "Working with data",
        "hours": 18,
        "description": "Clean, explore, and visualize datasets with NumPy, pandas, and Matplotlib.",
        "known_terms": ("data", "numpy", "pandas", "data analysis"),
    },
    {
        "id": "machine-learning",
        "title": "Machine learning fundamentals",
        "hours": 30,
        "description": "Understand supervised and unsupervised learning, common algorithms, and training workflows with scikit-learn.",
        "known_terms": ("machine learning", "ml", "scikit-learn"),
    },
    {
        "id": "model-evaluation",
        "title": "Model evaluation and responsible AI",
        "hours": 16,
        "description": "Choose useful metrics, validate models, investigate data leakage and bias, and communicate limitations.",
        "known_terms": ("model evaluation", "metrics", "responsible ai"),
    },
    {
        "id": "deep-learning",
        "title": "Neural networks and deep learning",
        "hours": 32,
        "description": "Learn neural-network building blocks and train a small model with a beginner-friendly deep-learning framework.",
        "known_terms": ("deep learning", "neural networks", "pytorch", "tensorflow"),
    },
    {
        "id": "deployment",
        "title": "Deploying and maintaining AI systems",
        "hours": 20,
        "description": "Package a model behind a simple API, add tests, and learn the basics of monitoring and reproducibility.",
        "known_terms": ("deployment", "apis", "mlops", "docker"),
    },
    {
        "id": "portfolio-project",
        "title": "Build an AI portfolio project",
        "hours": 24,
        "description": "Deliver a small end-to-end project, document its data and evaluation, and explain how it supports your career goal.",
        "known_terms": ("portfolio", "project"),
    },
]

_GENERAL_CURRICULUM = [
    {
        "id": "subject-foundations",
        "title": "{subject} foundations",
        "hours": 16,
        "description": "Learn the essential vocabulary, principles, and beginner concepts in {subject}.",
        "known_terms": (),
    },
    {
        "id": "subject-core-skills",
        "title": "Core skills in {subject}",
        "hours": 24,
        "description": "Study the core methods and tools used to solve common problems in {subject}.",
        "known_terms": (),
    },
    {
        "id": "subject-guided-practice",
        "title": "Guided practice in {subject}",
        "hours": 20,
        "description": "Apply what you have learned through small, well-scoped exercises and examples.",
        "known_terms": (),
    },
    {
        "id": "subject-advanced-topics",
        "title": "Advanced topics in {subject}",
        "hours": 24,
        "description": "Explore advanced techniques and learn how practitioners apply them.",
        "known_terms": (),
    },
    {
        "id": "subject-portfolio-project",
        "title": "Build a {subject} portfolio project",
        "hours": 24,
        "description": "Plan, complete, and document a practical project relevant to your career goal.",
        "known_terms": (),
    },
]

_RESOURCES = {
    "python": [
        ("Python Tutorial", "Official documentation", "https://docs.python.org/3/tutorial/"),
        ("Python for Everybody", "Free course", "https://www.py4e.com/"),
        ("Kaggle Learn: Python", "Free interactive course", "https://www.kaggle.com/learn/python"),
    ],
    "math": [
        ("Khan Academy: Linear Algebra", "Free course", "https://www.khanacademy.org/math/linear-algebra"),
        ("Khan Academy: Statistics and Probability", "Free course", "https://www.khanacademy.org/math/statistics-probability"),
        ("3Blue1Brown: Essence of Linear Algebra", "Free video lessons", "https://www.3blue1brown.com/topics/linear-algebra"),
    ],
    "data": [
        ("pandas Getting Started", "Official documentation", "https://pandas.pydata.org/docs/getting_started/"),
        ("Kaggle Learn: Pandas", "Free interactive course", "https://www.kaggle.com/learn/pandas"),
        ("NumPy Quickstart", "Official documentation", "https://numpy.org/doc/stable/user/quickstart.html"),
    ],
    "machine learning": [
        ("Google Machine Learning Crash Course", "Free course", "https://developers.google.com/machine-learning/crash-course"),
        ("scikit-learn User Guide", "Official documentation", "https://scikit-learn.org/stable/user_guide.html"),
        ("Kaggle Learn: Intro to Machine Learning", "Free interactive course", "https://www.kaggle.com/learn/intro-to-machine-learning"),
    ],
    "deep learning": [
        ("PyTorch Tutorials", "Official tutorials", "https://pytorch.org/tutorials/"),
        ("fast.ai: Practical Deep Learning", "Free course", "https://course.fast.ai/"),
        ("Hugging Face Learn", "Free courses", "https://huggingface.co/learn"),
    ],
    "deployment": [
        ("FastAPI Tutorial", "Official documentation", "https://fastapi.tiangolo.com/tutorial/"),
        ("Made With ML", "Free MLOps course", "https://madewithml.com/"),
        ("Docker Get Started", "Official documentation", "https://docs.docker.com/get-started/"),
    ],
}


def _validate_text(value: str, field_name: str, maximum: int = 120) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field_name} must be a non-empty string.")
    normalized = value.strip()
    if len(normalized) > maximum:
        raise ValueError(f"{field_name} must be at most {maximum} characters.")
    return normalized


def _validate_string_list(values: list[str], field_name: str) -> list[str]:
    if not isinstance(values, list) or any(
        not isinstance(item, str) or not item.strip() for item in values
    ):
        raise ValueError(f"{field_name} must be a list of non-empty strings.")
    return [item.strip() for item in values]


def recommend_resources_for_topic(topic: str) -> dict[str, Any]:
    """Return curated no-cost resources, selecting by topic keywords."""
    topic = _validate_text(topic, "topic")
    normalized = topic.casefold()
    key = next(
        (
            candidate
            for candidate in _RESOURCES
            if candidate in normalized
            or (candidate == "math" and any(word in normalized for word in ("math", "statistics", "linear algebra")))
        ),
        None,
    )
    resources = _RESOURCES.get(key) if key else None
    if resources is None:
        resources = [
            ("MIT OpenCourseWare", "Free course materials", "https://ocw.mit.edu/"),
            ("freeCodeCamp", "Free tutorials and courses", "https://www.freecodecamp.org/learn/"),
            ("Khan Academy", "Free lessons", "https://www.khanacademy.org/"),
        ]
    return {
        "topic": topic,
        "resources": [
            {"title": title, "type": resource_type, "url": url}
            for title, resource_type, url in resources
        ],
    }


def build_learning_path(
    subject: str,
    skill_level: str,
    career_goal: str,
    daily_study_hours: float = 2,
    interests: list[str] | None = None,
    current_knowledge: list[str] | None = None,
) -> dict[str, Any]:
    """Build a predictable, personalized roadmap without an external AI API."""
    subject = _validate_text(subject, "subject")
    career_goal = _validate_text(career_goal, "career_goal")
    skill_level = _validate_text(skill_level, "skill_level", 30).casefold()
    if skill_level not in {"beginner", "intermediate", "advanced"}:
        raise ValueError("skill_level must be beginner, intermediate, or advanced.")
    if isinstance(daily_study_hours, bool) or not isinstance(daily_study_hours, (int, float)):
        raise ValueError("daily_study_hours must be a number between 0.25 and 24.")
    if not 0.25 <= daily_study_hours <= 24:
        raise ValueError("daily_study_hours must be between 0.25 and 24.")

    interests = _validate_string_list(
        interests if interests is not None else [], "interests"
    )
    current_knowledge = _validate_string_list(
        current_knowledge if current_knowledge is not None else [], "current_knowledge"
    )
    known_text = " ".join(current_knowledge).casefold()
    interest_text = ", ".join(interests)
    is_ai_subject = bool(
        re.search(r"\b(ai|artificial intelligence|machine learning|data science)\b", subject, re.I)
    )
    curriculum = _AI_CURRICULUM if is_ai_subject else _GENERAL_CURRICULUM
    curriculum = [
        {
            **item,
            "title": item["title"].format(subject=subject),
            "description": item["description"].format(subject=subject),
        }
        for item in curriculum
    ]

    if skill_level == "intermediate":
        curriculum = curriculum[2:]
    elif skill_level == "advanced":
        curriculum = curriculum[4:]

    topics = []
    for phase, item in enumerate(curriculum, start=1):
        already_familiar = any(term in known_text for term in item["known_terms"])
        hours = max(2, round(item["hours"] * (0.4 if already_familiar else 1)))
        description = item["description"]
        if interest_text:
            description += f" Connect practice exercises to your interests: {interest_text}."
        if already_familiar:
            description += " Your listed background suggests this may be a review topic."
        resources = recommend_resources_for_topic(item["title"])["resources"]
        topics.append(
            {
                "id": item["id"],
                "phase": phase,
                "title": item["title"],
                "description": description,
                "estimated_hours": hours,
                "estimated_days": math.ceil(hours / daily_study_hours),
                "already_familiar": already_familiar,
                "resources": resources,
            }
        )

    total_hours = sum(topic["estimated_hours"] for topic in topics)
    return {
        "subject": subject,
        "skill_level": skill_level.title(),
        "career_goal": career_goal,
        "daily_study_hours": float(daily_study_hours),
        "interests": interests,
        "current_knowledge": current_knowledge,
        "estimated_total_hours": total_hours,
        "estimated_total_days": math.ceil(total_hours / daily_study_hours),
        "topics": topics,
        "personalization_note": (
            f"This {skill_level}-level roadmap for {career_goal} accounts for "
            f"{daily_study_hours:g} study hours per day"
            + (f" and your interests in {interest_text}." if interest_text else ".")
        ),
    }
