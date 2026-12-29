// ?reset in the address shows the tree as on a first visit: only the sections around the page are
// open, and no page is marked as the previous one. It forgets what the other tree scripts keep for
// the tab (their keys start with "lw-tree-"), so load it before them. The address loses the
// ?reset, so a reload does not reset again.
(function () {
  var url = new URL(location.href);
  if (!url.searchParams.has("reset")) return;
  try {
    Object.keys(sessionStorage).forEach(function (key) {
      if (key.startsWith("lw-tree-")) sessionStorage.removeItem(key);
    });
  } catch (e) {
    // Without storage there is nothing to forget.
  }
  url.searchParams.delete("reset");
  history.replaceState(history.state, "", url);
})();
