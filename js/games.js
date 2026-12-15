// Category tabs for the games list. Without JavaScript every game stays visible and the tabs are jump links.
(function () {
  var tabs = [].slice.call(document.querySelectorAll(".tab"));
  var categories = [].slice.call(document.querySelectorAll(".category"));
  var note = document.getElementById("tab-note");
  var NOTES = {
    ios: "Apple is reviewing these games now. They will be on the App Store once they are approved.",
    soon: "These games are being tested by players before they come to Google Play."
  };

  function show(id) {
    tabs.forEach(function (t) {
      if (t.dataset.tab === id) t.setAttribute("aria-current", "true");
      else t.removeAttribute("aria-current");
    });
    categories.forEach(function (c) {
      var wholeCategory = id === "all" || c.id === id;
      var any = false;
      [].forEach.call(c.querySelectorAll(".card"), function (card) {
        var on = wholeCategory || card.dataset.groups.split(" ").indexOf(id) >= 0;
        card.hidden = !on;
        any = any || on;
      });
      c.hidden = !any;
    });
    note.textContent = NOTES[id] || "";
  }

  function isTab(id) {
    return tabs.some(function (t) { return t.dataset.tab === id; });
  }

  // Shared links: #kids or #ios opens that tab; a link to one game (#ink-heroes) shows everything.
  function fromHash(scroll) {
    var id = location.hash.slice(1);
    if (isTab(id)) {
      show(id);
      if (scroll) document.getElementById("games").scrollIntoView();
    } else {
      var el = id && document.getElementById(id);
      if (el && el.hidden || el && el.closest("[hidden]")) { show("all"); el.scrollIntoView(); }
    }
  }

  tabs.forEach(function (t) {
    t.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      show(t.dataset.tab);
      history.replaceState(null, "", "#" + (t.dataset.tab === "all" ? "games" : t.dataset.tab));
    });
  });
  window.addEventListener("hashchange", function () { fromHash(true); });
  fromHash(true);
})();
