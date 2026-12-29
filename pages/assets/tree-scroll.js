// The tree never moves under the reader's pointer: whatever they click in it, a page, a section's
// title or its arrow, that row stays exactly where it was on screen.
//
// Three things would move it:
//   - A section closes near the end of the tree. The tree gets too short for the position it is
//     scrolled to, and the browser pulls it down. So the tree gets empty room below it
//     (--lw-tree-room, extra.css): only what the position needs. Scrolling up uses the room up,
//     and scrolling down again does not bring it back.
//   - Another page opens (instant navigation). Its tree comes in scrolled to the top, and the theme
//     then centers the active item. Instead, the new tree is scrolled so the clicked row is as far
//     below the pane's top as it was, before the browser paints it (in a mutation callback), and
//     the theme's centering is dropped. Sections may have opened or closed above the row, so it is
//     the row's place that is kept, not the scroll offset. A click that loads the whole page
//     hands the place over in sessionStorage.
//   - The pane changes height: it is shorter where the footer shows. The position is put back in
//     the resize callback, also before the paint.
//
// A page reached any other way (a link in the text, the back button) gets the theme's centering.
// Load tree-open.js first: it opens the new tree's sections, which this measures.
(function () {
  var PANE = ".md-sidebar--primary .md-sidebar__scrollwrap";
  var ROOM = "--lw-tree-room";
  var KEY = "lw-tree-hold";
  var pane = null; // the tree's scroll pane in the page
  var top = 0; // its scroll position and height, as last seen
  var height = 0;
  var hold = load(); // {href, offset, height, link}: the clicked row, until its page is there
  var kept = null; // the pane the reader has used: the theme must not scroll it
  var flips = 0; // sections opened or closed, to tell the latest one's animation
  var moving = false; // while that animation runs

  // The row a full page load was clicked in, when this is the page it opened.
  function load() {
    try {
      var saved = JSON.parse(sessionStorage.getItem(KEY) || "null");
      sessionStorage.removeItem(KEY);
      return saved && saved.href === location.href ? saved : null;
    } catch (e) {
      return null;
    }
  }

  function offset(link) {
    return link.getBoundingClientRect().top - pane.getBoundingClientRect().top;
  }

  function room() {
    return parseFloat(pane.firstElementChild.style.getPropertyValue(ROOM)) || 0;
  }

  function setRoom(px) {
    pane.firstElementChild.style.setProperty(ROOM, px + "px");
  }

  // Give the tree the room that scroll position `at` needs, no more. Not while a section closes:
  // the tree is still getting shorter.
  function fit(at) {
    if (moving) return;
    var tree = pane.firstElementChild.offsetHeight - room();
    setRoom(Math.max(0, Math.ceil(at + pane.clientHeight - tree)));
  }

  function put(at) {
    top = Math.max(0, at);
    height = pane.clientHeight;
    fit(top);
    pane.scrollTop = top;
  }

  // The pane scrolled, or it or the tree changed size.
  function look() {
    if (pane.clientHeight !== height) {
      put(top);
    } else {
      top = pane.scrollTop;
      if (room()) fit(top);
    }
    // While its page loads, the clicked row can still move: the reader scrolls, closes a section
    if (hold && hold.link && hold.link.isConnected) hold.offset = offset(hold.link);
  }

  var sizes = new ResizeObserver(look);

  // A new page's tree: put the clicked row where it was.
  function check() {
    var found = document.querySelector(PANE);
    if (!found || found === pane) return;
    pane = found;
    top = pane.scrollTop;
    height = pane.clientHeight;
    flips++;
    moving = false;
    var link = hold && Array.from(pane.querySelectorAll("a.md-nav__link[href]")).find(function (a) {
      return a.href === hold.href;
    });
    if (link) {
      kept = pane;
      // The pane scrolls only once the theme has sized it, a frame later: until then, the old size
      if (!pane.style.height && hold.height) pane.style.height = hold.height;
      put(pane.scrollTop + offset(link) - hold.offset);
      hold.link = link;
      if (link.classList.contains("md-nav__link--active")) hold = null;
    }
    sizes.disconnect();
    sizes.observe(pane);
    sizes.observe(pane.firstElementChild);
  }

  document.addEventListener("click", function (e) {
    if (!pane || !e.target.closest) return;
    var inside = pane.contains(e.target);
    if (inside) kept = pane;
    // Only another link replaces a hold: after a click on an arrow, the page asked for still comes.
    // With a modifier key the link opens in another tab or window.
    var link = e.target.closest("a[href]");
    if (!link || e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    // The page in the address brings no new tree, or its tree is on the way and has its hold
    if (inside && link.href.split("#")[0] === location.href.split("#")[0]) return;
    hold = inside
      ? { href: link.href, offset: offset(link), height: pane.style.height, link: link }
      : null;
  }, true);

  // Back or forward: another page comes than the one clicked.
  window.addEventListener("popstate", function () { hold = null; });

  // A section opens or closes. Closing: a window's height of room, enough for any position, before
  // anything measures the shorter tree (hence the capture phase); what the position needs once the
  // animation is over.
  document.addEventListener("change", function (e) {
    if (!pane || !pane.contains(e.target) || !e.target.matches(".md-nav__toggle")) return;
    var flip = ++flips;
    moving = true;
    if (!e.target.checked) setRoom(window.innerHeight);
    var section = e.target.parentElement.querySelector(":scope > .md-nav");
    var running = section ? section.getAnimations() : [];
    Promise.allSettled(running.map(function (a) { return a.finished; })).then(function () {
      if (flip !== flips) return;
      moving = false;
      look();
      fit(top);
    });
  }, true);

  // Scroll events do not bubble: caught on the way down.
  document.addEventListener("scroll", function (e) {
    if (pane && e.target === pane) look();
  }, { capture: true, passive: true });

  window.addEventListener("pagehide", function () {
    if (!hold) return;
    try {
      sessionStorage.setItem(KEY, JSON.stringify({ href: hold.href, offset: hold.offset }));
    } catch (e) {
      // Without storage the theme centers the active item.
    }
  });

  var nativeScrollTo = Element.prototype.scrollTo;
  Element.prototype.scrollTo = function () {
    if (this === kept) return;
    nativeScrollTo.apply(this, arguments);
    if (this !== pane) return;
    // The theme has just sized the pane too: this is the position to keep, not the one before
    top = pane.scrollTop;
    height = pane.clientHeight;
  };

  check();
  new MutationObserver(check).observe(document.documentElement, { childList: true, subtree: true });
})();
