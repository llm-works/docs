# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""The site's example code (examples/) runs against the released packages.

Each example is a script with a main() that prints the model's answer. The model is a stub:
llm-infer's router returns a canned reply, so no endpoint or API key is needed. Examples that
store data need PostgreSQL with pgvector, at the URL in DOCS_EXAMPLES_PG_URL (CI runs one as a
service; locally, the workspace's own server); without it they are skipped.
"""

import importlib.util
import os
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest
from llm_infer.client import ChatResponse
from llm_infer.client.router import LLMRouter

ROOT = Path(__file__).parents[2] / "examples"
EXAMPLES = sorted(p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*.py"))
# Examples that use llm-kelt, which keeps its data in PostgreSQL
NEEDS_POSTGRES = {"how-to/knowledge_graph_agent.py"}
REPLY = "Hello from the stub model"


def _load(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _stub_chat(self: LLMRouter, messages: list[dict[str, Any]], **kwargs: Any) -> ChatResponse:
    return ChatResponse(content=REPLY)


@pytest.mark.parametrize("example", EXAMPLES)
def test_example_runs_with_a_stub_model(
    example: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    """main() runs to the end and prints the model's answer."""
    if example in NEEDS_POSTGRES:
        url = os.environ.get("DOCS_EXAMPLES_PG_URL")
        if not url:
            pytest.skip("needs PostgreSQL with pgvector: set DOCS_EXAMPLES_PG_URL")
        # llm-kelt reads its database URL from config; an INFRA_ variable overrides it
        monkeypatch.setenv("INFRA_DBS_MAIN_URL", url)
    monkeypatch.setattr(LLMRouter, "chat", _stub_chat)
    _load(ROOT / example).main()
    assert REPLY in capsys.readouterr().out
