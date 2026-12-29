// The search dialog in the main site's colors (extra.css). The theme (zensical 0.1.2) renders it in
// a shadow root that the page's stylesheets do not reach, with grays of its own, so the rules are
// added inside; the brand tokens do reach it. The one-letter classes are that version's: re-check
// them when upgrading zensical. The dialog's host element is created once, before the dialog in
// it, and stays across page changes.
(function () {
  var CSS = [
    // Behind the dialog: the page shows through as it does through the main site's nav
    ".l { background: color-mix(in srgb, var(--bg) 85%, transparent); }",
    ".e, .t { background: var(--bg); border-color: var(--edge-raised); box-shadow: none; }",
    ".w { border-color: var(--edge-raised); }",
    ".a svg { stroke: var(--text-muted); opacity: 1; }",
    ".a::before, .o::before { background: var(--bg-raised); }",
    ".s input, .j, .h, .p { color: var(--text); }",
    ".s input::placeholder, .f, .n, .X { color: var(--text-muted); opacity: 1; }",
    ".x code, .p code { background: none; }",
    // The matched words, underlined: on a raised row the blue has less contrast
    ".o:is(.B, :hover) mark { color: var(--text); }",
    ".y { color: #f4f4f5; }",
  ].join("\n");

  function add() {
    var host = Array.from(document.body.children).find(function (el) { return el.shadowRoot; });
    if (!host) return false;
    var style = document.createElement("style");
    style.textContent = CSS;
    host.shadowRoot.appendChild(style);
    return true;
  }

  if (add()) return;
  var observer = new MutationObserver(function () {
    if (add()) observer.disconnect();
  });
  observer.observe(document.body, { childList: true });
})();
