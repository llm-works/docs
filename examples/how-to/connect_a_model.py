# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""Connect a model: one question through llm-infer.

LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python connect_a_model.py
"""

import os

from appinfra.log import create_root_lg
from llm_infer.client import Factory


def main() -> None:
    factory = Factory(create_root_lg(level="warning"))
    with factory.openai(
        base_url=os.getenv("LLM_BASE_URL", "http://localhost:8000/v1"),
        default_model=os.getenv("LLM_MODEL", "default"),
        api_key=os.getenv("OPENAI_API_KEY"),
    ) as client:
        response = client.chat([{"role": "user", "content": "Say hello."}])
        print(response.content)


if __name__ == "__main__":
    main()
