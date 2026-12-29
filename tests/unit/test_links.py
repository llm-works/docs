# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""Links in package docs that leave the docs tree become links to the repo at the ref."""

import pytest

from docsite.config import Package
from docsite.links import RepoLinks, follow_renames

BASE = "https://github.com/o/r/blob/v1.0.0"
# Files and directories of a repo whose docs root is pkg/docs
PATHS = frozenset(
    {
        "README.md",
        "CHANGELOG.md",
        "examples",
        "examples/demo.py",
        "examples/demo.png",
        "pkg",
        "pkg/docs",
        "pkg/docs/a.md",
    }
)
DOC = "pkg/docs/guides/guide.md"


def _rewrite(text: str) -> tuple[str, int]:
    return RepoLinks(docs_root="pkg/docs", paths=PATHS, base=BASE).rewrite(text, DOC)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Inline link out of the docs tree, its fragment kept
        ("See [it](../../../README.md#install).", f"See [it]({BASE}/README.md#install)."),
        # Image, and a directory (GitHub redirects a blob URL of a directory to its tree)
        ("![d](../../../examples/)", f"![d]({BASE}/examples)"),
        # An image file: the raw file, not GitHub's page for it
        ("![d](../../../examples/demo.png)", f"![d]({BASE}/examples/demo.png?raw=true)"),
        # ... joined to a query the link has
        ("![d](../../../examples/demo.png?v=2)", f"![d]({BASE}/examples/demo.png?raw=true&v=2)"),
        # Reference definition
        ("[readme]: ../../../README.md", f"[readme]: {BASE}/README.md"),
    ],
)
def test_links_out_of_the_docs_tree_point_at_the_repo(text: str, expected: str) -> None:
    """A link that resolves to a repo file outside the docs root is rewritten."""
    assert _rewrite(text) == (expected, 1)


@pytest.mark.parametrize(
    "text",
    [
        "[in](../a.md#x)",  # inside the docs tree
        "[absent](../../../SECURITY.md)",  # outside, but not in the repo: left to warn
        "[up](../../../../outside.md)",  # leaves the repo
        "[web](https://example.com/README.md)",
        "`a`[x]: ../../../README.md",  # a definition only starts a line
    ],
)
def test_other_links_are_left_alone(text: str) -> None:
    """Links into the docs tree, to nothing, out of the repo or absolute stay as written."""
    assert _rewrite(text) == (text, 0)


def test_code_is_left_alone() -> None:
    """Fenced code and inline code spans are not links."""
    text = (
        "```md\n[x](../../../README.md)\n```\n"
        "Use `[x](../../../README.md)` or ``a `[x](../../../README.md)` b``.\n"
    )
    assert _rewrite(text) == (text, 0)


def test_every_link_on_a_line_is_counted() -> None:
    """Several links on one line, in prose around a code span, are each rewritten."""
    text = "[a](../../../README.md) `code` [b](../../../CHANGELOG.md)\n"
    expected = f"[a]({BASE}/README.md) `code` [b]({BASE}/CHANGELOG.md)\n"
    assert _rewrite(text) == (expected, 2)


def test_links_follow_a_renamed_page() -> None:
    """Links to a page staged in another directory, and its own, point at the new places."""
    pkg = Package(
        name="pkg",
        repo="https://github.com/o/r",
        ref="v1.0.0",
        docs=("api/run.md", "api/run/tasks.md", "api/other.md"),
        rename={"api/run.md": "api/run/index.md"},
    )
    files = {
        "api/run/index.md": "[t](run/tasks.md#spawn) [o](other.md) [here](#x) [w](https://e.com)",
        "api/run/tasks.md": "[up](../run.md#x) [o](../other.md)",
        "api/other.md": "[r](run.md) [t](run/tasks.md)",
    }
    assert follow_renames(pkg, files) == {
        "api/run/index.md": "[t](tasks.md#spawn) [o](../other.md) [here](#x) [w](https://e.com)",
        "api/run/tasks.md": "[up](index.md#x) [o](../other.md)",
        "api/other.md": "[r](run/index.md) [t](run/tasks.md)",
    }
