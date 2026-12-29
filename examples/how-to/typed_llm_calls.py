# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""Typed LLM calls: turn a message into a Ticket, and check a reply to it.

LLM_BASE_URL=http://localhost:8000/v1 LLM_MODEL=my-model python typed_llm_calls.py
"""

import asyncio
import os
from dataclasses import dataclass

from appinfra.log import create_root_lg
from llm_infer.client import Factory, SAIAAdapter
from llm_saia import SAIA

MESSAGE = "Dana from Acme here. The export is broken, and we need it by noon!"
REPLY = "Hi Dana, thanks for letting us know. We are looking into it."


@dataclass
class Ticket:
    customer: str
    problem: str
    urgent: bool


async def main() -> None:
    factory = Factory(create_root_lg(level="warning"))
    async with factory.openai(
        base_url=os.getenv("LLM_BASE_URL", "http://localhost:8000/v1"),
        default_model=os.getenv("LLM_MODEL", "default"),
        api_key=os.getenv("OPENAI_API_KEY"),
    ) as client:
        saia = SAIA.builder().backend(SAIAAdapter(client)).build()

        ticket = await saia.extract(MESSAGE, Ticket)
        print(ticket.value)

        check = await saia.verify(REPLY, "says when the problem will be fixed")
        print(check.value.passed, "-", check.value.reason)


if __name__ == "__main__":
    asyncio.run(main())
