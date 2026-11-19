# What is LLM Works

LLM Works is five open-source Python packages for building LLM applications and agents. Each
works on its own; together they cover the path from a first model call to an agent running as a
service.

## The packages

From the agent at the top down to the foundation:

| Package | What it is for |
|---|---|
| [llm-gent](../llm-gent/index.md) | Agents built from traits (model access, memory, tools, directives), run standalone or behind an HTTP runtime. |
| [llm-kelt](../llm-kelt/index.md) | Knowledge and learning in PostgreSQL: facts, feedback, a knowledge graph, retrieval for prompts, and fine-tuning data from them. |
| [llm-saia](../llm-saia/index.md) | Typed LLM calls: verbs such as verify, critique and extract, each returning a typed result instead of free text. |
| [llm-infer](../llm-infer/index.md) | One client for OpenAI, Anthropic, Google and OpenAI-compatible servers, with routing, fallback and retries; plus `llm-infer serve` for local models. |
| [appinfra](../appinfra/index.md) | The application foundation: configuration, logging, CLI tools, services and PostgreSQL. |

## How they fit together

Each package builds on the ones below it. llm-infer runs on appinfra; llm-kelt uses llm-infer
and llm-saia; llm-gent brings them all together in an agent. An application can stop at any
level: a script that only needs typed calls uses llm-saia, a service that only needs one client
for several providers uses llm-infer.

## Which ones you need

| You want to | Use |
|---|---|
| Call models from several providers through one client | llm-infer |
| Get typed, checked results from an LLM | llm-saia (with llm-infer for the model) |
| Give an application memory, retrieval or training data | llm-kelt |
| Build an agent | llm-gent, which installs the rest |

## Next

- [Installation](installation.md)
- [Hello World! agent](quickstart.md)
