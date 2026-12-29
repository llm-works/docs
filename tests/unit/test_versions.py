# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""The version shown for a package: a release and its changelog, or a branch and its commits."""

from docsite.config import Package
from docsite.versions import shown_version

COMMIT = "f93d1ec" + "0" * 33


def _package(ref: str, repo: str = "https://github.com/o/pkg.git") -> Package:
    return Package(name="pkg", repo=repo, ref=ref, docs=("a.md",))


def test_release_links_to_its_changelog() -> None:
    """A release tag shows as the version, with its date."""
    shown = shown_version(_package("v1.2.3"), COMMIT, "2026-11-01")
    assert 'class="lw-version" href="https://github.com/o/pkg/blob/v1.2.3/CHANGELOG.md"' in (
        shown.link
    )
    assert shown.link.endswith(">v1.2.3</a>")
    assert (shown.released, shown.is_release) == ("2026-11-01", True)


def test_branch_is_marked_as_not_released() -> None:
    """A branch has no changelog of a release to link: it links to its commits."""
    shown = shown_version(_package("develop"), COMMIT, "2026-12-28")
    assert f'href="https://github.com/o/pkg/commits/{COMMIT}"' in shown.link
    assert "CHANGELOG" not in shown.link
    assert shown.released == "not released (f93d1ec)"
    assert not shown.is_release


def test_commit_is_shown_abbreviated() -> None:
    """A package at a full commit shows the short one."""
    assert ">f93d1ec</a>" in shown_version(_package(COMMIT), COMMIT, "2026-12-28").link


def test_repo_without_a_web_address_has_no_link() -> None:
    """A version from a repo that is not on GitHub is plain text."""
    shown = shown_version(_package("v1.2.3", repo="/srv/git/pkg"), COMMIT, "2026-11-01")
    assert shown.link == '<span class="lw-version">v1.2.3</span>'
