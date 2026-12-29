# Architecture

Five Python packages, one stack. An application takes all of it for an agent, or only the layer it
needs.

## The layers

Each package requires only what is below it. llm-saia can call models through llm-infer's optional
adapter; neither requires the other.

<div class="lw-layers" markdown>
<p class="lw-other" style="grid-area: app" markdown>Your application :lucide-app-window:</p>
<p class="lw-pkg" style="grid-area: gent" markdown>
**[llm-gent](../llm-gent/index.md)** Agents :lucide-bot:
</p>
<p class="lw-pkg" style="grid-area: kelt" markdown>
**[llm-kelt](../llm-kelt/index.md)** Knowledge, conversations, training data :lucide-brain:
</p>
<p class="lw-pkg" style="grid-area: saia" markdown>
**[llm-saia](../llm-saia/index.md)** Typed LLM calls :lucide-braces:
</p>
<p class="lw-pkg" style="grid-area: infer" markdown>
**[llm-infer](../llm-infer/index.md)** Model client :lucide-cpu:
</p>
<p class="lw-other lw-server" style="grid-area: models" markdown>Model servers :lucide-server:</p>
<p class="lw-pkg" style="grid-area: base" markdown>
**[appinfra](../appinfra/index.md)** Runtime, config, logging, database :lucide-layers:
</p>
<p class="lw-other lw-server" style="grid-area: data" markdown>PostgreSQL :lucide-database:</p>
</div>

## A flow at work

llm-gent runs work with many steps as a flow: plain code, with loops and branches. Each step can use
the model that suits it.

<div class="lw-flow" markdown>
<div class="lw-other" markdown>
<p markdown>:lucide-app-window: Your application</p>
<p class="lw-goal">goal</p>
<p class="lw-result">result</p>
</div>
<div class="lw-steps" markdown>
<p markdown>:lucide-bot: **llm-gent**</p>
<p class="lw-step lw-next">plan</p>
<p class="lw-step lw-next">work</p>
<p class="lw-step">review</p>
<p class="lw-again"><span>until it passes</span></p>
</div>
<div markdown>
<p markdown>:lucide-braces: **llm-saia**</p>
<p class="lw-step lw-above lw-below" markdown>**decompose** a list of tasks</p>
<p class="lw-step lw-above lw-below" markdown>**complete** runs the tools</p>
<p class="lw-step lw-above lw-below" markdown>**verify** pass or fail</p>
</div>
<div markdown>
<p markdown>:lucide-cpu: **llm-infer**</p>
<p class="lw-step lw-client">one client for every provider</p>
</div>
<div class="lw-other" markdown>
<p markdown>:lucide-server: Model servers</p>
<p class="lw-step lw-above">Claude</p>
<p class="lw-step lw-above">local model</p>
<p class="lw-step lw-above">GPT</p>
</div>
</div>

A flow can save its progress. After a stop or a crash, it continues from the last save.

## From one agent to 100,000

appinfra's runtime runs a task as a coroutine, a thread or a process of its own, all with the same
call. It adds less than 1 KB to an idle coroutine, and 100,000 idle agents take about 1 GB in one
process. The models are the limit, not the runtime.

<div class="lw-flow lw-agents" markdown>
<div class="lw-other" markdown>
<p markdown>:lucide-app-window: Your application</p>
<p class="lw-goal">asks</p>
</div>
<div class="lw-steps" markdown>
<p markdown>:lucide-bot: **llm-gent**</p>
<p class="lw-step lw-next lw-below">agent</p>
<p class="lw-step lw-next lw-below">agent</p>
<p class="lw-step lw-below">agent</p>
</div>
<div markdown>
<p markdown>:lucide-layers: **appinfra** <small>service</small></p>
<p class="lw-step lw-client">starts, stops and restarts after a crash</p>
</div>
<div class="lw-kinds" markdown>
<p markdown>:lucide-layers: **appinfra** <small>runtime</small></p>
<p class="lw-step lw-above lw-coroutine" markdown>**coroutine** 100,000 in one process</p>
<p class="lw-step lw-above lw-thread" markdown>**thread** for code that blocks</p>
<p class="lw-step lw-above lw-process" markdown>**process** a core of its own</p>
</div>
</div>

An API, a worker or a scheduled job runs as a [service](../appinfra/api/service.md) on the same
[runtime](../appinfra/api/runtime/index.md).

## Where to start

With the [Hello World! agent](../get-started/quickstart.md), or with a single layer:
[a knowledge graph](../how-to/knowledge-and-memory.md),
[typed LLM calls](../how-to/typed-llm-calls.md),
[one client for all models](../how-to/connect-a-model.md) or
[configuration and logging](../how-to/configure-and-log.md).
