---
render_macros: true
---

# Installation

{% if versions.values() | rejectattr("is_release") | list -%}
!!! note "These docs are ahead of the releases"

    They describe packages as they are on their development branches. The commands on this page
    install the latest releases, which may lack some of what the docs show.
{%- endif %}

## Requirements

- Python 3.11 or newer.
- A model behind an OpenAI-compatible API: a local server (such as `llm-infer serve`, vLLM or
  Ollama) or a hosted provider with an API key.
- For llm-kelt only: PostgreSQL 16 or newer with the pgvector extension.

## The whole stack

```bash
pip install llm-gent
```

llm-gent depends on the other four packages, so this installs llm-gent, llm-kelt, llm-saia,
llm-infer and appinfra. These docs cover llm-gent {{ versions["llm-gent"].link }}.

## Single packages

Each package also works on its own, with only what it depends on:

| Package | Version in these docs | Install | Other LLM Works packages it brings in |
|---|---|---|---|
| llm-kelt | {{ versions["llm-kelt"].link }} | `pip install llm-kelt` | llm-infer, llm-saia, appinfra |
| llm-saia | {{ versions["llm-saia"].link }} | `pip install llm-saia` | none |
| llm-infer | {{ versions["llm-infer"].link }} | `pip install llm-infer` | appinfra |
| appinfra | {{ versions["appinfra"].link }} | `pip install appinfra` | none |

llm-infer has extras for more backends, for example `pip install 'llm-infer[anthropic]'` for
Anthropic, and `pip install 'llm-infer[runtime]'` to serve local models with `llm-infer serve`.
See [llm-infer](../llm-infer/index.md).

## PostgreSQL for llm-kelt

llm-kelt stores facts, feedback and its knowledge graph in PostgreSQL with pgvector. appinfra,
installed with it, starts one in a container (podman or docker) on port 25432:

```bash
appinfra pg up
```

`appinfra pg down` stops it. Any other PostgreSQL 16+ where the `vector` extension can be
installed works too; see the [llm-kelt quickstart](../llm-kelt/quickstart.md) for pointing
llm-kelt at it.
