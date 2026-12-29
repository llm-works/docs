# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""An agent that answers from a knowledge graph.

llm-kelt stores a small graph of people and a project in PostgreSQL; an llm-gent agent answers a
question with the graph's facts in its prompt. Needs PostgreSQL with pgvector (`appinfra pg up`)
and a model behind an OpenAI-compatible API:

    LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python knowledge_graph_agent.py

For a hosted provider, set OPENAI_API_KEY as well.
"""

import os
from typing import Any

from appinfra.config import Config
from appinfra.log import Logger, create_root_lg
from llm_gent import Platform, PlatformFactory
from llm_gent.agents.default import ChatAgent
from llm_gent.agents.default import Factory as PromptAgentFactory
from llm_kelt import ClientContext, ClientFactory
from llm_kelt.memory.kg import KGStore

# Every graph record lives in a scope; this example keeps its own
SCOPE = "example:team"


def fill_graph(kg: KGStore) -> None:
    """Three people, a project, and how they relate. Starts from an empty scope each run."""
    kg.entities.delete_in_scope(SCOPE)
    alice = kg.entities.create(SCOPE, "Alice", "person").id
    bob = kg.entities.create(SCOPE, "Bob", "person").id
    carol = kg.entities.create(SCOPE, "Carol", "person").id
    atlas = kg.entities.create(SCOPE, "Project Atlas", "project").id
    kg.relationships.add(alice, atlas, "leads", scope_key=SCOPE)
    kg.relationships.add(bob, alice, "reports_to", scope_key=SCOPE)
    kg.relationships.add(carol, alice, "reports_to", scope_key=SCOPE)
    kg.relationships.add(bob, atlas, "works_on", scope_key=SCOPE)


def graph_facts(kg: KGStore) -> list[str]:
    """Each edge of this example's graph as a sentence, e.g. "bob reports to alice".

    Reads see broader scopes too ("global" holds records every scope shares), so the entities
    are narrowed to this example's own scope.
    """
    entities = {e.id: e for e in kg.entities.in_scope(SCOPE) if e.scope_key == SCOPE}
    edges = kg.relationships.get_relationships_for_entities(list(entities), SCOPE, direction="from")
    return [
        f"{entities[r.from_entity_id].canonical_name} {r.relationship_type.replace('_', ' ')} "
        f"{entities[r.to_entity_id].canonical_name}"
        for rels in edges.values()
        for r in rels
        if r.to_entity_id in entities
    ]


def load_facts(lg: Logger) -> list[str]:
    """Fill llm-kelt's knowledge graph, in the database from its config, and read it back."""
    kelt = ClientFactory(lg).create_from_config(
        context=ClientContext(context_key="knowledge-graph-example"),
        config=Config.from_spec("llm-works", "llm-kelt"),
    )
    try:
        fill_graph(kelt.kg)
        return graph_facts(kelt.kg)
    finally:
        kelt.database.dispose()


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
    """An agent that answers questions from the facts in them."""
    agent = PromptAgentFactory(platform).from_config(
        {
            "identity": {"name": "team-agent"},
            "directive": "Answer only from the facts you are given. Be brief.",
            "tools": {"complete_task": {}},
            "chat": {},
        }
    )
    assert isinstance(agent, ChatAgent)  # what the chat section makes it
    return agent


def ask(agent: ChatAgent, facts: list[str], question: str) -> str:
    """The answer to the question, asked with the graph's facts in the same message."""
    listed = "\n".join(f"- {fact}" for fact in facts)
    return agent.ask(f"Facts:\n{listed}\n\nQuestion: {question}").content


def main() -> None:
    lg = create_root_lg(level="warning")
    facts = load_facts(lg)
    with PlatformFactory(lg).from_config({"llm": llm_config()}) as platform:
        agent = build_agent(platform)
        agent.start()
        try:
            print(ask(agent, facts, "Who works on Project Atlas, and who is their manager?"))
        finally:
            agent.stop()


if __name__ == "__main__":
    main()
