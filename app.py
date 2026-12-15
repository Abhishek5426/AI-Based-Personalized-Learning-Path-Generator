"""Optional Streamlit dashboard that calls the MCP server over stdio."""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path
from typing import Any

import streamlit as st
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVER_FILE = Path(__file__).resolve().with_name("server.py")


async def _call_mcp_tool(tool_name: str, arguments: dict[str, Any]) -> Any:
    """Start an MCP server, initialize a session, and invoke one registered tool."""
    server_parameters = StdioServerParameters(
        command=sys.executable,
        args=[str(SERVER_FILE)],
        env={**os.environ, "PYTHONUNBUFFERED": "1"},
    )
    async with stdio_client(server_parameters) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments=arguments)
    if result.isError:
        details = "\n".join(
            item.text for item in result.content if hasattr(item, "text")
        )
        raise RuntimeError(details or f"MCP tool '{tool_name}' returned an error.")
    if result.structuredContent is not None:
        return result.structuredContent
    for item in result.content:
        if hasattr(item, "text"):
            try:
                return json.loads(item.text)
            except json.JSONDecodeError:
                return item.text
    return None


def call_mcp_tool(tool_name: str, arguments: dict[str, Any]) -> Any:
    """Synchronous wrapper used by Streamlit's button callbacks."""
    return asyncio.run(_call_mcp_tool(tool_name, arguments))


st.set_page_config(page_title="Personalized Learning Path", page_icon="🧭")
st.title("🧭 AI-Based Personalized Learning Path Generator")
st.caption("Create a study roadmap and track it through five real MCP tools.")

with st.sidebar:
    st.header("Your learning profile")
    learner_id = st.text_input("Learner ID", value="default")
    subject = st.text_input("Subject", value="Artificial Intelligence")
    skill_level = st.selectbox("Current skill level", ["Beginner", "Intermediate", "Advanced"])
    career_goal = st.text_input("Career goal", value="AI Engineer")
    daily_hours = st.number_input("Study hours per day", min_value=0.25, max_value=24.0, value=2.0, step=0.25)
    interests_text = st.text_input("Interests (comma-separated)", value="")
    knowledge_text = st.text_input("Topics you already know (comma-separated)", value="")
    generate = st.button("Generate / update my roadmap", type="primary")

if generate:
    try:
        result = call_mcp_tool(
            "generate_learning_path",
            {
                "subject": subject,
                "skill_level": skill_level.lower(),
                "career_goal": career_goal,
                "daily_study_hours": daily_hours,
                "interests": [item.strip() for item in interests_text.split(",") if item.strip()],
                "current_knowledge": [item.strip() for item in knowledge_text.split(",") if item.strip()],
                "learner_id": learner_id,
            },
        )
        st.session_state["active_learner_id"] = learner_id
        st.session_state["roadmap_result"] = result
    except Exception as error:
        st.error(f"Could not generate the roadmap: {error}")

active_learner_id = st.session_state.get("active_learner_id", learner_id)
try:
    plan = call_mcp_tool("get_learning_progress", {"learner_id": active_learner_id})
except (ValueError, RuntimeError):
    plan = None

if plan:
    st.subheader(f"{plan['subject']} → {career_goal}")
    st.progress(plan["progress_percent"] / 100, text=f"{plan['progress_percent']}% complete")
    st.caption(f"{plan['completed_count']} of {plan['total_count']} topics completed")

    try:
        suggestion = call_mcp_tool("suggest_next_topic", {"learner_id": active_learner_id})
        st.info(suggestion["message"])
    except (ValueError, RuntimeError) as error:
        st.error(f"Could not suggest the next topic: {error}")

    for topic in plan["topics"]:
        with st.expander(f"{'✅' if topic['completed'] else '⬜'} {topic['title']}"):
            st.write(topic["description"])
            st.caption(
                f"About {topic['estimated_hours']} hours "
                f"({topic['estimated_days']} study days)"
            )
            st.markdown("**Free resources**")
            for resource in topic["resources"]:
                st.markdown(f"- [{resource['title']}]({resource['url']}) — {resource['type']}")
            if st.button(
                "Mark pending" if topic["completed"] else "Mark complete",
                key=f"progress-{active_learner_id}-{topic['id']}",
            ):
                try:
                    call_mcp_tool(
                        "track_progress",
                        {
                            "learner_id": active_learner_id,
                            "topic_id": topic["id"],
                            "completed": not topic["completed"],
                        },
                    )
                    st.rerun()
                except (ValueError, RuntimeError) as error:
                    st.error(f"Could not update progress: {error}")
else:
    st.info("Fill in your profile and generate a roadmap to get started.")

with st.expander("Recommend resources for another topic"):
    resource_topic = st.text_input("Topic to explore", key="resource-topic")
    if st.button("Find free resources"):
        try:
            recommendations = call_mcp_tool(
                "recommend_resources", {"topic": resource_topic}
            )
            for resource in recommendations["resources"]:
                st.markdown(f"- [{resource['title']}]({resource['url']}) — {resource['type']}")
        except Exception as error:
            st.error(f"Could not find resources: {error}")
