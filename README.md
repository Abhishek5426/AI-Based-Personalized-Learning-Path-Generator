# AI-Based Personalized Learning Path Generator

A beginner-friendly learning roadmap builder implemented as a real **Model Context Protocol (MCP)** server. An MCP client can discover and call five tools to create roadmaps, find free learning resources, and track progress. The optional Streamlit dashboard is itself an MCP client: its buttons send tool calls to a separate server process over MCP's standard input/output transport.

The starter version works offline and needs no paid API or API key. It uses a small, editable curriculum and trusted free resource links; it does not pretend to generate text with a language model.

## What it does

- Builds a staged learning path from a subject, skill level, career goal, daily study time, interests, and topics the learner already knows.
- Adds descriptions, estimated hours and study days, and curated free resources to each topic.
- Persists each learner's plan and completed topics in a local JSON file.
- Lets an MCP client recommend resources, mark topics complete or pending, show progress, and suggest the next topic.

## Project structure

```text
personalized-learning-path-generator/
├── .vscode/
│   ├── mcp.json              # VS Code MCP server launch configuration
│   └── tasks.json            # VS Code task for the Streamlit dashboard
├── data/                     # Created on first progress update
│   └── progress.json         # Local learner roadmaps and completion state
├── tests/
│   ├── test_learning_path.py # Curriculum and input-validation tests
│   └── test_mcp_server.py    # End-to-end tests using the MCP stdio protocol
├── app.py                    # Optional Streamlit MCP client dashboard
├── learning_path.py          # Roadmap creation and free-resource catalog
├── progress_store.py         # JSON persistence and progress validation
├── server.py                 # FastMCP server and its five exposed tools
├── requirements.txt          # Python dependencies
└── README.md                 # This guide
```

### Important files and functions

- **`server.py`** creates `FastMCP` and registers the five tools using `@mcp.tool()`. `mcp.run(transport="stdio")` starts an MCP server; it is not a standalone HTTP API.
- **`learning_path.py`** contains `build_learning_path`, which validates the learner profile and creates the curriculum, and `recommend_resources_for_topic`, which returns curated free references. The default content is deterministic and requires no API key.
- **`progress_store.py`** reads and writes JSON, validates learner and topic IDs, and provides `save_learning_path`, `mark_topic_complete`, and `get_progress`. It writes a temporary file before replacing the saved file to avoid leaving a partial JSON document.
- **`app.py`** is an optional browser UI. `_call_mcp_tool` starts the MCP server, initializes an MCP client session, and calls a named tool. This makes dashboard actions real MCP calls rather than direct function calls.
- **`tests/`** verifies both the roadmap behavior and tool discovery/invocation through a real MCP stdio session.
- **`.vscode/mcp.json`** tells a compatible VS Code MCP client how to launch the server. Open this folder as the VS Code workspace for `${workspaceFolder}` to resolve to this project.

## Installation (Windows PowerShell)

From this directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell prevents virtual-environment activation, use `.venv\Scripts\python.exe` and `.venv\Scripts\pip.exe` directly instead.

## Run the MCP server

```powershell
python server.py
```

The server waits for an MCP client on standard input/output, so it may appear idle in a terminal. Stop it with `Ctrl+C`. Do not send regular log output to stdout; stdout is reserved for MCP messages.

### Test with MCP Inspector

Install Node.js if it is not already available, then run this from the project directory:

```powershell
npx -y @modelcontextprotocol/inspector python server.py
```

The Inspector launches the server over stdio. Select the connection in Inspector, open **Tools**, and try `generate_learning_path`, `recommend_resources`, `track_progress`, `get_learning_progress`, and `suggest_next_topic`. For the progress tools, generate a path first using the same `learner_id`.

### VS Code MCP configuration

Open this project folder in VS Code. Its `.vscode/mcp.json` defines the server command and script path. If your Python executable is not on `PATH`, change `"command": "python"` to the full path of the Python executable in your virtual environment.

## Run the optional dashboard

From VS Code, run **Terminal → Run Task → Run Streamlit dashboard**. This task uses the project's virtual environment directly.

Or, from a terminal in this directory:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit. Avoid running `app.py` with Code Runner's **Run Code** button: it may select a different Python interpreter, and the dashboard must be started with `streamlit run`. The dashboard starts a server process for each tool request, communicates over MCP stdio, and stores progress in `data/progress.json`.

## Run tests

```powershell
python -m pytest -v
```

The MCP integration test starts the actual server process and exercises all five tools using the MCP Python client. It uses a temporary data directory, so it does not change your saved learner progress.

## Example

Generate a path by calling the MCP `generate_learning_path` tool with:

```json
{
  "subject": "Artificial Intelligence",
  "skill_level": "beginner",
  "career_goal": "AI Engineer",
  "daily_study_hours": 2,
  "interests": ["robotics"],
  "current_knowledge": [],
  "learner_id": "default"
}
```

The response contains a personalized note, an estimated total workload, and topics with descriptions, free resources, and time estimates. Example excerpt:

```json
{
  "subject": "Artificial Intelligence",
  "career_goal": "AI Engineer",
  "daily_study_hours": 2.0,
  "estimated_total_hours": 184,
  "estimated_total_days": 92,
  "topics": [
    {
      "id": "python-foundations",
      "phase": 1,
      "title": "Python programming foundations",
      "estimated_hours": 24,
      "estimated_days": 12,
      "already_familiar": false,
      "resources": [
        {
          "title": "Python Tutorial",
          "type": "Official documentation",
          "url": "https://docs.python.org/3/tutorial/"
        }
      ]
    }
  ]
}
```

Estimates are learning-planning suggestions, not guarantees. A learner who lists existing knowledge gets shorter review estimates for matching foundations. Intermediate and advanced learners skip earlier introductory stages.

### Tool reference

| MCP tool | Inputs | Purpose |
| --- | --- | --- |
| `generate_learning_path` | `subject`, `skill_level`, `career_goal`; optional `daily_study_hours`, `interests`, `current_knowledge`, `learner_id` | Create and save a personalized roadmap. |
| `recommend_resources` | `topic` | Return free tutorials, official documentation, and courses. |
| `track_progress` | `topic_id`; optional `completed`, `learner_id` | Mark a saved topic complete or pending. |
| `get_learning_progress` | optional `learner_id` | Return completed topics, pending topics, and percentage complete. |
| `suggest_next_topic` | optional `learner_id` | Suggest the first pending topic, or report that all topics are complete. |

`skill_level` must be `beginner`, `intermediate`, or `advanced`; `daily_study_hours` must be between 0.25 and 24. A learner ID may contain 1–64 letters, numbers, underscores, or hyphens. Tool errors explain invalid input or missing roadmaps.

## Architecture

```mermaid
flowchart LR
    Learner --> UI[Optional Streamlit dashboard]
    UI -->|MCP client session over stdio| Server[FastMCP server]
    Inspector[MCP Inspector] -->|MCP client session over stdio| Server
    VSCode[VS Code MCP client] -->|MCP client session over stdio| Server
    Server --> Tools[Five registered MCP tools]
    Tools --> Curriculum[Offline curriculum and free resource catalog]
    Tools --> Store[JSON progress store]
    Store --> File[(data/progress.json)]
```

The dashboard, Inspector, and VS Code are MCP clients. They start or connect to the FastMCP process and exchange MCP tool calls; the server validates requests and uses the Python modules to produce the result and save progress.

## Data and privacy

Progress is stored locally in `data/progress.json`, created when a roadmap is generated. The file is ignored by Git. No learner information is sent to an AI API. Back up or remove this file yourself if you want to preserve or clear progress.
