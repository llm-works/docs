# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Copyright 2026 The llm-works-docs Authors

"""The built site in a browser: pages load without script errors, with header, tree and search,
and the tree stays in place under the reader's clicks.

Runs against site/ from `make build`; skipped without it or without Playwright, which the e2e extra
installs (`python -m playwright install chromium` gets the browser).
"""

import re
import threading
from collections.abc import Iterator
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

pytest.importorskip("pytest_playwright")

from playwright.sync_api import Locator, Page, expect  # noqa: E402

SITE = Path(__file__).resolve().parents[2] / "site"
# The tree's scroll pane; in a section's item, its row (title and arrow) and its open/closed state
TREE = ".md-sidebar--primary .md-sidebar__scrollwrap"
ROW = ":scope > .md-nav__container"
TOGGLE = ":scope > .md-nav__toggle"


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        """No request log on stderr."""


@pytest.fixture(scope="module")
def site_url() -> Iterator[str]:
    """site/ served on a free local port for the module's tests."""
    if not (SITE / "index.html").is_file():
        pytest.skip("site/ is not built; run `make build`")
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(_QuietHandler, directory=str(SITE)))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    thread.join()


@pytest.mark.parametrize("path", ["", "appinfra/"])
def test_page_loads_with_header_tree_and_search(page: Page, site_url: str, path: str) -> None:
    """The home page and a package page render the shell without a script error."""
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(f"{site_url}/{path}")
    expect(page.locator("nav.site-nav")).to_be_visible()
    expect(page.locator("nav.md-nav--primary")).to_be_attached()
    expect(page.locator(".md-search")).to_be_attached()
    assert errors == []


def test_package_versions_are_shown_and_linked(page: Page, site_url: str) -> None:
    """A page inside a package names its version; on a home card, the version is a link of its
    own, above the card's."""
    page.goto(f"{site_url}/appinfra/reference/cas/")
    on_github = re.compile("^https://github.com/llm-works/appinfra/")
    expect(page.locator(".lw-page-version a")).to_have_attribute("href", on_github)
    page.goto(site_url)
    version = page.locator(".grid.cards a.lw-version").last
    expect(version).to_have_attribute("href", on_github)
    version.click(trial=True)  # fails when something else would get the click


def _open(page: Page, site_url: str, path: str) -> None:
    """Open a page of the site, ready for its links to open pages in place (instant navigation)."""
    # The theme does that only for addresses the sitemap lists
    sitemap = (SITE / "sitemap.xml").read_text(encoding="utf-8")
    sitemap = re.sub(r"<loc>https?://[^/]+", f"<loc>{site_url}", sitemap)
    page.route("**/sitemap.xml", lambda route: route.fulfill(body=sitemap))
    with page.expect_response("**/sitemap.xml"):
        page.goto(f"{site_url}/{path}")


def _row_y(section: Locator) -> float:
    """Where a tree section's row is on screen, once the tree is sized and nothing in it moves."""
    section.page.wait_for_function(f"document.querySelector('{TREE}').style.height")
    section.page.wait_for_function(
        """(tree) => document.querySelector(tree).getAnimations({ subtree: true })
            .every((animation) => animation.playState !== "running")""",
        arg=TREE,
    )
    # tree-scroll.js settles the position once the animation is over
    section.evaluate(
        "() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))"
    )
    box = section.locator(ROW).bounding_box()
    assert box is not None
    return box["y"]


def test_tree_stays_in_place_and_only_the_arrow_closes_a_section(page: Page, site_url: str) -> None:
    """A clicked row does not move on screen, and a click on a section's title leaves it open."""
    # The sections around the current page, outermost first: Packages, appinfra, API reference
    sections = page.locator(f"{TREE} li.md-nav__item--nested:has(a.md-nav__link--active)")
    _open(page, site_url, "appinfra/reference/cas/")

    # The arrow closes the section, near the end of the tree: the tree gets shorter below the row
    y = _row_y(sections.last)
    sections.last.locator(f"{ROW} > label").click()
    expect(sections.last.locator(TOGGLE)).not_to_be_checked()
    assert _row_y(sections.last) == pytest.approx(y, abs=1)

    # The title of a closed section, then of an open one: each opens its page
    for section, title in ((sections.last, "API reference"), (sections.nth(1), "appinfra")):
        section.locator(ROW).scroll_into_view_if_needed()
        y = _row_y(section)
        section.locator(f"{ROW} > a").click()
        expect(sections.last.locator(f"{ROW} > a.md-nav__link--active")).to_have_text(title)
        expect(sections.last.locator(TOGGLE)).to_be_checked()
        assert _row_y(sections.last) == pytest.approx(y, abs=1)

    # The title of the page already open
    sections.last.locator(f"{ROW} > a").click()
    expect(sections.last.locator(TOGGLE)).to_be_checked()


def test_back_shows_the_current_page_in_the_tree(page: Page, site_url: str) -> None:
    """Back brings the page's row into view, also after a click on the row of the page left."""
    current = page.locator(f"{TREE} a.md-nav__link--active")
    _open(page, site_url, "appinfra/api/errors/")
    page.locator(".md-path").get_by_role("link", name="Packages").click()
    expect(current).to_have_text("Packages")
    current.click()
    page.go_back()
    expect(current).to_have_text("Exceptions")
    expect(current).to_be_in_viewport()


def test_previous_and_next_open_the_neighbours_in_the_tree(page: Page, site_url: str) -> None:
    """The links at the end of a page lead through the pages in the tree's order."""
    pager = page.get_by_role("navigation", name="Previous and next page")
    _open(page, site_url, "how-to/connect-a-model/")
    pager.get_by_role("link", name="Next").click()
    expect(page).to_have_url(f"{site_url}/how-to/typed-llm-calls/")
    pager.get_by_role("link", name="Previous").click()
    expect(page).to_have_url(f"{site_url}/how-to/connect-a-model/")


def test_previous_and_next_sit_right_above_the_footer(page: Page, site_url: str) -> None:
    """The space below the links is the same on a page that scrolls and on a short one."""
    page.goto(f"{site_url}/how-to/connect-a-model/")
    gaps = []
    for height in (400, 3000):  # in the taller window, the page is short
        page.set_viewport_size({"width": 1280, "height": height})
        links = page.locator(".lw-pager").bounding_box()
        footer = page.locator(".lw-footer").bounding_box()
        assert links is not None and footer is not None
        gaps.append(footer["y"] - links["y"] - links["height"])
    assert gaps[1] == pytest.approx(gaps[0], abs=1)


def test_reset_in_the_address_shows_the_tree_as_on_a_first_visit(page: Page, site_url: str) -> None:
    """?reset closes the sections opened earlier in the tab, and is dropped from the address."""
    open_sections = page.locator(f"{TREE} .md-nav__toggle:checked")
    page.goto(f"{site_url}/appinfra/")
    page.goto(f"{site_url}/")
    expect(open_sections).not_to_have_count(0)
    page.goto(f"{site_url}/?reset")
    expect(open_sections).to_have_count(0)
    expect(page).to_have_url(f"{site_url}/")
