# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""Fetch the inputs of a build: each package at its git ref, and the main site's nav and brand
stylesheets."""

import http.client
import subprocess
import tempfile
import urllib.request
from pathlib import Path

from appinfra.log import Logger

from .config import NavConfig, Package

# www.llm-works.ai sits behind Cloudflare, which rejects urllib's default User-Agent with a
# 403; an agent naming this build is accepted.
USER_AGENT = "llm-works-docs-build (+https://github.com/llm-works/docs)"


class FetchError(RuntimeError):
    """A package or the nav partial could not be fetched."""


class PackageFetcher:
    """Clones packages at their refs into the build directory."""

    def __init__(self, lg: Logger, build_dir: Path) -> None:
        self._lg = lg
        self._build_dir = build_dir

    def fetch(self, pkg: Package) -> Path:
        """Check `pkg` out at its ref into <build_dir>/<name>; an unchanged checkout stays as is."""
        dest = self._build_dir / pkg.name
        self._build_dir.mkdir(parents=True, exist_ok=True)
        # Cloned aside, then swapped in: `make serve` may be reading the old checkout, and takes an
        # installed version of the package, or stops, when the sources are missing
        with tempfile.TemporaryDirectory(prefix=".fetch-", dir=self._build_dir) as tmp:
            clone = Path(tmp) / "new"
            head = _clone(pkg, clone)
            if not _is_clean_checkout(dest, head):
                if dest.exists():
                    dest.rename(Path(tmp) / "old")
                clone.rename(dest)
        self._lg.info(
            "package fetched", extra={"package": pkg.name, "ref": pkg.ref, "commit": head[:7]}
        )
        return dest


def _clone(pkg: Package, dest: Path) -> str:
    """Check `pkg` out at its ref into `dest`, without the history; return the commit."""
    # Not `git clone --branch`: that takes a tag or a branch, but not a commit
    _git("init", "--quiet", str(dest))
    _git("-C", str(dest), "fetch", "--quiet", "--depth", "1", "--", pkg.repo, pkg.ref)
    _git("-C", str(dest), "-c", "advice.detachedHead=false", "checkout", "--quiet", "FETCH_HEAD")
    return checked_out(dest)[0]


def checked_out(checkout: Path) -> tuple[str, str]:
    """The commit a checkout is at, and that commit's date as YYYY-MM-DD."""
    # log.showSignature in the user's git config would print a signature check first
    log = ("log", "-1", "--no-show-signature", "--format=%H %cs")
    commit, date = _git("-C", str(checkout), *log).split()
    return commit, date


def _is_clean_checkout(path: Path, commit: str) -> bool:
    """Whether `path` is a git checkout of `commit` with nothing changed in it."""
    if not (path / ".git").is_dir():
        return False
    try:
        head = _git("-C", str(path), "rev-parse", "HEAD")
        return head == commit and not _git("-C", str(path), "status", "--porcelain")
    except FetchError:  # damaged: git cannot read it
        return False


def _git(*args: str) -> str:
    """Run git and return its stripped stdout; raise FetchError with stderr when it fails."""
    result = subprocess.run(["git", *args], capture_output=True, text=True, check=False)
    if result.returncode != 0:
        detail = result.stderr.strip() or f"git exited with {result.returncode}"
        raise FetchError(detail)
    return result.stdout.strip()


def fetch_nav(lg: Logger, nav: NavConfig) -> str:
    """Download the main site's nav partial and return its markup."""
    return fetch_text(lg, nav.url, nav.timeout_s)


def fetch_text(lg: Logger, url: str, timeout_s: float) -> str:
    """Download a text file from the main site (or a file:// URL) and return it."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout_s) as response:  # noqa: S310
            # HTTP responses carry a status; file:// responses (local previews) have None.
            status = response.status
            body: bytes = response.read()
    # A body cut off mid-transfer raises IncompleteRead, an HTTPException, not an OSError
    except (OSError, http.client.HTTPException) as e:
        raise FetchError(f"download from {url} failed: {e}") from e
    if status is not None and status != 200:
        raise FetchError(f"download from {url} returned HTTP {status}")
    try:
        text = body.decode("utf-8")
    except UnicodeDecodeError as e:
        raise FetchError(f"{url} is not valid UTF-8: {e}") from e
    lg.info("fetched", extra={"url": url, "bytes": len(body)})
    return text
