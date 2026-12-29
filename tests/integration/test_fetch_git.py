# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""Cloning packages at their refs with real git, against a local repository."""

import subprocess
from pathlib import Path

import pytest
from appinfra.log import Logger

from docsite.config import Package
from docsite.fetch import FetchError, PackageFetcher, checked_out
from tests.integration.conftest import TAG, git


def _package(repo: Path, ref: str = TAG) -> Package:
    # A file:// URL goes through git's transport like a remote, so --depth applies
    return Package(name="pkg", repo=repo.as_uri(), ref=ref, docs=("INTRO.md",))


def test_clones_the_tag_into_build_dir(lg: Logger, package_repo: Path, tmp_path: Path) -> None:
    """The checkout holds the tagged docs."""
    dest = PackageFetcher(lg, tmp_path / "build").fetch(_package(package_repo))
    assert (dest / "docs" / "INTRO.md").is_file()


def test_unknown_ref_fails(lg: Logger, package_repo: Path, tmp_path: Path) -> None:
    """A ref that does not exist stops the build with git's message."""
    with pytest.raises(FetchError, match="v9.9.9"):
        PackageFetcher(lg, tmp_path / "build").fetch(_package(package_repo, "v9.9.9"))


def _commit_intro(repo: Path, text: str) -> str:
    """Commit a new INTRO.md; return the commit."""
    (repo / "docs" / "INTRO.md").write_text(text, encoding="utf-8")
    git(repo, "commit", "--quiet", "-am", text)
    return checked_out(repo)[0]


def test_failed_fetch_keeps_the_checkout(lg: Logger, package_repo: Path, tmp_path: Path) -> None:
    """The old checkout stays until its replacement is complete: a live server reads it."""
    fetcher = PackageFetcher(lg, tmp_path / "build")
    dest = fetcher.fetch(_package(package_repo))
    with pytest.raises(FetchError):
        fetcher.fetch(_package(package_repo, "v9.9.9"))
    assert (dest / "docs" / "INTRO.md").is_file()


def test_damaged_checkout_is_replaced(lg: Logger, package_repo: Path, tmp_path: Path) -> None:
    """A checkout that git cannot read does not stop the build."""
    fetcher = PackageFetcher(lg, tmp_path / "build")
    dest = fetcher.fetch(_package(package_repo))
    index = dest / ".git" / "index"
    index.write_bytes(index.read_bytes()[:20])
    fetcher.fetch(_package(package_repo))
    git(dest, "diff", "--quiet", "HEAD")  # fails when git cannot read it, or a file differs


def test_only_a_new_commit_replaces_the_checkout(
    lg: Logger, package_repo: Path, tmp_path: Path
) -> None:
    """Fetching the same commit again leaves the files alone; a new commit replaces them."""
    fetcher = PackageFetcher(lg, tmp_path / "build")
    intro = fetcher.fetch(_package(package_repo, "main")) / "docs" / "INTRO.md"
    before = intro.stat().st_ino, intro.stat().st_mtime_ns
    fetcher.fetch(_package(package_repo, "main"))
    assert (intro.stat().st_ino, intro.stat().st_mtime_ns) == before
    _commit_intro(package_repo, "# Newer\n")
    fetcher.fetch(_package(package_repo, "main"))
    assert intro.read_text(encoding="utf-8") == "# Newer\n"
    assert [p.name for p in (tmp_path / "build").iterdir()] == ["pkg"]


def test_full_commit_is_checked_out(lg: Logger, package_repo: Path, tmp_path: Path) -> None:
    """A ref can be a commit, as in pip's git requirements, though the branch has moved on."""
    older = _commit_intro(package_repo, "# Older\n")
    _commit_intro(package_repo, "# Newer\n")
    dest = PackageFetcher(lg, tmp_path / "build").fetch(_package(package_repo, older))
    assert (dest / "docs" / "INTRO.md").read_text(encoding="utf-8") == "# Older\n"


def test_checked_out_reads_a_signed_commit(
    monkeypatch: pytest.MonkeyPatch, package_repo: Path, tmp_path: Path
) -> None:
    """With log.showSignature set, git prints the signature check before the commit."""
    key = tmp_path / "key"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
    signing = ("-c", "gpg.format=ssh", "-c", f"user.signingkey={key}")
    git(package_repo, *signing, "commit", "--quiet", "--allow-empty", "-S", "-m", "signed")
    monkeypatch.setenv("GIT_CONFIG_COUNT", "1")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "log.showSignature")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "true")
    commit, date = checked_out(package_repo)
    assert (len(commit), len(date)) == (40, len("2026-12-29"))
