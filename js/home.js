// Home page: top-game switcher, type filter, game window with trailer and screenshots.
// Nothing is loaded from YouTube until someone presses play.
(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var GAMES = JSON.parse($("#games-data").textContent);
  var game = $("#game"), box = $("#box"), cur, slug, ix = 0;

  $$(".thumb").forEach(function (t) {
    t.onclick = function () {
      $$(".thumb").forEach(function (o) { o.setAttribute("aria-pressed", o === t); });
      $$(".slide").forEach(function (s) { s.hidden = s.dataset.i !== t.dataset.i; });
    };
  });

  function filter(f) {
    $$(".tab").forEach(function (o) { o.setAttribute("aria-pressed", o.dataset.f === f); });
    $$("section.type").forEach(function (s) {
      var any = false;
      $$(".card", s).forEach(function (c) {
        var on = f === "all" || f === s.dataset.type || (f === "soon" && c.dataset.soon === "1");
        c.hidden = !on;
        any = any || on;
      });
      s.hidden = !any;
    });
  }
  $$(".tab").forEach(function (t) { t.onclick = function () { filter(t.dataset.f); }; });

  function playTrailer() {
    var f = document.createElement("iframe");
    f.src = "https://www.youtube-nocookie.com/embed/" + cur.trailer + "?autoplay=1&rel=0";
    f.title = cur.name + " trailer";
    f.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
    f.allowFullscreen = true;
    f.referrerPolicy = "strict-origin-when-cross-origin";
    $("#vid").replaceChildren(f);
  }

  function openGame(s, autoplay) {
    cur = GAMES[slug = s];
    game.className = cur.kid ? "kid" : "";
    $("#gbody").innerHTML =
      '<div class="video" id="vid"><img src="img/key/' + s + '.webp" alt="">' +
      (cur.trailer ? '<button class="playbig" id="pb">▶ Play trailer</button>' : "") + "</div>" +
      '<div class="db"><div class="top"><div><h2 id="gname"></h2>' + cur.chips + "</div>" + cur.stores + '</div><p id="gd"></p>' +
      '<div class="shots">' + cur.shots.map(function (_, i) {
        return '<button data-n="' + i + '" aria-label="Enlarge screenshot ' + (i + 1) + '"><img src="img/shots/' + s + "-" + (i + 1) +
          '.webp" width="' + cur.size[0] + '" height="' + cur.size[1] + '" alt=""></button>';
      }).join("") + "</div>" +
      (cur.privacy ? '<a class="policy" href="privacy/' + s + '/">Privacy policy</a>' : "") + "</div>";
    $("#gname").textContent = cur.name;
    $("#gd").textContent = cur.desc;
    if (cur.trailer) $("#pb").onclick = playTrailer;
    $$(".shots button").forEach(function (b) {
      b.onclick = function () { ix = +b.dataset.n; showShot(); box.showModal(); };
    });
    if (!game.open) game.showModal();
    game.scrollTop = 0;
    history.replaceState(null, "", "#" + s);
    if (autoplay && cur.trailer) playTrailer();
  }

  function showShot() {
    var n = cur.shots.length;
    ix = (ix + n) % n;
    $("#big").src = "img/shots/" + slug + "-" + (ix + 1) + ".webp";
    $("#big").alt = cur.shots[ix];
    $("#cnt").textContent = (ix + 1) + " / " + n;
  }
  function step(d) { ix += d; showShot(); }
  $("#pv").onclick = function () { step(-1); };
  $("#nx").onclick = function () { step(1); };
  box.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") step(-1);
    if (e.key === "ArrowRight") step(1);
  });

  $$("[data-game]").forEach(function (b) { b.onclick = function () { openGame(b.dataset.game, b.dataset.play); }; });
  $$("[data-close]").forEach(function (b) { b.onclick = function () { b.closest("dialog").close(); }; });
  [game, box].forEach(function (d) { d.addEventListener("click", function (e) { if (e.target === d) d.close(); }); });
  game.addEventListener("close", function () {
    if (game.open) return; // another game was opened straight away
    $("#gbody").innerHTML = ""; // also stops the trailer
    history.replaceState(null, "", location.pathname + location.search);
  });

  // Shared links: #ink-heroes opens that game, #soon shows what is coming. #kids, #arcade and so on just jump there.
  function fromHash() {
    var id = location.hash.slice(1);
    if (Object.prototype.hasOwnProperty.call(GAMES, id)) openGame(id);
    else if (id === "soon") { filter("soon"); $("#older").scrollIntoView(); }
  }
  window.addEventListener("hashchange", fromHash);
  fromHash();
})();
