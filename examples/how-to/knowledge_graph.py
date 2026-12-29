# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""A knowledge graph: store who does what, and let a model answer from it.

LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python knowledge_graph.py
"""

import os

from appinfra.config import Config
from appinfra.log import create_root_lg
from llm_infer.client import Factory
from llm_kelt import ClientContext, ClientFactory
from llm_kelt.memory.kg import KGStore

SCOPE = "example:team"  # where these records are stored
QUESTION = "Who can I ask about Project Atlas?"


def save_team(kg: KGStore) -> None:
    """Store two people, a project and how they relate, afresh on each run."""
    kg.entities.delete_in_scope(SCOPE)
    alice = kg.entities.create(SCOPE, "Alice", "person").id
    bob = kg.entities.create(SCOPE, "Bob", "person").id
    atlas = kg.entities.create(SCOPE, "Project Atlas", "project").id
    kg.relationships.add(alice, atlas, "leads", SCOPE)
    kg.relationships.add(bob, atlas, "works on", SCOPE)
    kg.relationships.add(bob, alice, "reports to", SCOPE)


def facts_about(kg: KGStore, name: str) -> str:
    """An entity's relationships, one per line: "alice leads project atlas"."""
    entity = kg.entities.resolve(SCOPE, name)
    if entity is None:
        raise LookupError(f"not in the graph: {name}")
    relationships = kg.relationships.get_relationships(entity.id, SCOPE)
    ids = {i for r in relationships for i in (r.from_entity_id, r.to_entity_id)}
    names = {e.id: e.canonical_name for e in map(kg.entities.get, ids) if e}
    return "\n".join(
        f"{names[r.from_entity_id]} {r.relationship_type} {names[r.to_entity_id]}"
        for r in relationships
    )


def main() -> None:
    lg = create_root_lg(level="warning")
    context = ClientContext(context_key="example")
    config = Config.from_spec("llm-works", "llm-kelt")
    kelt = ClientFactory(lg).create_from_config(context, config)
    save_team(kelt.kg)
    facts = facts_about(kelt.kg, "Project Atlas")
    kelt.database.dispose()
    print(facts)

    with Factory(lg).openai(
        base_url=os.getenv("LLM_BASE_URL", "http://localhost:8000/v1"),
        default_model=os.getenv("LLM_MODEL", "default"),
        api_key=os.getenv("OPENAI_API_KEY"),
    ) as client:
        prompt = f"Facts:\n{facts}\n\nAnswer from these facts only: {QUESTION}"
        print(client.chat([{"role": "user", "content": prompt}]).content)


if __name__ == "__main__":
    main()
