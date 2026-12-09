(function () {
  var API = "https://kanalga-musiqa-tashovchi.onrender.com";
  var tg = window.Telegram && Telegram.WebApp;
  function INIT() {
    var d = "";
    try { var t = window.Telegram && Telegram.WebApp; d = (t && t.initData) || ""; } catch (e) {}
    if (!d) { try { d = new URLSearchParams((location.hash || "").slice(1)).get("tgWebAppData") || ""; } catch (e) {} }
    try { if (d) sessionStorage.setItem("arco_init", d); else d = sessionStorage.getItem("arco_init") || localStorage.getItem("arco_init") || ""; if (d) localStorage.setItem("arco_init", d); } catch (e) {}
    return d;
  }
  var GROUPS = [["all", "Hammasi"], ["x", "🎄 Christmas"], ["r", "Qizil"], ["b", "Ko'k"], ["g", "Yashil"], ["p", "Binafsha"], ["w", "Iliq"], ["n", "Neytral"], ["s", "Maxsus"], ["c", "⭐ Admin"]];
  var PRICES = [30,80,80,80,80,80,80,80,80,80,80,80,80,80,0,70,60,50,50,60,60,60,0,50,50,60,80,70,60,50,50,50,0,60,50,70,70,60,50,60,0,50,80,50,60,60,70,50,60,60,0,60,60,50,60,50,60,50,60,50,0,50,80,60,50,50,60,40,100,100,120,120,80,100,120,110,100,100,120,100,100,90,100,100,100,100,100,100,90,120,100,100,100,100,100,100,100,100,100,100];
  var T = (window.ARCO_T || "").split("\n").map(function (l, i) {
    var f = l.split("|");
    return { n: f[0], d: f[1], c: [f[2], f[3], f[4]], a: f[5], a2: f[6], light: f[7] === "l", fx: f[8], st: f[9], font: f[10], g: f[11], p: PRICES[i] || 0 };
  });
  if (T.length < 2) return;
  if (window.ARCO_GEN) ARCO_GEN(T);
  if (window.ARCO_X) window.ARCO_X.split("\n").forEach(function (l, k) {
    var f = l.split("|"), id = 1801 + k;
    T.push({ n: f[0], d: f[1], c: [f[2], f[3], f[4]], a: f[5], a2: f[6], light: f[7] === "l", fx: f[8], st: f[9], font: f[10], g: f[11], p: 60 + 10 * (id % 7), id: id });
  });
  if (window.ARCO_X) T.push({ n: "👑 ADMIN", d: "oltin admin uslubi", c: ["#050300", "#2a1d00", "#7a5a00"], a: "#ffd700", a2: "#ff9f1a", light: false, fx: "star+shim+orb", st: "g", font: "Orbitron", g: "s", p: 1000, id: 2001 });
  if (window.ARCO_BIG) window.ARCO_BIG(T);
  var RN = ["Oddiy", "Noyob", "Epik", "Afsonaviy", "Mifik"], RC = ["#9aa4b2", "#4da3ff", "#b36bff", "#ffb020", "#ff4d6d"];
  function RT(id) { var r = ((id * 2654435761) % 4294967296) % 1000; return r < 600 ? 0 : r < 850 ? 1 : r < 950 ? 2 : r < 990 ? 3 : 4; }
  function PR(id) { var t = RT(id); return [30 + 10 * (id % 4), 80 + 10 * (id % 8), 200 + 25 * (id % 9), 600 + 75 * (id % 9), 2000 + 250 * (id % 13)][t]; }
  T.forEach(function (t, i) { var id = t.id || i + 1; if (t.custom || id === 2001) return; t.r = id === 2001 ? 3 : RT(id); if (t.p !== 0) t.p = PR(id); });
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function rgb(h) { h = h.replace("#", ""); return [parseInt(h.substr(0, 2), 16), parseInt(h.substr(2, 2), 16), parseInt(h.substr(4, 2), 16)].join(","); }

  var css = document.createElement("style");
  css.textContent =
    "html[data-t100] #bg{filter:none !important}" +
    "html[data-t100] #bg{position:fixed;inset:0}html[data-t100] #bg::after{content:\"\";position:absolute;inset:0;background:linear-gradient(160deg,var(--t1),var(--t2) 55%,var(--t3)) !important;background-size:220% 220% !important;opacity:.9}" +
    "html[data-fx~=aur] #bg::after{animation:t1drift 10s ease-in-out infinite alternate}" +
    "@keyframes t1drift{from{background-position:0 0}to{background-position:100% 100%}}" +
    "html[data-t100] h1,html[data-t100] h2{font-family:var(--tf),system-ui,sans-serif}" +
    "html[data-t100=l]{--text:#1b1b26;--muted:rgba(27,27,38,.7);--line:rgba(0,0,0,.2)}" +
    "html[data-t100=l] body,html[data-t100=l] .card,html[data-t100=l] label,html[data-t100=l] p,html[data-t100=l] h1,html[data-t100=l] h2,html[data-t100=l] input,html[data-t100=l] textarea{color:#1b1b26 !important}" +
    "html[data-t100=l] .card,html[data-t100=l] .banner,html[data-t100=l] #status{background:rgba(255,255,255,.62) !important;border-color:rgba(255,255,255,.95) !important}html[data-t100=l] #status,html[data-t100=l] .banner{color:#5a4300 !important}html[data-t100=l] input,html[data-t100=l] textarea{background:rgba(255,255,255,.75) !important}" +
    "html[data-fx~=pls] button.primary{animation:t1pl 1.9s ease-in-out infinite}" +
    "@keyframes t1pl{50%{filter:brightness(1.25)}}" +
    "#fx100{position:fixed;inset:0;z-index:2;pointer-events:none;overflow:hidden}" +
    "#fx100 .o{position:absolute;width:260px;height:260px;border-radius:50%;filter:blur(60px);opacity:.35;background:var(--a1);animation:t1f 9s ease-in-out infinite alternate}" +
    "#fx100 .o.b{background:var(--a2);right:-60px;bottom:120px;animation-duration:12s;animation-direction:alternate-reverse}" +
    "#fx100 .o.a{left:-60px;top:140px}" +
    "@keyframes t1f{from{transform:translate(0,0) scale(1)}to{transform:translate(50px,-70px) scale(1.25)}}" +
    "#fx100 .s{position:absolute;inset:-300px 0 0 0;background-image:radial-gradient(2px 2px at 20px 30px,var(--sn),transparent),radial-gradient(3px 3px at 80px 90px,var(--sn),transparent),radial-gradient(1.5px 1.5px at 130px 20px,var(--sn),transparent),radial-gradient(2.5px 2.5px at 50px 140px,var(--sn),transparent),radial-gradient(2px 2px at 110px 170px,var(--sn),transparent),radial-gradient(1.5px 1.5px at 160px 110px,var(--sn),transparent);background-size:180px 200px;animation:t1fall 9s linear infinite}" +
    "#fx100 .s.b{background-size:130px 150px;animation-duration:13s;opacity:.7;background-position:40px 0}" +
    "@keyframes t1fall{to{background-position-y:200px}}" +
    "#fx100 .st{position:absolute;inset:0;background-image:radial-gradient(1.5px 1.5px at 18px 24px,#fff,transparent),radial-gradient(1px 1px at 70px 60px,#fff,transparent),radial-gradient(2px 2px at 120px 30px,#fff,transparent),radial-gradient(1px 1px at 40px 150px,#fff,transparent),radial-gradient(1.5px 1.5px at 140px 120px,#fff,transparent),radial-gradient(1px 1px at 95px 200px,#fff,transparent);background-size:170px 240px;animation:t1tw 2.8s ease-in-out infinite alternate}" +
    "@keyframes t1tw{from{opacity:.2}to{opacity:1}}" +
    "#fx100 .l{position:absolute;left:0;right:0;top:0;height:16px;display:flex;justify-content:space-around;align-items:flex-end}" +
    "#fx100 .l i{width:8px;height:11px;border-radius:50% 50% 55% 55%;background:var(--lc);box-shadow:0 0 10px 3px var(--lc);animation:t1bl 1.6s ease-in-out infinite}" +
    "#fx100 .l i:nth-child(3n+1){--lc:#ff3b3b}#fx100 .l i:nth-child(3n+2){--lc:#ffd24a;animation-delay:.4s}#fx100 .l i:nth-child(3n){--lc:#3bd16f;animation-delay:.8s}" +
    "@keyframes t1bl{0%,100%{opacity:1}50%{opacity:.25}}" +
    "#fx100 .w{position:absolute;inset:0;background:linear-gradient(110deg,transparent 40%,rgba(255,255,255,.16) 50%,transparent 60%);transform:translateX(-120%);animation:t1sw 5s ease-in-out infinite}" +
    "@keyframes t1sw{to{transform:translateX(120%)}}" +
    ".sbtn{position:fixed;left:16px;bottom:228px;z-index:60;width:52px;height:52px;border-radius:50%;padding:0;font-size:1.35rem;display:flex;align-items:center;justify-content:center;color:#fff;border:.5px solid rgba(255,255,255,.4);background:rgba(var(--gt,25,6,12),.55);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);box-shadow:inset 0 1.5px 0 rgba(255,255,255,.5),0 8px 22px rgba(0,0,0,.35)}" +
    ".ssheet{position:fixed;inset:0;z-index:92;background:#09060d}" +
    ".sbox{position:absolute;left:0;right:0;top:0;bottom:0;height:100%;padding-top:env(safe-area-inset-top,0px);display:flex;flex-direction:column;border-radius:0;color:#fff;border:.5px solid rgba(255,255,255,.34);box-shadow:inset 0 1.5px 0 rgba(255,255,255,.55);background:linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.04) 45%),rgba(14,6,12,.9)}" +
    ".shead{padding:18px 16px 6px}.shead h2{margin:0;font-size:1.15rem;color:#fff}.sm{opacity:.72;font-size:.82rem;color:#fff}" +
    ".schips{display:flex;gap:8px;overflow-x:auto;padding:8px 16px;scrollbar-width:none}.schips::-webkit-scrollbar{display:none}" +
    ".schips button{flex:none;padding:8px 13px;font-size:.78rem;border-radius:99px;color:#fff;border:.5px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08)}" +
    ".schips button.on{background:#fff;color:#000}" +
    ".shead,.schips,.sact{flex:none}.sgrid{overflow:auto;padding:6px 16px 10px;display:grid;grid-template-columns:1fr 1fr;grid-auto-rows:max-content;align-content:start;gap:10px;flex:1;min-height:0}" +
    ".sc{all:unset;cursor:pointer;display:block;border-radius:16px;overflow:hidden;border:.5px solid rgba(255,255,255,.28);background:rgba(255,255,255,.07);-webkit-tap-highlight-color:transparent}" +
    ".sc.sel{outline:2.5px solid #fff}.sc{position:relative;min-height:84px}" +
    ".sr{position:absolute;left:6px;top:6px;font-size:.62rem;font-weight:800;padding:2px 7px;border-radius:99px;background:rgba(0,0,0,.55);border:1px solid;letter-spacing:.02em}.sp{height:54px;position:relative}.sp i{position:absolute;left:8px;bottom:8px;width:34px;height:8px;border-radius:99px}" +
    ".sn{padding:7px 9px;font-size:.78rem;color:#fff}.sn b{display:block;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}" +
    ".sn span{opacity:.75;font-size:.72rem}" +
    ".sb{line-height:1.3;position:absolute;top:6px;right:6px;padding:3px 8px;border-radius:99px;font-size:.7rem;background:rgba(0,0,0,.55);color:#fff}" +
    ".ssearch{width:100%;margin-top:10px;padding:10px 12px;border-radius:12px;border:.5px solid rgba(255,255,255,.3);background:rgba(255,255,255,.1);color:#fff;font-size:.85rem}" +
    ".smore{all:unset;grid-column:1/-1;text-align:center;padding:12px;border-radius:14px;border:.5px solid rgba(255,255,255,.3);color:#fff;font-size:.85rem;cursor:pointer}" +
    ".sact{padding:12px 16px calc(14px + env(safe-area-inset-bottom,0px));border-top:.5px solid rgba(255,255,255,.2);display:flex;gap:10px;align-items:center}" +
    ".sact div{flex:1;min-width:0;font-size:.82rem;color:#fff}" +
    ".sact button{padding:12px 16px;font-size:.88rem;border-radius:14px;color:#fff;border:.5px solid rgba(255,255,255,.35);background:linear-gradient(180deg,var(--a1,#ff6e64),var(--a2,#ff2d55))}" +
    ".sact button.g{background:rgba(255,255,255,.12)}";
  document.head.appendChild(css);

  var root = document.documentElement, fxEl = null, applied = parseInt(get("arco_t100", "-1"), 10);
  if (isNaN(applied) || applied < 0 || applied >= T.length) applied = -1;
  function clearFx() { if (fxEl) { fxEl.remove(); fxEl = null; } }
  function paint(i) {
    clearFx();
    if (i < 0) {
      ["data-t100", "data-fx"].forEach(function (a) { root.removeAttribute(a); });
      ["--t1", "--t2", "--t3", "--tf", "--sn", "--a1", "--a2", "--ag", "--gt"].forEach(function (v) { root.style.removeProperty(v); });
      root.setAttribute("data-theme", get("arco_theme", "red"));
      return;
    }
    var t = T[i];
    root.setAttribute("data-t100", t.light ? "l" : "d");
    root.setAttribute("data-fx", t.fx.replace(/\+/g, " "));
    root.setAttribute("data-theme", "t100");
    var s = root.style;
    s.setProperty("--t1", t.c[0]); s.setProperty("--t2", t.c[1]); s.setProperty("--t3", t.c[2]);
    s.setProperty("--a1", t.a); s.setProperty("--a2", t.a2); s.setProperty("--ag", rgb(t.a2));
    s.setProperty("--gt", t.light ? "255,255,255" : rgb(t.c[0]));
    s.setProperty("--tf", "'" + t.font + "'"); s.setProperty("--sn", t.light ? t.a : "#fff");
    var h = "", f = t.fx;
    if (f.indexOf("orb") >= 0) h += '<div class="o a"></div><div class="o b"></div>';
    if (f.indexOf("snow") >= 0) h += '<div class="s"></div>' + (f.indexOf("snow2") >= 0 ? '<div class="s b"></div>' : "");
    if (f.indexOf("star") >= 0) h += '<div class="st"></div>';
    if (f.indexOf("lite") >= 0) h += '<div class="l"><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i><i></i></div>';
    if (f.indexOf("shim") >= 0) h += '<div class="w"></div>';
    if (h && !(window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)) {
      fxEl = el("div"); fxEl.id = "fx100"; fxEl.innerHTML = h; document.body.appendChild(fxEl);
    }
  }
  try {
    var link = document.createElement("link"); link.rel = "stylesheet";
    link.href = "https://fonts.googleapis.com/css2?family=Orbitron:wght@600;800&family=Poppins:wght@500;700&family=Playfair+Display:wght@600;800&family=Space+Mono:wght@700&family=Syne:wght@600;800&display=swap";
    document.head.appendChild(link);
  } catch (e) {}
  paint(applied);

  /* ---------- Do'kon ---------- */
  var AN = window.ARCO_A, A = [], appliedA = parseInt(get("arco_anim", "-1"), 10);
  function PA(id) { return PR(id); }
  if (AN) A = AN.list.map(function (x, k) { var id = x.id || 1701 + k; return { n: x.n, d: x.d, icon: x.icon, g: x.t, id: id, p: PA(id), r: RT(id) }; });
  if (isNaN(appliedA) || appliedA < 0 || appliedA >= A.length) appliedA = -1;
  var BYID = {};
  T.forEach(function (x, i) { BYID[x.id || i + 1] = x; });
  A.forEach(function (x) { BYID[x.id] = x; });
  window.ARCO_NAME = function (id) { var x = BYID[id]; return x ? x.n : "#" + id; };
  function loadCustom() {
    fetch(API + "/themes").then(function (r) { return r.json(); }).then(function (j) {
      if (!j || !j.ok) return;
      for (var i = T.length - 1; i >= 0; i--) if (T[i].custom) { delete BYID[T[i].id]; T.splice(i, 1); }
      (j.list || []).forEach(function (x) {
        var t = { n: x.name, d: x.desc, c: x.c, a: x.a, a2: x.a2, light: x.mode === "l", fx: "orb+shim", st: "g", font: "Inter", g: "c", p: x.price, id: x.id, custom: 1 };
        T.push(t); BYID[x.id] = t;
      });
      var sid = parseInt(get("arco_tid", "0"), 10);
      if (sid >= 50001) for (var k = 0; k < T.length; k++) if (T[k].id === sid) { applied = k; paint(k); break; }
      if (sheet && mode === "t") fillGrid();
    }).catch(function () {});
  }
  window.ARCO_SHOP = { reload: loadCustom };
  loadCustom();
  var AGROUPS = [["all", "Hammasi"]].concat(AN ? AN.types.map(function (t) { return [t[0], t[2] + " " + t[1]]; }) : []);
  var btn = el("button", "sbtn", "🛍️"); btn.type = "button"; btn.style.bottom = "228px"; btn.setAttribute("aria-label", "Themes");
  document.body.appendChild(btn);
  var sheet = null, own = {}, coins = null, mode = "t", sels = { t: -1, a: -1 }, filter = "all", note = "", query = "", shown = 60;
  var headEl, chipsEl, gridEl, actEl, searchEl, titleEl;
  function L() { return mode === "t" ? T : A; }
  function ID(i) { return (L()[i] && L()[i].id) || i + off(); }
  function off() { return mode === "t" ? 1 : 1701; }
  function cur() { return mode === "t" ? applied : appliedA; }
  function show(i) {
    if (mode === "t") {
      paint(i);
      var bx = sheet && sheet.firstChild, t = T[i];
      if (bx && t) bx.style.background = "linear-gradient(180deg,rgba(0,0,0,.3),rgba(0,0,0,.6)),linear-gradient(135deg," + t.c[0] + "," + t.c[1] + " 55%," + t.c[2] + ")";
    } else if (AN) AN.start(i);
  }
  function revert() { paint(applied); if (AN) { if (appliedA >= 0) AN.start(appliedA); else AN.stop(); } }
  function close() { if (sheet) { sheet.remove(); sheet = null; } revert(); }
  function call(path, cb) {
    if (!INIT()) return cb(null);
    var ctl = window.AbortController ? new AbortController() : null;
    var to = setTimeout(function () { if (ctl) ctl.abort(); }, 45000);
    fetch(API + path + (path.indexOf("?") < 0 ? "?" : "&") + "initData=" + encodeURIComponent(INIT()), ctl ? { signal: ctl.signal } : {})
      .then(function (r) { return r.json(); }).then(function (j) { clearTimeout(to); cb(j); })
      .catch(function (e) { clearTimeout(to); cb({ ok: false, error: "net " + (e && e.name || "") }); });
  }
  function loadMe(n) {
    call("/me", function (j) {
      if (!sheet) return;
      if (j && j.ok && typeof j.coins === "number") { coins = j.coins; own = {}; (j.own || []).forEach(function (x) { own[x] = 1; }); note = ""; updHead(); fillGrid(); updAct(); return; }
      if (n < 3) { note = "Server uyg'onmoqda, biroz kuting…"; updAct(); setTimeout(function () { loadMe(n + 1); }, 4000); }
      else { note = (!INIT()) ? "Do'konni botdagi Mini App tugmasi orqali oching." : "Xato: " + ((j && j.error) || "?") + ". Bosib qayta urining."; updAct(); }
    });
  }
  function has(i) { return L()[i].p === 0 || own[ID(i)]; }
  function updHead() { titleEl.textContent = "🛍️ Do'kon · 🪙 " + (coins === null ? "…" : coins) + " ARCO coin"; }
  function fillChips() {
    chipsEl.textContent = "";
    (mode === "t" ? GROUPS : AGROUPS).forEach(function (g) {
      var b = el("button", g[0] === filter ? "on" : "", g[1]); b.type = "button";
      b.onclick = function () { filter = g[0]; shown = 60; fillChips(); fillGrid(); };
      chipsEl.appendChild(b);
    });
  }
  function fillGrid() {
    gridEl.textContent = "";
    var q = query.trim().toLowerCase(), list = [], D = L(), sel = sels[mode];
    for (var i = 0; i < D.length; i++) {
      if (filter !== "all" && D[i].g !== filter) continue;
      if (q && D[i].n.toLowerCase().indexOf(q) < 0 && RN[D[i].r || 0].toLowerCase().indexOf(q) < 0 && String(ID(i)) !== q) continue;
      list.push(i);
    }
    list.slice(0, shown).forEach(function (i) {
      var t = D[i], c = el("button", "sc" + (i === sel ? " sel" : "")); c.type = "button";
      var p = el("div", "sp");
      if (mode === "t") {
        p.style.background = "linear-gradient(135deg," + t.c[0] + "," + t.c[1] + " 55%," + t.c[2] + ")";
        var dot = el("i"); dot.style.background = t.a; p.appendChild(dot);
      } else { p.style.background = "rgba(255,255,255,.08)"; p.style.fontSize = "1.7rem"; p.style.textAlign = "center"; p.style.lineHeight = "54px"; p.textContent = t.icon; }
      if (t.r != null) { var rr = el("span", "sr", RN[t.r]); rr.style.color = RC[t.r]; rr.style.borderColor = RC[t.r]; p.appendChild(rr); }
      p.appendChild(el("span", "sb", has(i) ? (cur() === i ? "✓ Faol" : "✓") : "🪙 " + t.p));
      var n = el("div", "sn"); n.appendChild(el("b", "", ID(i) + ". " + t.n)); n.appendChild(el("span", "", t.d));
      c.appendChild(p); c.appendChild(n);
      c.onclick = function () { sels[mode] = i; note = ""; show(i); fillGrid(); updAct(); };
      gridEl.appendChild(c);
    });
    if (list.length > shown) {
      var more = el("button", "smore", "Yana ko'rsatish (" + (list.length - shown) + " ta qoldi)"); more.type = "button";
      more.onclick = function () { shown += 60; fillGrid(); };
      gridEl.appendChild(more);
    }
    if (!list.length) gridEl.appendChild(el("div", "sm", "Hech narsa topilmadi."));
  }
  function applyNow(i) {
    if (mode === "t") { applied = i; put("arco_t100", String(i)); put("arco_tid", i >= 0 ? String(ID(i)) : "0"); }
    else { appliedA = i; put("arco_anim", String(i)); }
  }
  function updAct() {
    actEl.textContent = "";
    var txt = el("div"), sel = sels[mode], D = L();
    if (sel < 0) {
      txt.textContent = mode === "t" ? "Mavzuni bosib ko'ring." : "Animatsiyani bosib ko'ring.";
      var d0 = el("button", "g", mode === "t" ? "Standart" : "O'chirish"); d0.type = "button";
      d0.onclick = function () { applyNow(-1); sels[mode] = -1; if (mode === "t") paint(-1); else if (AN) AN.stop(); fillGrid(); updAct(); };
      actEl.appendChild(txt); actEl.appendChild(d0);
      return;
    }
    var t = D[sel];
    txt.textContent = note || (ID(sel) + ". " + t.n + (t.r != null ? " · " + RN[t.r] : "") + (has(sel) ? " · sizniki" : " · " + t.p + " ARCO coin"));
    var b = el("button", "", has(sel) ? "Qo'llash" : "🪙 " + t.p + " ga olish"); b.type = "button";
    b.onclick = function () {
      if (has(sel)) { applyNow(sel); note = "✅ Qo'llandi"; fillGrid(); updAct(); return; }
      if (coins === null) { note = "Yuklanmoqda…"; updAct(); loadMe(2); return; }
      if (coins < t.p) { note = "Coin yetmaydi: yana " + (t.p - coins) + " kerak. /vazifa dan toping."; updAct(); return; }
      b.disabled = true; note = "Sotib olinmoqda…"; updAct();
      var m = mode, i = sel;
      call("/buy?id=" + ID(i), function (j) {
        if (j && j.ok) { coins = j.coins; (j.own || []).forEach(function (x) { own[x] = 1; }); if (mode === m) { applyNow(i); } note = "✅ Sotib olindi va qo'llandi!"; }
        else if (j && j.error === "coins") { coins = j.coins; note = "Coin yetmaydi."; }
        else note = "Xato: " + ((j && j.error) || "?") + ". Qayta urinib ko'ring.";
        updHead(); fillGrid(); updAct();
      });
    };
    var x = el("button", "g", "Yopish"); x.type = "button"; x.onclick = close;
    actEl.appendChild(txt); actEl.appendChild(b); actEl.appendChild(x);
  }
  function setMode(m) {
    revert(); mode = m; filter = "all"; shown = 60; query = ""; note = ""; searchEl.value = "";
    searchEl.placeholder = m === "t" ? "Nomi yoki raqami" : "Nomi yoki raqami";
    Array.prototype.forEach.call(tabsEl.children, function (c, k) { c.className = (k === 0) === (m === "t") ? "on" : ""; });
    sels[m] = cur(); if (sels[m] >= 0) show(sels[m]);
    fillChips(); fillGrid(); updAct();
  }
  var tabsEl;
  btn.onclick = function () {
    if (sheet) return;
    sheet = el("div", "ssheet");
    var box = el("div", "sbox");
    headEl = el("div", "shead");
    titleEl = el("h2", ""); headEl.appendChild(titleEl);
    headEl.appendChild(el("div", "sm", "Bosib ko'ring, yoqqanini ARCO coin evaziga oling. Coin: vazifa, kunlik kirish va do'st taklifidan."));
    tabsEl = el("div", "schips");
    [["t", "🎨 Mavzular (" + T.length + ")"], ["a", "✨ Animatsiya/stiker (" + A.length + ")"]].forEach(function (m, k) {
      var b = el("button", k === 0 ? "on" : "", m[1]); b.type = "button"; b.onclick = function () { setMode(m[0]); }; tabsEl.appendChild(b);
    });
    searchEl = el("input", "ssearch"); searchEl.type = "search"; searchEl.placeholder = "Nomi yoki raqami";
    searchEl.oninput = function () { query = searchEl.value; shown = 60; fillGrid(); };
    chipsEl = el("div", "schips");
    gridEl = el("div", "sgrid"); actEl = el("div", "sact");
    headEl.appendChild(tabsEl); headEl.appendChild(searchEl); box.appendChild(headEl); box.appendChild(chipsEl); box.appendChild(gridEl); box.appendChild(actEl);
    sheet.appendChild(box);
    sheet.addEventListener("click", function (e) { if (e.target === sheet) close(); });
    document.body.appendChild(sheet);
    mode = "t"; filter = "all"; query = ""; shown = 60; sels.t = applied; sels.a = appliedA;
    updHead(); fillChips(); fillGrid(); updAct();
    loadMe(0); loadCustom();
  };
})();
