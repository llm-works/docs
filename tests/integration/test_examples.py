# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""The site's example code (examples/) runs against the packages of the `examples` extra.

Each example is a script that prints the model's answer. The model is a stub: an
endpoint on localhost, reached through the environment variables the pages tell readers to set.
Examples that store data need PostgreSQL with pgvector, at the URL in DOCS_EXAMPLES_PG_URL (CI
runs one as a service); without it they are skipped.
"""

import json
import os
import runpy
import sys
import threading
import tomllib
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import pytest
import yaml

ROOT = Path(__file__).parents[2] / "examples"
# Has a test of its own: it takes the model from its config file, and a command
APP = "how-to/assistant.py"
EXAMPLES = sorted({p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.py")} - {APP})
# Examples that use llm-kelt, which keeps its data in PostgreSQL
NEEDS_POSTGRES = {"how-to/knowledge_graph.py"}
KEY = "stub-key"
REPLY = "Hello from the stub model"
# An agent answers by calling its complete_task tool
CALL = {"name": "complete_task", "arguments": json.dumps({"status": "done", "conclusion": REPLY})}
TOOL_CALL = {"role": "assistant", "tool_calls": [{"id": "1", "type": "function", "function": CALL}]}


def _content(request: dict[str, Any]) -> str:
    """The reply as text: JSON with every field filled in when the request has a schema."""
    if "response_format" not in request:
        return REPLY
    fields = request["response_format"]["json_schema"]["schema"]["properties"]
    return json.dumps({k: REPLY if f["type"] == "string" else True for k, f in fields.items()})


def _completion(request: dict[str, Any]) -> dict[str, Any]:
    """The model's reply: a tool call when the request offers tools, else text."""
    text = {"role": "assistant", "content": _content(request)}
    message, reason = (TOOL_CALL, "tool_calls") if request.get("tools") else (text, "stop")
    choice = {"index": 0, "message": message, "finish_reason": reason}
    return {"model": request["model"], "choices": [choice]}


class _StubModel(BaseHTTPRequestHandler):
    """An OpenAI-compatible endpoint that gives every question the same answer."""

    def do_POST(self) -> None:
        """Answer a request that carries the key; refuse any other, as a hosted provider does."""
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        allowed = self.headers["Authorization"] == f"Bearer {KEY}"
        reply = _completion(request) if allowed else {"error": {"message": "no API key"}}
        body = json.dumps(reply).encode()
        self.send_response(200 if allowed else 401)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args: object) -> None:
        """No request log on stderr."""


@pytest.fixture
def stub_model(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """The stub on a free local port, set in the environment as the pages describe."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), _StubModel)
    # The poll interval is how long shutdown() waits
    thread = threading.Thread(target=server.serve_forever, args=(0.01,), daemon=True)
    thread.start()
    monkeypatch.setenv("LLM_BASE_URL", f"http://127.0.0.1:{server.server_address[1]}/v1")
    monkeypatch.setenv("LLM_MODEL", "stub")
    monkeypatch.setenv("OPENAI_API_KEY", KEY)
    yield
    server.shutdown()
    server.server_close()


@pytest.mark.usefixtures("stub_model")
@pytest.mark.parametrize("example", EXAMPLES)
def test_example_runs_with_a_stub_model(
    example: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """The script runs to the end and prints the model's answer."""
    if example in NEEDS_POSTGRES:
        url = os.environ.get("DOCS_EXAMPLES_PG_URL")
        if not url:
            pytest.skip("needs PostgreSQL with pgvector: set DOCS_EXAMPLES_PG_URL")
        # llm-kelt reads its database URL from config; an INFRA_ variable overrides it
        monkeypatch.setenv("INFRA_DBS_MAIN_URL", url)
    runpy.run_path(str(ROOT / example), run_name="__main__")
    assert REPLY in capsys.readouterr().out


@pytest.mark.usefixtures("stub_model")
def test_app_takes_its_model_from_the_environment(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """INFRA_ variables replace the settings in the app's config file."""
    monkeypatch.setenv("INFRA_LLM_BACKENDS_LOCAL_BASE_URL", os.environ["LLM_BASE_URL"])
    monkeypatch.setenv("INFRA_LLM_BACKENDS_LOCAL_API_KEY", KEY)
    monkeypatch.setattr(sys, "argv", ["assistant.py", "ask", "Say hello."])
    with pytest.raises(SystemExit) as exited:
        runpy.run_path(str(ROOT / APP), run_name="__main__")
    assert exited.value.code == 0
    assert REPLY in capsys.readouterr().out


def test_examples_run_against_the_documented_versions() -> None:
    """The examples extra installs each package at the ref its docs come from."""
    config = yaml.safe_load((ROOT.parent / "etc/docsite.yaml").read_text(encoding="utf-8"))
    project = tomllib.loads((ROOT.parent / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    # appinfra is not in the extra: it is installed first, on its own (`make workspace`)
    documented = {
        f"{name} @ git+{package['repo']}@{package['ref']}"
        for name, package in config["packages"].items()
        if name != "appinfra"
    }
    assert set(project["optional-dependencies"]["examples"]) == documented
