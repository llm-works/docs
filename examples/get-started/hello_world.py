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
from llm_gent import Agent, AgentFactory, LLMTrait


def llm_config() -> dict[str, Any]:
    """One model backend: an OpenAI-compatible endpoint, from the environment."""
    return {
        "default": "main",
        "backends": {
            "main": {
                "type": "openai_compatible",
                "base_url": os.getenv("LLM_BASE_URL", "http://localhost:8000/v1"),
                "model": os.getenv("LLM_MODEL", "default"),
            }
        },
    }


def build_agent() -> Agent:
    """An agent with two traits: llm (model access) and directive (its system prompt)."""
    lg = create_root_lg(level="warning")
    return AgentFactory(lg).from_config(
        {
            "identity": {"name": "hello-agent"},
            "llm": llm_config(),
            "directive": "You are a concise assistant.",
            "traits": {"required": ["llm", "directive"]},
        }
    )


def ask(agent: Agent, question: str) -> str:
    """Send one user message; the directive is prepended as the system message."""
    result = agent.require_trait(LLMTrait).complete([{"role": "user", "content": question}])
    return result.content


def main() -> None:
    agent = build_agent()
    agent.start()
    try:
        print(ask(agent, "Say hello."))
    finally:
        agent.stop()


if __name__ == "__main__":
    main()
