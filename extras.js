(function () {
  var $ = function (id) { return document.getElementById(id); };
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function jget(k, d) { try { return JSON.parse(get(k, "")) || d; } catch (e) { return d; } }

  /* ---------- Mavzular ---------- */
  var THEMES = [
    ["red", "Qizil", "#ff453a"], ["burgundy", "Black Burgundy", "#7a1230"], ["blue", "Ko'k", "#3f86ff"],
    ["purple", "Binafsha", "#9b5cff"], ["green", "Yashil", "#2fcf76"], ["gemini", "Gemini", "#8a7be8"]
  ];
  var css = document.createElement("style");
  css.textContent =
    ":root{--a1:#ff6e64;--a2:#ff2d55;--ag:255,45,85;--gt:25,6,12;--bgf:none;--ov:10,0,4,.34}" +
    "html[data-theme=burgundy]{--a1:#a3213f;--a2:#5a0d24;--ag:150,20,55;--gt:42,0,12;--bgf:brightness(.5) saturate(.8);--ov:6,0,2,.8}"+
    "html[data-theme=burgundy] .gorb{display:none}html[data-theme=burgundy] .gspark{opacity:.55}" +
    "html[data-theme=blue]{--a1:#5aa2ff;--a2:#2456e8;--ag:50,110,255;--gt:5,12,40;--bgf:hue-rotate(205deg);--ov:0,4,18,.35}" +
    "html[data-theme=purple]{--a1:#b883ff;--a2:#6d2bd9;--ag:130,70,230;--gt:18,6,38;--bgf:hue-rotate(268deg) saturate(1.1);--ov:8,0,18,.35}" +
    "html[data-theme=green]{--a1:#47e08c;--a2:#0f9d58;--ag:30,180,100;--gt:4,26,14;--bgf:hue-rotate(112deg);--ov:0,12,4,.35}" +
    "html[data-theme=gemini]{--a1:#5b8def;--a2:#c25b8d;--ag:120,100,220;--gt:12,10,40;--bgf:hue-rotate(218deg) saturate(1.1);--ov:4,2,24,.35}" +
    "#bg{filter:var(--bgf)}#bg::after,#bg.custom::after{background:rgba(var(--ov)) !important}" +
    ".card,.banner,#status,.langs button,.gnav,.adm-top,.xbox{background:linear-gradient(180deg,rgba(255,255,255,calc(var(--op) * .5)),rgba(255,255,255,calc(var(--op) * .1)) 45%),rgba(var(--gt),calc(var(--op) * .7)) !important}" +
    "button.primary,.langs button.active{background:linear-gradient(180deg,var(--a1),var(--a2)) !important;" +
    "box-shadow:inset 0 1.5px 0 rgba(255,255,255,.65),inset 0 -2px 6px rgba(0,0,0,.3),0 8px 22px rgba(var(--ag),.45) !important}" +
    "h1{padding-right:150px !important;font-size:1.12rem !important}.gtheme{right:62px}.gadm{right:112px !important}" +
    ".fav{margin-left:auto;font-style:normal;font-size:1.4rem;line-height:1;padding:6px 8px;opacity:.85}.fav.on{color:#ff4d6d;opacity:1}" +
    ".xbar{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px;align-items:center}" +
    ".xbar button{padding:7px 13px;font-size:.8rem}.xbar .chip{font-weight:500}" +
    ".xsheet{position:fixed;inset:0;z-index:85;background:rgba(0,0,0,.45);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}" +
    ".xbox{position:absolute;left:0;right:0;bottom:0;border-radius:30px 30px 0 0;padding:18px 16px 28px;" +
    "border:.5px solid rgba(255,255,255,.34);box-shadow:inset 0 1.5px 0 rgba(255,255,255,.55)}" +
    ".xbox h2{margin-bottom:12px}.xgrid{display:grid;grid-template-columns:1fr 1fr 1fr;gap:10px;margin-bottom:12px}" +
    ".xgrid button{padding:12px 6px;font-size:.78rem;display:flex;flex-direction:column;align-items:center;gap:6px}" +
    ".xgrid button.sel{border-color:#fff;box-shadow:0 0 0 2px rgba(255,255,255,.55)}" +
    ".xdot{width:26px;height:26px;border-radius:50%;border:2px solid rgba(255,255,255,.6)}" +
    ".xrow{display:grid;grid-template-columns:1fr 1fr;gap:10px}.xrow button{padding:12px 6px;font-size:.85rem}";
  document.head.appendChild(css);
  function applyTheme(t) { document.documentElement.setAttribute("data-theme", t); put("arco_theme", t); }
  applyTheme(get("arco_theme", "red"));

  /* ---------- Titrash va tovush ---------- */
  var haptic = get("arco_haptic", "1") === "1", sound = get("arco_sound", "0") === "1", ctx = null;
  function tick() {
    if (haptic) {
      try { Telegram.WebApp.HapticFeedback.impactOccurred("light"); }
      catch (e) { try { navigator.vibrate && navigator.vibrate(8); } catch (e2) {} }
    }
    if (sound) {
      try {
        ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
        var o = ctx.createOscillator(), g = ctx.createGain();
        o.type = "sine"; o.frequency.value = 1100; g.gain.value = .035;
        o.connect(g); g.connect(ctx.destination);
        o.start(); g.gain.exponentialRampToValueAtTime(.0001, ctx.currentTime + .06); o.stop(ctx.currentTime + .07);
      } catch (e) {}
    }
  }
  document.addEventListener("click", function (e) {
    if (e.target.closest && e.target.closest("button,.gnav a")) tick();
  }, true);

  /* ---------- Sozlamalar oynasi ---------- */
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  var sheet = null;
  function openSheet() {
    if (sheet) return;
    sheet = el("div", "xsheet");
    var box = el("div", "xbox");
    box.appendChild(el("h2", "", "🎨 Mavzu va sozlamalar"));
    var grid = el("div", "xgrid");
    THEMES.forEach(function (t) {
      var b = el("button", get("arco_theme", "red") === t[0] ? "sel" : "");
      b.type = "button";
      var d = el("span", "xdot"); d.style.background = t[2];
      b.appendChild(d); b.appendChild(document.createTextNode(t[1]));
      b.onclick = function () {
        applyTheme(t[0]);
        [].forEach.call(grid.children, function (c) { c.classList.remove("sel"); }); b.classList.add("sel");
      };
      grid.appendChild(b);
    });
    box.appendChild(grid);
    var row = el("div", "xrow");
    var hb = el("button", "", ""), sb = el("button", "", "");
    hb.type = sb.type = "button";
    function lab() { hb.textContent = "📳 Titrash: " + (haptic ? "yoqilgan" : "o'chiq"); sb.textContent = "🔊 Tovush: " + (sound ? "yoqilgan" : "o'chiq"); }
    lab();
    hb.onclick = function () { haptic = !haptic; put("arco_haptic", haptic ? "1" : "0"); lab(); };
    sb.onclick = function () { sound = !sound; put("arco_sound", sound ? "1" : "0"); lab(); };
    row.appendChild(hb); row.appendChild(sb);
    box.appendChild(row);
    sheet.appendChild(box);
    sheet.addEventListener("click", function (e) { if (e.target === sheet) { sheet.remove(); sheet = null; } });
    document.body.appendChild(sheet);
  }
  var tb = el("button", "gglass gtheme", "🎨");
  tb.type = "button"; tb.setAttribute("aria-label", "Theme");
  tb.addEventListener("click", openSheet);
  document.body.appendChild(tb);

  /* ---------- Qidiruv: tarix va sevimlilar ---------- */
  var form = $("searchForm"), results = $("results");
  if (!form || !results) return;
  var bar = el("div", "xbar");
  form.after(bar);
  var favMode = false;
  function favs() { return jget("arco_favs", []); }
  function key(t, a) { return (t + "|" + a).toLowerCase(); }
  function hist() { return jget("arco_hist", []); }
  function drawBar() {
    bar.textContent = "";
    var fb = el("button", "", "❤️ Sevimlilar (" + favs().length + ")");
    fb.type = "button";
    fb.onclick = function () { favMode = !favMode; if (favMode) showFavs(); else results.textContent = ""; };
    bar.appendChild(fb);
    hist().forEach(function (term) {
      var c = el("button", "chip", "🕘 " + term);
      c.type = "button";
      c.onclick = function () { favMode = false; $("query").value = term; form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit", { cancelable: true })); };
      bar.appendChild(c);
    });
    if (hist().length) {
      var x = el("button", "chip", "✕");
      x.type = "button"; x.setAttribute("aria-label", "Clear");
      x.onclick = function () { put("arco_hist", "[]"); drawBar(); };
      bar.appendChild(x);
    }
  }
  form.addEventListener("submit", function () {
    var term = $("query").value.trim().slice(0, 40);
    favMode = false;
    if (!term) return;
    var h = hist().filter(function (x) { return x.toLowerCase() !== term.toLowerCase(); });
    h.unshift(term);
    put("arco_hist", JSON.stringify(h.slice(0, 6)));
    drawBar();
  }, true);

  function showFavs() {
    results.textContent = "";
    var list = favs();
    if (!list.length) { var p = el("p", "", "Hali sevimli qo'shiq yo'q. Qidiruv natijasidagi ♡ ni bosing."); p.style.opacity = ".7"; p.style.marginTop = "8px"; results.appendChild(p); return; }
    list.forEach(function (f) {
      var b = el("button", "track favrow");
      b.type = "button";
      var img = el("img"); img.alt = ""; if (f.i) img.src = f.i;
      var span = el("span"), n = el("b", "", f.t), a = el("small", "", f.a);
      span.appendChild(n); span.appendChild(a);
      b.appendChild(img); b.appendChild(span);
      b.addEventListener("click", function () {
        favMode = false; $("query").value = (f.a + " " + f.t).trim();
        form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event("submit", { cancelable: true }));
      });
      results.appendChild(b);
    });
  }
  function addHeart(b) {
    if (b.querySelector(".fav")) return;
    var t = (b.querySelector("b") || {}).textContent || "", a = (b.querySelector("small") || {}).textContent || "";
    var img = b.querySelector("img");
    var h = el("i", "fav", ""); h.setAttribute("role", "button");
    function paint() { var on = favs().some(function (f) { return key(f.t, f.a) === key(t, a); }); h.textContent = on ? "♥" : "♡"; h.classList.toggle("on", on); }
    paint();
    h.addEventListener("click", function (e) {
      e.stopPropagation(); e.preventDefault();
      var list = favs(), k = key(t, a), i = -1;
      list.forEach(function (f, n) { if (key(f.t, f.a) === k) i = n; });
      if (i >= 0) list.splice(i, 1); else list.unshift({ t: t, a: a, i: img && img.src ? img.src : "" });
      put("arco_favs", JSON.stringify(list.slice(0, 60)));
      paint(); drawBar();
      if (favMode && i >= 0) b.remove();
    });
    b.appendChild(h);
  }
  new MutationObserver(function () {
    [].forEach.call(results.querySelectorAll(".track"), addHeart);
  }).observe(results, { childList: true });
  drawBar();
})();
    
