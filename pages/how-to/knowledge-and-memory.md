# Answer from a knowledge graph

Keep facts as a graph in llm-kelt, and let an llm-gent agent answer questions from them. The
example stores a small team: who leads a project, who works on it, and who reports to whom.

## What you need

- llm-gent (`pip install llm-gent`), which brings in llm-kelt.
- A model that supports tool calls, as in the [Hello World! agent](../get-started/quickstart.md).
- PostgreSQL 16 or newer with pgvector. This starts one in a container (podman or docker), where
  llm-kelt looks for it by default:

    ```bash
    appinfra pg up
    ```

    To use another server, see the [llm-kelt quickstart](../llm-kelt/quickstart.md).

## The agent

Save this as `knowledge_graph_agent.py`:

```python
--8<-- "how-to/knowledge_graph_agent.py"
```

- `load_facts` opens llm-kelt on the database in its config, fills the graph, reads it back and
  closes the connection.
- `fill_graph` stores the people and the project as entities, and connects them with
  relationships. Every record belongs to a scope; `SCOPE` keeps this example's apart from others
  in the same database.
- `graph_facts` turns each relationship into a sentence, such as "bob reports to alice".
- `ask` sends those sentences and the question in one message. The agent's `directive` tells it to
  answer only from them.

The example passes on the whole graph. With a larger one, read only the entities a question is
about; [Knowledge graph](../llm-kelt/knowledge-graph.md) shows how to look them up.

## Run it

```bash
LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python knowledge_graph_agent.py
```

For a hosted provider, use its base URL and model name, and set `OPENAI_API_KEY`.

The wording depends on the model; the answer is something like:

```text
Bob works on Project Atlas and reports to Alice.
```

`appinfra pg down` stops the database.

## Next

- [Knowledge graph](../llm-kelt/knowledge-graph.md): scopes, aliases and links to stored facts.
- [Context injection and RAG](../llm-kelt/context-and-rag.md): facts picked by how well they match
  the question.
