"""JSON persistence for saved roadmaps and topic completion."""

from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path
from typing import Any


def _data_file() -> Path:
    # Allow tests and deployments to keep learner data outside the source tree.
    configured_directory = os.environ.get("LEARNING_PATH_DATA_DIR")
    directory = (
        Path(configured_directory)
        if configured_directory
        else Path(__file__).resolve().parent / "data"
    )
    return directory / "progress.json"


def _validate_learner_id(learner_id: str) -> str:
    if (
        not isinstance(learner_id, str)
        or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", learner_id)
    ):
        raise ValueError(
            "learner_id must be 1-64 letters, numbers, underscores, or hyphens."
        )
    return learner_id


def _read_data() -> dict[str, Any]:
    path = _data_file()
    if not path.exists():
        return {"learners": {}}
    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Progress file contains invalid JSON: {path}") from error
    except OSError as error:
        raise RuntimeError(f"Could not read progress file: {path}") from error
    if not isinstance(data, dict) or not isinstance(data.get("learners"), dict):
        raise RuntimeError(f"Progress file has an invalid structure: {path}")
    return data


def _write_data(data: dict[str, Any]) -> None:
    path = _data_file()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            suffix=".tmp",
            delete=False,
        ) as file:
            json.dump(data, file, indent=2, ensure_ascii=False)
            file.write("\n")
            temporary_path = Path(file.name)
        temporary_path.replace(path)
    except OSError as error:
        raise RuntimeError(f"Could not save progress file: {path}") from error


def save_learning_path(learner_id: str, plan: dict[str, Any]) -> None:
    learner_id = _validate_learner_id(learner_id)
    data = _read_data()
    previous = data["learners"].get(learner_id, {})
    completed = set(previous.get("completed_topic_ids", []))
    available_ids = {topic["id"] for topic in plan["topics"]}
    data["learners"][learner_id] = {
        "plan": plan,
        "completed_topic_ids": sorted(completed & available_ids),
    }
    _write_data(data)


def get_stored_plan(learner_id: str) -> dict[str, Any]:
    learner_id = _validate_learner_id(learner_id)
    learner = _read_data()["learners"].get(learner_id)
    if not learner or not isinstance(learner.get("plan"), dict):
        raise ValueError(f"No learning path found for learner_id '{learner_id}'.")
    return learner["plan"]


def get_progress(learner_id: str) -> dict[str, Any]:
    learner_id = _validate_learner_id(learner_id)
    data = _read_data()
    learner = data["learners"].get(learner_id)
    if not learner or not isinstance(learner.get("plan"), dict):
        raise ValueError(f"No learning path found for learner_id '{learner_id}'.")
    completed_ids = set(learner.get("completed_topic_ids", []))
    topics = [
        {
            **topic,
            "completed": topic["id"] in completed_ids,
        }
        for topic in learner["plan"]["topics"]
    ]
    completed = [topic for topic in topics if topic["completed"]]
    pending = [topic for topic in topics if not topic["completed"]]
    return {
        "learner_id": learner_id,
        "subject": learner["plan"]["subject"],
        "completed": completed,
        "pending": pending,
        "topics": topics,
        "completed_count": len(completed),
        "total_count": len(topics),
        "progress_percent": round(100 * len(completed) / len(topics)) if topics else 0,
    }


def mark_topic_complete(
    learner_id: str, topic_id: str, completed: bool = True
) -> dict[str, Any]:
    learner_id = _validate_learner_id(learner_id)
    if not isinstance(topic_id, str) or not topic_id.strip():
        raise ValueError("topic_id must be a non-empty string.")
    if not isinstance(completed, bool):
        raise ValueError("completed must be true or false.")
    data = _read_data()
    learner = data["learners"].get(learner_id)
    if not learner or not isinstance(learner.get("plan"), dict):
        raise ValueError(f"No learning path found for learner_id '{learner_id}'.")
    valid_topic_ids = {topic["id"] for topic in learner["plan"]["topics"]}
    if topic_id not in valid_topic_ids:
        raise ValueError(f"Topic '{topic_id}' is not in this learner's roadmap.")

    completed_ids = set(learner.get("completed_topic_ids", []))
    if completed:
        completed_ids.add(topic_id)
    else:
        completed_ids.discard(topic_id)
    learner["completed_topic_ids"] = sorted(completed_ids)
    _write_data(data)
    progress = get_progress(learner_id)
    return {
        "learner_id": learner_id,
        "topic_id": topic_id,
        "completed": completed,
        "progress_percent": progress["progress_percent"],
    }
