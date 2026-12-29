# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""Hello World! agent: an llm-gent agent that answers through llm-infer.

Run it against any OpenAI-compatible endpoint:

    LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python hello_world.py

For a hosted provider, set OPENAI_API_KEY as well.
"""

import os
from typing import Any

from appinfra.log import create_root_lg
from llm_gent import Platform, PlatformFactory
from llm_gent.agents.default import ChatAgent
from llm_gent.agents.default import Factory as PromptAgentFactory


def llm_config() -> dict[str, Any]:
    """One model backend: an OpenAI-compatible endpoint, from the environment."""
    return {
        "default": "main",
        "backends": {
            "main": {
                "type": "openai_compatible",
                "base_url": os.getenv("LLM_BASE_URL", "http://localhost:8000/v1"),
                "model": os.getenv("LLM_MODEL", "default"),
                "api_key": os.getenv("OPENAI_API_KEY"),
            }
        },
    }


def build_agent(platform: Platform) -> ChatAgent:
    """An agent with a system prompt that answers questions."""
    agent = PromptAgentFactory(platform).from_config(
        {
            "identity": {"name": "hello-agent"},
            "directive": "You are a concise assistant.",
            "tools": {"complete_task": {}},
            "chat": {},
        }
    )
    assert isinstance(agent, ChatAgent)  # what the chat section makes it
    return agent


def main() -> None:
    lg = create_root_lg(level="warning")
    with PlatformFactory(lg).from_config({"llm": llm_config()}) as platform:
        agent = build_agent(platform)
        agent.start()
        try:
            print(agent.ask("Say hello.").content)
        finally:
            agent.stop()


if __name__ == "__main__":
    main()
