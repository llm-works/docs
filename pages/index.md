---
hide:
  - toc
render_macros: true
---

# Open-source building blocks for production LLM agents

LLM Works is a Python platform of five packages: an application foundation, one client for every
model provider, typed LLM calls, a knowledge and learning layer, and an agent framework. Each
works on its own; together they take an agent from a first prototype to a service in production.
{ .lw-lead }

[Get started →](get-started/index.md){ .lw-cta }
[GitHub →](https://github.com/llm-works){ .lw-link }
{ .lw-actions }

## Start here

<div class="grid cards" markdown>

-   :lucide-rocket:{ .lw-card-icon }

    **[Get started](get-started/index.md)**

    What the platform is, how to install it, and a first agent in a few minutes.

-   :lucide-wrench:{ .lw-card-icon }

    **[How-to guides](how-to/index.md)**

    Task-focused recipes that use the packages together.

-   :lucide-lightbulb:{ .lw-card-icon }

    **[Concepts](concepts/index.md)**

    How the packages fit together, and why they are built the way they are.

</div>

## Packages

<div class="grid cards" markdown>

-   :lucide-bot:{ .lw-card-icon }

    **[llm-gent](llm-gent/index.md)** {{ versions["llm-gent"].link }}

    Agents composed from traits, run standalone or behind an HTTP runtime.

-   :lucide-brain:{ .lw-card-icon }

    **[llm-kelt](llm-kelt/index.md)** {{ versions["llm-kelt"].link }}

    Knowledge and learning: facts, feedback and retrieval in Postgres, and fine-tuning from them.

-   :lucide-braces:{ .lw-card-icon }

    **[llm-saia](llm-saia/index.md)** {{ versions["llm-saia"].link }}

    Typed verbs for LLM calls: verify, critique, extract and more, each with a typed result.

-   :lucide-cpu:{ .lw-card-icon }

    **[llm-infer](llm-infer/index.md)** {{ versions["llm-infer"].link }}

    One client for OpenAI, Anthropic, Google and OpenAI-compatible servers, plus a server for
    local models.

-   :lucide-layers:{ .lw-card-icon }

    **[appinfra](appinfra/index.md)** {{ versions["appinfra"].link }}

    Application foundation: configuration, logging, CLI tools, services and PostgreSQL.

</div>
