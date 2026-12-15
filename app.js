/* Mama Bump Diaries - product list renderer.
   Reads products.txt and draws the cards. No dependencies. */
(function () {
  "use strict";

  var TAG = "mezzoo-20";           /* Amazon US associate tag */
  var DATA = "products.txt";

  var S = '<svg viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">';
  var E = '</svg>';

  var ICONS = {
    pillow: S + '<path d="M32 12a14.5 14.5 0 1 0 0 24"/><path d="M32 18a8.5 8.5 0 1 0 0 12"/>' + E,
    body: S + '<path d="M12 34c0-10 5-16 12-16s12 6 12 16"/><path d="M11 34h26"/><path d="M24 18v-6"/><circle cx="24" cy="9" r="2.2"/>' + E,
    jar: S + '<path d="M13 17h22v15a5 5 0 0 1-5 5H18a5 5 0 0 1-5-5z"/><path d="M11 12h26v5H11z"/><path d="M20 26h8"/>' + E,
    speaker: S + '<path d="M15 34V25a9 9 0 0 1 18 0v9z"/><circle cx="24" cy="26" r="3.4"/><path d="M11 34h26"/>' + E,
    swaddle: S + '<path d="M18 40c-1.5-9 1.5-15 6-15s7.5 6 6 15z"/><circle cx="24" cy="16" r="4.6"/><path d="M20 40h8"/>' + E,
    pump: S + '<path d="M20 20h8v13a4 4 0 0 1-8 0z"/><path d="M16 20c0-3.2 3.6-5.2 8-5.2s8 2 8 5.2"/><path d="M20 30h8"/>' + E,
    bottle: S + '<path d="M19 21h10v14a4 4 0 0 1-4 4h-2a4 4 0 0 1-4-4z"/><path d="M22 21v-5a2 2 0 0 1 4 0v5"/><path d="M19 26h10"/>' + E,
    cream: S + '<path d="M19 17h10v19a4 4 0 0 1-4 4 4 4 0 0 1-4-4z"/><path d="M21 17v-5h6v5"/><path d="M22 27h4"/>' + E,
    peri: S + '<path d="M20 40V26h8v14z"/><path d="M24 26l6-9"/><path d="M29.5 15.5l1.5-2.5"/><path d="M18 34h12"/>' + E,
    underwear: S + '<path d="M16 14h16v11c0 7-3.5 11-8 11s-8-4-8-11z"/><path d="M16 19h16"/>' + E,
    backpack: S + '<path d="M18 20h12a4 4 0 0 1 4 4v12a4 4 0 0 1-4 4H18a4 4 0 0 1-4-4V24a4 4 0 0 1 4-4z"/><path d="M21 20v-3a3 3 0 0 1 6 0v3"/><path d="M19 30h10"/>' + E,
    caddy: S + '<path d="M14 22h20l-2 14H16z"/><path d="M18 22v-3a6 6 0 0 1 12 0v3"/><path d="M24 22v14"/>' + E,
    gown: S + '<path d="M18 14h12l6 8-5 4v16H17V26l-5-4z"/><path d="M18 14c2 4 10 4 12 0"/>' + E,
    bra: S + '<path d="M12 20c0-3 3-5 7-5h10c4 0 7 2 7 5 0 8-5 14-12 14s-12-6-12-14z"/><path d="M12 21h24"/><path d="M24 20v6"/>' + E,
    bag: S + '<path d="M14 18h20v18a4 4 0 0 1-4 4H18a4 4 0 0 1-4-4z"/><path d="M19 18v-3a5 5 0 0 1 10 0v3"/><path d="M20 27h8"/>' + E,
    drop: S + '<path d="M24 12c6 8 10 13 10 18a10 10 0 0 1-20 0c0-5 4-10 10-18z"/><path d="M20 32c1 2 3 3 5 3"/>' + E,
    meter: S + '<rect x="14" y="12" width="20" height="26" rx="4"/><path d="M19 20h10v6h-10z"/><path d="M20 31h8"/>' + E,
    generic: S + '<path d="M24 39V14"/><path d="M24 23c-6 0-9.5-4-9.5-8.5 6 0 9.5 4 9.5 8.5z"/><path d="M24 31c6 0 9.5-4 9.5-8.5-6 0-9.5 4-9.5 8.5z"/>' + E
  };

  function esc(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function parse(text) {
    var out = [];
    text.split(/\r?\n/).forEach(function (line) {
      var t = line.trim();
      if (!t || t.charAt(0) === "#") return;
      var p = t.split("|").map(function (s) { return s.trim(); });
      if (p.length < 4 || !p[1] || !p[2]) return;
      var flags = (p[5] || "").split(",");
      var top = false, image = "", alt = "", note = "";
      flags.forEach(function (f) {
        f = f.trim();
        if (!f) return;
        var low = f.toLowerCase();
        if (low === "top") top = true;
        if (low.indexOf("image:") === 0) image = f.slice(6).trim();
        if (low.indexOf("alt:") === 0) alt = f.slice(4).trim();
        if (low.indexOf("note:") === 0) note = f.slice(5).trim();
      });
      out.push({
        cat: (p[0] || "").toLowerCase(),
        asin: p[1],
        name: p[2],
        why: p[3] || "",
        icon: (p[4] || "").toLowerCase(),
        image: image,
        alt: alt,
        note: note,
        top: top
      });
    });
    return out;
  }

  var CATS = { pregnancy: "Pregnancy", sleep: "Sleep", feeding: "Feeding", recovery: "Recovery", onthego: "On the go" };

  function card(p, i, showCat) {
    var url = "https://www.amazon.com/dp/" + encodeURIComponent(p.asin) + "?tag=" + TAG;
    var fallback = ICONS[p.icon] || ICONS.generic;
    /* A product photo stays inside the link to its product page, unaltered and hotlinked
       from Amazon's own server, which is what Amazon's rules require. If it fails to load,
       the drawing underneath shows instead. */
    var art = p.image
      ? '<a class="pick-art-link" href="' + url + '" target="_blank" rel="nofollow sponsored noopener" tabindex="-1">' +
        '<img src="' + esc(p.image) + '" alt="' + esc(p.alt || p.name) + '" loading="lazy" decoding="async" onerror="this.remove()">' +
        '</a>'
      : "";
    var n = (i + 1 < 10 ? "0" : "") + (i + 1);
    var tag = (showCat && CATS[p.cat]) ? '<span class="pick-tag">' + CATS[p.cat] + '</span>' : "";
    return '<li class="pick">' +
      '<div class="pick-art">' + fallback + art + '</div>' +
      '<div class="pick-body">' +
        '<p class="pick-num">' + n + tag + '</p>' +
        '<h3 class="pick-name">' + esc(p.name) + '</h3>' +
        '<p class="pick-why">' + esc(p.note || p.why) + '</p>' +
        '<a class="pick-link" href="' + url +
          '" target="_blank" rel="nofollow sponsored noopener">See it on Amazon' +
          '<span class="arrow" aria-hidden="true">&nbsp;&#8599;</span>' +
          '<span class="sr"> (opens in a new tab)</span></a>' +
      '</div></li>';
  }

  function draw(products) {
    var slots = document.querySelectorAll("[data-products]");
    Array.prototype.forEach.call(slots, function (slot) {
      var cat = slot.getAttribute("data-cat");
      var limit = parseInt(slot.getAttribute("data-limit") || "0", 10);
      var list = products.filter(function (p) {
        if (slot.getAttribute("data-top") === "yes") return p.top;
        return cat ? p.cat === cat : true;
      });
      if (limit > 0) list = list.slice(0, limit);
      var countTargets = document.querySelectorAll("[data-rendered-count-for]");
      Array.prototype.forEach.call(countTargets, function (el) {
        if (el.getAttribute("data-rendered-count-for") !== slot.id) return;
        var count = list.length;
        var key = count === 0 ? "data-count-zero" : (count === 1 ? "data-count-singular" : "data-count-plural");
        var phrase = el.getAttribute(key);
        if (!phrase) return;
        el.textContent = phrase.replace(/\{count\}/g, String(count));
      });
      if (!list.length) {
        slot.innerHTML = '<li class="pick"><div class="pick-body"><p class="pick-why">' +
          "Nothing here yet. Check back soon." + "</p></div></li>";
        return;
      }
      slot.innerHTML = list.map(function (p, i) {
        return card(p, i, slot.getAttribute("data-top") === "yes");
      }).join("");
      slot.hidden = false;
    });
    var counters = document.querySelectorAll("[data-count]");
    Array.prototype.forEach.call(counters, function (el) {
      var cat = el.getAttribute("data-count");
      var n = products.filter(function (p) { return p.cat === cat; }).length;
      el.textContent = n + (n === 1 ? " pick" : " picks");
    });
  }

  function fail() {
    var slots = document.querySelectorAll("[data-products]");
    Array.prototype.forEach.call(slots, function (slot) {
      slot.innerHTML = '<li class="pick"><div class="pick-body"><p class="pick-why">' +
        "The list did not load. Refresh the page, or come back in a minute." + "</p></div></li>";
      slot.hidden = false;
    });
  }

  fetch(DATA, { cache: "no-store" })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.text(); })
    .then(function (t) { draw(parse(t)); })
    .catch(fail);
})();
