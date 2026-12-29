# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""The version the site shows for each package: the one its docs are built from."""

import re
from dataclasses import dataclass
from html import escape

from .config import Package
from .links import repo_address

_RELEASE = re.compile(r"v\d+\.\d+\.\d+")


@dataclass(frozen=True)
class ShownVersion:
    """A package's version, as pages and templates read it: versions["<name>"] in extra."""

    # HTML: a release links to its changelog, anything else to the commits it holds
    link: str
    # The release's date, or that it is none and which commit the docs come from
    released: str
    is_release: bool


def shown_version(pkg: Package, commit: str, date: str) -> ShownVersion:
    """What the site shows for `pkg`, built from `commit` of `date`."""
    is_release = _RELEASE.fullmatch(pkg.ref) is not None
    if is_release:
        path, target = f"blob/{pkg.ref}/CHANGELOG.md", "changelog"
    else:
        path, target = f"commits/{commit}", "commits"
    label = escape(commit[:7] if pkg.ref == commit else pkg.ref)
    address = repo_address(pkg.repo)
    link = f'<span class="lw-version">{label}</span>'
    if address:
        aria = f"{pkg.name} {label}, {target} on GitHub"
        link = f'<a class="lw-version" href="{address}/{path}" aria-label="{aria}">{label}</a>'
    released = date if is_release else f"not released ({commit[:7]})"
    return ShownVersion(link=link, released=released, is_release=is_release)
