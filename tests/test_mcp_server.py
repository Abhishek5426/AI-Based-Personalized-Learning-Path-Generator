import asyncio
import json
import os
from pathlib import Path
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

PROJECT_DIR = Path(__file__).resolve().parents[1]


def _result_data(result):
    if result.structuredContent is not None:
        return result.structuredContent
    for item in result.content:
        if hasattr(item, "text"):
            return json.loads(item.text)
    raise AssertionError("MCP tool response did not contain structured data.")


def test_all_five_tools_work_over_the_mcp_protocol(tmp_path):
    async def exercise_tools():
        parameters = StdioServerParameters(
            command=sys.executable,
            args=[str(PROJECT_DIR / "server.py")],
            env={
                **os.environ,
                "LEARNING_PATH_DATA_DIR": str(tmp_path),
                "PYTHONUNBUFFERED": "1",
            },
        )
        async with stdio_client(parameters) as (read_stream, write_stream):
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                tools = await session.list_tools()
                assert {tool.name for tool in tools.tools} == {
                    "generate_learning_path",
                    "recommend_resources",
                    "track_progress",
                    "get_learning_progress",
                    "suggest_next_topic",
                }

                generated = await session.call_tool(
                    "generate_learning_path",
                    {
                        "subject": "Artificial Intelligence",
                        "skill_level": "beginner",
                        "career_goal": "AI Engineer",
                        "daily_study_hours": 2,
                        "learner_id": "test-learner",
                    },
                )
                plan = _result_data(generated)
                assert not generated.isError
                assert plan["topics"]

                resources = await session.call_tool(
                    "recommend_resources", {"topic": "machine learning"}
                )
                assert len(_result_data(resources)["resources"]) >= 3

                first_topic_id = plan["topics"][0]["id"]
                tracked = await session.call_tool(
                    "track_progress",
                    {
                        "learner_id": "test-learner",
                        "topic_id": first_topic_id,
                        "completed": True,
                    },
                )
                assert _result_data(tracked)["completed"] is True

                progress = await session.call_tool(
                    "get_learning_progress", {"learner_id": "test-learner"}
                )
                progress_data = _result_data(progress)
                assert progress_data["completed_count"] == 1
                assert progress_data["completed"][0]["id"] == first_topic_id

                suggestion = await session.call_tool(
                    "suggest_next_topic", {"learner_id": "test-learner"}
                )
                assert (
                    _result_data(suggestion)["next_topic"]["id"]
                    == plan["topics"][1]["id"]
                )

    asyncio.run(exercise_tools())
