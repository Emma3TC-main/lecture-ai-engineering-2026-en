"""Optional deterministic Lecture 06 Basic/Implementation tests; no LLM API calls.

Copy into tests/test_day6_homework.py after both server stages are applied.
"""

import json

from pydantic_ai.models.test import TestModel

from app.mcp_agent import build_mcp_agent
from app.mcp_server import make_quiz
from app import tools


def _local_config(tmp_path):
    path = tmp_path / "mcp_local_only.json"
    path.write_text(json.dumps({
        "mcpServers": {
            "glossary": {
                "command": "uv",
                "args": ["run", "python", "-m", "app.mcp_server"],
            }
        }
    }), encoding="utf-8")
    return path


def test_mcp_publishes_basic_and_implementation_tools(tmp_path):
    model = TestModel(call_tools=[])
    build_mcp_agent(_local_config(tmp_path)).run_sync("List tools", model=model)
    offered = {tool.name for tool in model.last_model_request_parameters.function_tools}
    assert {"glossary_search_glossary", "glossary_get_lecture_summary", "glossary_make_quiz"} <= offered


def test_make_quiz_returns_corrective_message_for_unavailable_lecture():
    output = make_quiz(99)
    assert "Lecture 99" in output
    assert "Choose an available lecture number" in output
    assert "question" not in output.lower()


def test_make_quiz_uses_existing_lecture3_tool_for_valid_lecture():
    available = sorted({x["lecture"] for x in tools.load_glossary() if isinstance(x.get("lecture"), int)})
    assert available
    lecture = available[0]
    payload = json.loads(make_quiz(lecture))
    assert payload["lecture"] == lecture
    assert isinstance(payload["question"], str) and payload["question"]
    assert isinstance(payload["answer"], str) and payload["answer"]
