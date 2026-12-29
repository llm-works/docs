// Only a tree section's arrow closes it; the arrow opens it too, as the theme's does. A click on the
// rest of the row, its title, opens the section's page (every section has one) and never closes the
// section: the page's own tree comes with the section open. With that page already shown, no new
// tree comes, so a closed section is opened in place.
(function () {
  var ROW = ".md-nav--primary .md-nav__container";

  document.addEventListener("click", function (e) {
    // Clicks with a modifier key (new tab or window) or another button stay the browser's
    if (e.button !== 0 || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var row = e.target && e.target.closest ? e.target.closest(ROW) : null;
    if (!row) return;
    var link = row.querySelector(":scope > a.md-nav__link[href]");
    var toggle = row.parentElement.querySelector(":scope > .md-nav__toggle");
    // The arrow: its label flips the section, and nothing else happens
    if (!link || !toggle || e.target.closest("label")) return;
    if (!toggle.checked && link.href.split("#")[0] === location.href.split("#")[0]) {
      toggle.checked = true;
      toggle.dispatchEvent(new Event("change", { bubbles: true }));
    }
    // The row beside the title: the title's link opens the page
    if (e.target.closest("a") !== link) {
      e.preventDefault();
      e.stopPropagation();
      link.click();
    }
  }, true);
})();
