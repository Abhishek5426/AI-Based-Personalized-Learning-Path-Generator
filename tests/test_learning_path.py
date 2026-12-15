import pytest

from learning_path import build_learning_path, recommend_resources_for_topic


def test_beginner_ai_path_includes_resources_and_daily_schedule():
    plan = build_learning_path(
        "Artificial Intelligence",
        "beginner",
        "AI Engineer",
        daily_study_hours=2,
        interests=["robotics"],
    )

    assert plan["topics"][0]["title"] == "Python programming foundations"
    assert plan["topics"][0]["estimated_days"] == 12
    assert plan["estimated_total_hours"] > 0
    assert all(topic["resources"] for topic in plan["topics"])
    assert "robotics" in plan["topics"][0]["description"]


def test_known_skills_reduce_review_time_and_advanced_path_is_shorter():
    beginner = build_learning_path(
        "Artificial Intelligence", "beginner", "AI Engineer"
    )
    personalized = build_learning_path(
        "Artificial Intelligence",
        "beginner",
        "AI Engineer",
        current_knowledge=["Python programming"],
    )
    advanced = build_learning_path(
        "Artificial Intelligence", "advanced", "AI Engineer"
    )

    assert personalized["topics"][0]["already_familiar"] is True
    assert personalized["topics"][0]["estimated_hours"] < beginner["topics"][0]["estimated_hours"]
    assert len(advanced["topics"]) < len(beginner["topics"])


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("skill_level", "expert"),
        ("subject", " "),
        ("daily_study_hours", 0),
        ("daily_study_hours", 25),
    ],
)
def test_invalid_profile_values_are_rejected(field, value):
    profile = {
        "subject": "Artificial Intelligence",
        "skill_level": "beginner",
        "career_goal": "AI Engineer",
        "daily_study_hours": 2,
    }
    profile[field] = value
    with pytest.raises(ValueError):
        build_learning_path(**profile)


def test_recommender_returns_free_curated_resources():
    result = recommend_resources_for_topic("machine learning")

    assert len(result["resources"]) >= 3
    assert all(item["url"].startswith("https://") for item in result["resources"])


def test_non_ai_subject_gets_a_subject_specific_curriculum():
    plan = build_learning_path("Digital Marketing", "beginner", "Marketing Analyst")

    assert plan["topics"][0]["title"] == "Digital Marketing foundations"
    assert "Digital Marketing" in plan["topics"][0]["description"]


def test_interest_input_must_be_a_list_of_non_empty_strings():
    with pytest.raises(ValueError, match="interests"):
        build_learning_path(
            "Artificial Intelligence",
            "beginner",
            "AI Engineer",
            interests="",
        )
