/* ==========================================================
   main.js — shared behaviour for every page
   - language detection, switching and persistence (FR-08, FR-09)
   - mobile menu (NFR-01), active nav link (NFR-02)
   - reveal-on-scroll animation (respects reduced motion)
   Texts are always written with textContent / setAttribute,
   never with innerHTML (NFR-05).
   ========================================================== */
(function () {
  "use strict";

  var SUPPORTED = ["kk", "ru", "en"];
  var DEFAULT_LANG = "en";
  var STORAGE_KEY = "lang";
  var dict = window.TRANSLATIONS || {};

  document.documentElement.classList.add("js");

  /* ---------- storage helpers (localStorage may be blocked) ---------- */
  function readStored() {
    try { return window.localStorage.getItem(STORAGE_KEY); } catch (e) { return null; }
  }
  function writeStored(lang) {
    try { window.localStorage.setItem(STORAGE_KEY, lang); } catch (e) { /* ignore */ }
  }

  function isSupported(lang) { return SUPPORTED.indexOf(lang) !== -1; }

  /* ---------- language resolution: ?lang= -> storage -> browser -> en ---------- */
  function resolveLanguage() {
    var fromUrl = new URLSearchParams(window.location.search).get("lang");
    if (fromUrl && isSupported(fromUrl)) { return fromUrl; }

    var stored = readStored();
    if (stored && isSupported(stored)) { return stored; }

    var langs = navigator.languages || [navigator.language || ""];
    for (var i = 0; i < langs.length; i++) {
      var code = String(langs[i]).slice(0, 2).toLowerCase();
      if (isSupported(code)) { return code; }
    }
    return DEFAULT_LANG;
  }

  /* Look up a key; fall back to English so a missing key never shows blank. */
  function t(lang, key) {
    var table = dict[lang] || {};
    if (Object.prototype.hasOwnProperty.call(table, key)) { return table[key]; }
    var fallback = dict[DEFAULT_LANG] || {};
    if (Object.prototype.hasOwnProperty.call(fallback, key)) { return fallback[key]; }
    return null;
  }

  function applyLanguage(lang) {
    var page = document.body.getAttribute("data-page") || "index";
    document.documentElement.lang = lang;

    var title = t(lang, "meta." + page + ".title");
    if (title) { document.title = title; }
    var desc = t(lang, "meta." + page + ".desc");
    var metaDesc = document.querySelector('meta[name="description"]');
    if (desc && metaDesc) { metaDesc.setAttribute("content", desc); }

    // text nodes
    var nodes = document.querySelectorAll("[data-i18n]");
    for (var i = 0; i < nodes.length; i++) {
      var value = t(lang, nodes[i].getAttribute("data-i18n"));
      if (value !== null) { nodes[i].textContent = value; }
    }

    // attributes: data-i18n-attr="placeholder:key; aria-label:key2"
    var attrNodes = document.querySelectorAll("[data-i18n-attr]");
    for (var j = 0; j < attrNodes.length; j++) {
      var pairs = attrNodes[j].getAttribute("data-i18n-attr").split(";");
      for (var k = 0; k < pairs.length; k++) {
        var parts = pairs[k].split(":");
        if (parts.length !== 2) { continue; }
        var attrValue = t(lang, parts[1].trim());
        if (attrValue !== null) { attrNodes[j].setAttribute(parts[0].trim(), attrValue); }
      }
    }

    // language buttons
    var buttons = document.querySelectorAll(".lang-switch button");
    for (var b = 0; b < buttons.length; b++) {
      buttons[b].setAttribute("aria-pressed", buttons[b].getAttribute("data-lang") === lang ? "true" : "false");
    }

    // keep the language on internal links so shared URLs open in the same language
    var links = document.querySelectorAll("a[data-internal]");
    for (var l = 0; l < links.length; l++) {
      var raw = links[l].getAttribute("href");
      var hashIndex = raw.indexOf("#");
      var hash = hashIndex === -1 ? "" : raw.slice(hashIndex);
      var path = raw.split("#")[0].split("?")[0];
      links[l].setAttribute("href", path + "?lang=" + lang + hash);
    }

    document.dispatchEvent(new CustomEvent("languagechange", { detail: { lang: lang } }));
  }

  function setLanguage(lang) {
    if (!isSupported(lang)) { return; }
    writeStored(lang);
    var url = new URL(window.location.href);
    url.searchParams.set("lang", lang);
    window.history.replaceState(null, "", url.pathname + url.search + url.hash);
    applyLanguage(lang);
  }

  /* public API used by contact.js */
  window.Site = {
    t: function (key) { return t(document.documentElement.lang || DEFAULT_LANG, key); },
    setLanguage: setLanguage
  };

  /* ---------- active navigation link ---------- */
  function markActiveLink() {
    var page = document.body.getAttribute("data-page");
    var navLinks = document.querySelectorAll(".site-nav a[data-page-link]");
    for (var i = 0; i < navLinks.length; i++) {
      if (navLinks[i].getAttribute("data-page-link") === page) {
        navLinks[i].setAttribute("aria-current", "page");
      }
    }
  }

  /* ---------- mobile menu ---------- */
  function setupMenu() {
    var toggle = document.querySelector(".menu-toggle");
    var nav = document.getElementById("site-nav");
    if (!toggle || !nav) { return; }

    function close() {
      nav.classList.remove("open");
      toggle.setAttribute("aria-expanded", "false");
    }
    toggle.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { close(); toggle.focus(); }
    });
    window.matchMedia("(min-width: 1140px)").addEventListener("change", function (mq) {
      if (mq.matches) { close(); }
    });
  }

  /* ---------- reveal on scroll ---------- */
  function setupReveal() {
    var items = document.querySelectorAll(".reveal");
    var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce || !("IntersectionObserver" in window)) {
      for (var i = 0; i < items.length; i++) { items[i].classList.add("visible"); }
      return;
    }
    var observer = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    for (var j = 0; j < items.length; j++) { observer.observe(items[j]); }
  }

  /* ---------- wobbly letters: split headings into spans after every language change ---------- */
  function splitLetters() {
    var heads = document.querySelectorAll(".wiggle");
    for (var i = 0; i < heads.length; i++) {
      var h = heads[i];
      var text = h.textContent;
      h.setAttribute("aria-label", text);
      while (h.firstChild) { h.removeChild(h.firstChild); }
      var words = text.split(" ");
      var index = 0;
      for (var w = 0; w < words.length; w++) {
        if (w > 0) {
          var space = document.createElement("span");
          space.className = "sp";
          space.setAttribute("aria-hidden", "true");
          space.textContent = " ";
          h.appendChild(space);
        }
        var word = document.createElement("span");
        // short words stay on one line; very long words (e.g. Kazakh) may break on narrow phones
        word.className = Array.from(words[w]).length > 10 ? "word long" : "word";
        word.setAttribute("aria-hidden", "true");
        var chars = Array.from(words[w]);
        for (var c = 0; c < chars.length; c++) {
          var span = document.createElement("span");
          span.className = "ch";
          span.textContent = chars[c];
          span.style.setProperty("--i", String(index++));
          word.appendChild(span);
        }
        h.appendChild(word);
      }
    }
  }

  /* ---------- scroll progress bar ---------- */
  function setupProgress() {
    var bar = document.querySelector(".progress");
    if (!bar) { return; }
    var ticking = false;
    function update() {
      var max = document.documentElement.scrollHeight - window.innerHeight;
      bar.style.transform = "scaleX(" + (max > 0 ? Math.min(1, window.scrollY / max) : 0) + ")";
      ticking = false;
    }
    window.addEventListener("scroll", function () {
      if (!ticking) { ticking = true; window.requestAnimationFrame(update); }
    }, { passive: true });
    update();
  }

  /* ---------- cursor glow (mouse / trackpad only, never with reduced motion) ---------- */
  function setupCursor() {
    if (!window.matchMedia("(pointer: fine)").matches) { return; }
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) { return; }
    var dot = document.createElement("div");
    dot.className = "cursor-glow";
    dot.setAttribute("aria-hidden", "true");
    document.body.appendChild(dot);
    var x = -100, y = -100, cx = -100, cy = -100;
    document.addEventListener("pointermove", function (e) {
      x = e.clientX; y = e.clientY;
      var hot = e.target.closest && e.target.closest("a, button, .card, input, textarea");
      dot.classList.toggle("hot", !!hot);
    });
    (function loop() {
      cx += (x - cx) * 0.22;
      cy += (y - cy) * 0.22;
      dot.style.transform = "translate(" + cx + "px," + cy + "px)";
      window.requestAnimationFrame(loop);
    })();
  }

  /* ---------- footer year ---------- */
  function setYear() {
    var el = document.getElementById("year");
    if (el) { el.textContent = String(new Date().getFullYear()); }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var buttons = document.querySelectorAll(".lang-switch button");
    for (var i = 0; i < buttons.length; i++) {
      buttons[i].addEventListener("click", function (e) {
        setLanguage(e.currentTarget.getAttribute("data-lang"));
      });
    }
    markActiveLink();
    setupMenu();
    setYear();
    document.addEventListener("languagechange", splitLetters);
    applyLanguage(resolveLanguage());
    setupReveal();
    setupProgress();
    setupCursor();
  });
})();
