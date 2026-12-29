# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""An app with a config file, logs and command-line options."""

import sys

from appinfra.app import AppBuilder, Tool
from llm_infer.client import Factory

app = (
    AppBuilder("assistant")
    .config(namespace="example", name="assistant")
    .cli(log=True, config_file=True)
    .build()
)


@app.tool(name="ask", help="Ask the model a question")
@app.argument("question")
def ask(self: Tool) -> int:
    self.lg.info("asking", extra={"question": self.args.question})
    with Factory(self.lg).from_config(self.app.config.llm) as client:
        response = client.chat([{"role": "user", "content": self.args.question}])
    self.lg.info("answered", extra={"model": response.model})
    print(response.content)
    return 0


if __name__ == "__main__":
    sys.exit(app.main())
