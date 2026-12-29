# Configure and log an app

appinfra turns a script into an app with a config file, structured logs and command-line options.
The one here asks a model a question, and takes the model from its config file.

```bash
pip install llm-infer
```

appinfra comes with it. Save the settings as `etc/assistant.yaml`, with the values for your model,
as in [Connect a model](connect-a-model.md):

```yaml
--8<-- "how-to/etc/assistant.yaml"
```

The key stays out of the file: it comes from `OPENAI_API_KEY`, if that is set, and `!secret` masks
it in the logs.

Save the app next to the `etc` folder, as `assistant.py`:

```python
--8<-- "how-to/assistant.py"
```

Run it:

```bash
python assistant.py ask "Say hello."
```

`.config` names the file to load, and `.cli` adds the options for logs and for another config file.
`@app.tool` makes a function a command; it finds the settings in `self.app.config` and the logger
in `self.lg`.

## Change a setting

An environment variable replaces a setting for one run, without an edit to the file. Its name is
`INFRA_` and the path to the setting:

```bash
INFRA_LLM_BACKENDS_LOCAL_MODEL=other-model python assistant.py ask "Say hello."
```

This works only for settings the file lists.

To switch to another file, give its path from the folder you are in:

```bash
python assistant.py --config etc/prod.yaml ask "Say hello."
```

## Read the logs

The config shows only warnings and errors. To see more for one run, set the level; options go
before the command:

```bash
python assistant.py --log-level info ask "Say hello."
```

```text
[2026-12-29 10:15:02,383] [I] asking      question[Say hello.] [87110] [/ask]
[2026-12-29 10:15:02,394] [I] answered    model[my-model] [87110] [/ask]
Hello, nice to meet you!
```

- The message says what happened, and `extra` carries the data. Python's logging keeps a few names
  for itself, such as `name` and `message`, so those cannot be keys in `extra`.
- `--log-json` writes each line as JSON, for tools that collect logs.
- llm-infer gets the same logger, so its warnings appear in the same place.

`python assistant.py --help` lists all options.

## More

- [Environment variables](../appinfra/guides/environment-variables.md): lists, numbers and empty
  values.
- [Config protocol](../appinfra/guides/config-protocol.md): where else a config file is looked for.
- [Logging builder](../appinfra/guides/logging-builder.md): log files, rotation and several outputs.
