# Use a knowledge graph

llm-kelt keeps a graph of named things and how they relate, in PostgreSQL. Look up the thing a
question is about, and give the model what the graph knows about it.

```bash
pip install llm-kelt
appinfra pg up
```

The second command starts PostgreSQL with pgvector in a container (podman or docker), where
llm-kelt looks for it by default. To use your own server, see the
[llm-kelt quickstart](../llm-kelt/quickstart.md).

Save this as `knowledge_graph.py`:

```python
--8<-- "how-to/knowledge_graph.py"
```

Run it with the values for your model, as in [Connect a model](connect-a-model.md):

```bash
LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python knowledge_graph.py
```

It prints the facts it found, then the answer, whose wording depends on the model:

```text
alice leads project atlas
bob works on project atlas
You can ask Alice, who leads the project, or Bob, who works on it.
```

- `save_team` stores entities (Alice, Bob, Project Atlas) and the relationships between them.
- `facts_about` finds an entity by its name and reads its relationships. That Bob reports to Alice
  is in the graph too, but it is not about the project, so the model never sees it.
- `SCOPE` says where the records are stored. Lookups also search the broader scopes, here `example`
  and `global`. [Knowledge graph](../llm-kelt/knowledge-graph.md) explains scopes, other names for
  an entity (aliases) and links to stored facts.

`appinfra pg down` stops the database.

## In an agent

An agent takes the facts the same way: put them in the message you give to `agent.ask`, as in the
[Hello World! agent](../get-started/quickstart.md).

## Without a graph

When your facts are plain sentences rather than things and relations, llm-kelt can pick the ones
that match a question. See [Context injection and RAG](../llm-kelt/context-and-rag.md).
