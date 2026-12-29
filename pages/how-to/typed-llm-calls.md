# Make typed LLM calls

llm-saia gets Python values from a model instead of text: you name a type, and the answer comes
back as an instance of it. llm-infer connects it to the model.

```bash
pip install 'llm-infer[saia]'
```

Save this as `typed_llm_calls.py`:

```python
--8<-- "how-to/typed_llm_calls.py"
```

Run it with the values for your model, as in [Connect a model](connect-a-model.md):

```bash
LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python typed_llm_calls.py
```

The output looks like this; the wording depends on the model:

```text
Ticket(customer='Acme', problem='The export is broken', urgent=True)
False - The reply says the team is looking into it, but not when it will be fixed.
```

`extract` and `verify` are two of llm-saia's verbs:

- `extract` fills in a type of your own from a text.
- `verify` checks a text against a rule, and says whether it passed and why.
- The [other verbs](../llm-saia/INTRO.md#the-verbs) include `classify`, `choose` and `decompose`.

Each returns a result; the answer is in its `.value`.

## Your own prompt

When no verb fits, `complete_structured` takes any prompt and a type of yours, here `Draft`:

```python
@dataclass
class Draft:
    subject: str
    text: str

prompt = f"Draft a reply to this message: {MESSAGE}"
result = await saia.complete_structured(prompt, Draft)
print(result.value)
```

To give such a prompt a name and reuse it, write a [custom verb](../llm-saia/custom-verbs.md).

## When the answer does not fit

An answer that does not match the type raises `llm_saia.StructuredOutputError`. If every call does,
the server probably ignores the JSON schema that comes with the request.

For limits on the values, such as a score from 0 to 10, use a
[Pydantic model](../llm-saia/pydantic.md) as the type.
