// Tree sections stay open until the reader closes them. Each page comes with its own tree, in
// which only the path to that page is open, so opening one section and then moving to another
// page closed every other section. Remember the open sections for the tab, by their toggle's id
// (the same on every page, since every page has the same tree), and reopen them in each new
// page's tree.
//
// The sections a page opens, because it lies inside them or is their own page, count as opened too.
//
// The new tree is reopened in a mutation callback, before the browser paints it. The theme may
// already have computed its styles by then (with those sections closed), so reopening would play
// the open animation: the reopened sections get .lw-tree-restore, which turns transitions off,
// until two frames later. This must run before tree-scroll.js, which measures the new tree to keep
// the clicked item in place: load it first.
(function () {
  var KEY = "lw-tree-open";
  var TOGGLE = ".md-nav--primary .md-nav__toggle[id]";
  var open = load();
  var tree = null;

  function load() {
    try {
      return new Set(JSON.parse(sessionStorage.getItem(KEY) || "[]"));
    } catch (e) {
      return new Set();
    }
  }

  function save() {
    try {
      sessionStorage.setItem(KEY, JSON.stringify(Array.from(open)));
    } catch (e) {
      // Without storage the sections stay open while the tab does not reload.
    }
  }

  // Reopen the remembered sections in a new tree; remember the sections it opened itself.
  function sync(nav) {
    var changed = [];
    nav.querySelectorAll(".md-nav__toggle[id]").forEach(function (toggle) {
      if (!toggle.checked && open.has(toggle.id)) {
        toggle.parentElement.classList.add("lw-tree-restore");
        changed.push(toggle.parentElement);
        toggle.checked = true;
      }
      if (toggle.checked) open.add(toggle.id);
    });
    save();
    if (changed.length) {
      requestAnimationFrame(function () {
        requestAnimationFrame(function () {
          changed.forEach(function (item) { item.classList.remove("lw-tree-restore"); });
        });
      });
    }
  }

  function check() {
    var nav = document.querySelector(".md-nav--primary");
    if (nav && nav !== tree) {
      tree = nav;
      sync(nav);
    }
  }

  document.addEventListener("change", function (e) {
    var toggle = e.target;
    if (!toggle.matches || !toggle.matches(TOGGLE)) return;
    if (toggle.checked) open.add(toggle.id);
    else open.delete(toggle.id);
    save();
  });

  check();
  new MutationObserver(check).observe(document.documentElement, { childList: true, subtree: true });
})();
