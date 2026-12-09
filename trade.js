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
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function nm(id) { return window.ARCO_NAME ? ARCO_NAME(id) : "#" + id; }

  var css = document.createElement("style");
  css.textContent =
    ".tbtn{position:fixed;left:16px;bottom:292px;z-index:60;width:52px;height:52px;border-radius:50%;padding:0;font-size:1.35rem;display:flex;align-items:center;justify-content:center;color:#fff;border:.5px solid rgba(255,255,255,.4);background:rgba(var(--gt,25,6,12),.55);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);box-shadow:inset 0 1.5px 0 rgba(255,255,255,.5),0 8px 22px rgba(0,0,0,.35)}" +
    ".tsheet{position:fixed;inset:0;z-index:97;background:rgba(0,0,0,.5);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}" +
    ".tbox{position:absolute;left:0;right:0;bottom:0;max-height:90vh;display:flex;flex-direction:column;border-radius:30px 30px 0 0;color:#fff;border:.5px solid rgba(255,255,255,.34);box-shadow:inset 0 1.5px 0 rgba(255,255,255,.55);background:linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.04) 45%),rgba(14,6,12,.92)}" +
    ".th{padding:16px 16px 4px;flex:none}.th h2{margin:0;font-size:1.15rem;color:#fff}" +
    ".tt{display:flex;gap:6px;padding:8px 16px;flex:none}.tt button{flex:1;padding:9px 2px;font-size:.74rem;border-radius:12px;color:#fff;border:.5px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08)}" +
    ".tt button.on{background:#fff;color:#000}" +
    ".tb{overflow:auto;padding:4px 16px 18px;min-height:0;flex:1}" +
    ".tm{opacity:.75;font-size:.8rem}.tbig{font-size:2rem;font-weight:700;line-height:1.1}" +
    ".tr{padding:11px 12px;margin:8px 0;border-radius:14px;border:.5px solid rgba(255,255,255,.2);background:rgba(255,255,255,.07);display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:.86rem}" +
    ".tr small{display:block;opacity:.7}.tr.me{border-color:#fff}" +
    ".tq{display:flex;gap:8px;margin:10px 0}.tq button{flex:1;padding:8px 0;font-size:.82rem;border-radius:10px;color:#fff;border:.5px solid rgba(255,255,255,.3);background:rgba(255,255,255,.08)}.tq button.on{background:#fff;color:#000}" +
    ".ta{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:8px 0}" +
    ".tb button.go,.ta button{padding:12px 6px;font-size:.88rem;border-radius:14px;color:#fff;border:0;background:linear-gradient(180deg,var(--a1,#ff6e64),var(--a2,#ff2d55))}" +
    ".ta button.sell{background:rgba(255,255,255,.14);border:.5px solid rgba(255,255,255,.35)}" +
    ".tb button.go{width:100%;margin-top:8px}.tr button.sm{padding:8px 12px;font-size:.8rem;border-radius:10px;color:#fff;border:0;background:var(--a2,#ff2d55)}" +
    ".tin{width:100%;margin:6px 0;padding:11px 12px;border-radius:12px;border:.5px solid rgba(255,255,255,.3);background:rgba(255,255,255,.1);color:#fff;font-size:.9rem}" +
    ".tin option{color:#000}.tmsg{margin:8px 0;padding:9px 11px;border-radius:12px;background:rgba(255,255,255,.1);font-size:.84rem}" +
    ".tclose{width:100%;padding:12px;margin-top:10px;border-radius:14px;color:#fff;border:.5px solid rgba(255,255,255,.3);background:rgba(255,255,255,.1)}";
  document.head.appendChild(css);

  var open = el("button", "tbtn", "📈"); open.type = "button"; open.setAttribute("aria-label", "Trade");
  document.body.appendChild(open);

  var sheet = null, tab = "birja", d = {}, msg = "", qty = 5, tick = 0, busy = false;
  function close() { if (sheet) { sheet.remove(); sheet = null; } clearInterval(tick); }
  function call(path, cb) {
    if (!INIT()) return cb(null);
    var ctl = window.AbortController ? new AbortController() : null;
    var to = setTimeout(function () { if (ctl) ctl.abort(); }, 25000);
    fetch(API + path + (path.indexOf("?") < 0 ? "?" : "&") + "initData=" + encodeURIComponent(INIT()), ctl ? { signal: ctl.signal } : {})
      .then(function (r) { return r.json(); }).then(function (j) { clearTimeout(to); cb(j); })
      .catch(function () { clearTimeout(to); cb(null); });
  }
  var ERR = { coins: "Coin yetmaydi.", cap: "Ko'pi bilan 200 ta ARCO ushlash mumkin.", units: "Sizda buncha ARCO yo'q.", n: "Miqdor noto'g'ri.",
    to: "Foydalanuvchi topilmadi (u botga kirgan bo'lishi kerak).", daily: "Kunlik limit: 10 000 000 coin.", price: "Narx 1 dan 5000 gacha.", own: "Bu mavzu sizda yo'q.",
    limit: "Ko'pi bilan 3 ta e'lon, bir mavzu bir marta.", gone: "Bu e'lon endi yo'q.", mine: "O'zingizning e'loningiz.", have: "Bu mavzu sizda bor.",
    closed: "Auksion yopilgan.", low: "Taklif past.", server: "Server uyg'onmoqda, 20 soniyadan keyin urinib ko'ring." };
  function fail(j) { return ERR[j && j.error] || ERR.server; }
  function load() {
    var path = { birja: "/trade", bozor: "/mkt", auksion: "/auc", sovga: "/trade" }[tab];
    call(path, function (j) { if (j && j.ok) { d[tab] = j; if (sheet) draw(); } else if (sheet && !d[tab]) { msg = fail(j); draw(); } });
  }
  function fmtT(s) { s = Math.max(0, s | 0); return Math.floor(s / 3600) + "s " + ("0" + Math.floor(s % 3600 / 60)).slice(-2) + "m " + ("0" + (s % 60)).slice(-2) + "s"; }
  function coins() { var x = d[tab] || d.birja || d.bozor || d.auksion; return x ? x.coins : "…"; }
  function chart(h) {
    var w = 300, ht = 90, mn = Math.min.apply(null, h), mx = Math.max.apply(null, h), r = (mx - mn) || 1, pts = [];
    h.forEach(function (v, i) { pts.push((i / Math.max(1, h.length - 1) * w).toFixed(1) + "," + (ht - 6 - (v - mn) / r * (ht - 12)).toFixed(1)); });
    var up = h[h.length - 1] >= h[0], col = up ? "#4ade80" : "#ff6b6b";
    var s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("viewBox", "0 0 " + w + " " + ht); s.setAttribute("width", "100%"); s.style.cssText = "display:block;margin:8px 0";
    var pl = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
    pl.setAttribute("points", pts.join(" ")); pl.setAttribute("fill", "none"); pl.setAttribute("stroke", col); pl.setAttribute("stroke-width", "2.2"); pl.setAttribute("stroke-linejoin", "round");
    s.appendChild(pl); return s;
  }
  function draw() {
    if (!sheet) return;
    var box = sheet.firstChild, keep = box.querySelector(".tb") ? box.querySelector(".tb").scrollTop : 0;
    box.textContent = "";
    var h = el("div", "th"); h.appendChild(el("h2", "", "📈 Savdo · 🪙 " + coins() + " ARCO coin")); box.appendChild(h);
    var tabs = el("div", "tt");
    [["birja", "📈 Birja"], ["bozor", "🔄 Bozor"], ["auksion", "🔨 Auksion"], ["sovga", "🎁 Sovg'a"]].forEach(function (t) {
      var b = el("button", t[0] === tab ? "on" : "", t[1]); b.type = "button";
      b.onclick = function () { tab = t[0]; msg = ""; draw(); load(); }; tabs.appendChild(b);
    });
    box.appendChild(tabs);
    var body = el("div", "tb"), v = d[tab];
    if (msg) body.appendChild(el("div", "tmsg", msg));
    if (!v) body.appendChild(el("div", "tm", "Yuklanmoqda…"));
    else if (tab === "birja") birja(body, v);
    else if (tab === "bozor") bozor(body, v);
    else if (tab === "auksion") auksion(body, v);
    else sovga(body, d.birja || v);
    var x = el("button", "tclose", "Yopish"); x.type = "button"; x.onclick = close; body.appendChild(x);
    box.appendChild(body); body.scrollTop = keep;
  }
  function act(path, ok) {
    if (busy) return; busy = true; msg = "Yuborilmoqda…"; draw();
    call(path, function (j) { busy = false; msg = (j && j.ok) ? ok(j) : fail(j); d.birja = d.bozor = d.auksion = null; draw(); load(); });
  }
  function birja(b, v) {
    var prev = v.hist.length > 1 ? v.hist[v.hist.length - 2] : v.price, ch = ((v.price - prev) / prev * 100).toFixed(1);
    b.appendChild(el("div", "tm", "1 ARCO narxi"));
    b.appendChild(el("div", "tbig", v.price.toFixed(2) + " 🪙  " + (ch >= 0 ? "▲ " : "▼ ") + Math.abs(ch) + "%"));
    b.appendChild(chart(v.hist));
    b.appendChild(el("div", "tm", "Sizda: " + v.units + " ARCO (≈ " + Math.floor(v.units * v.price) + " 🪙). Sotishda " + Math.round(v.fee * 100) + "% komissiya."));
    var q = el("div", "tq");
    [1, 5, 10, 50].forEach(function (n) { var c = el("button", n === qty ? "on" : "", String(n)); c.type = "button"; c.onclick = function () { qty = n; draw(); }; q.appendChild(c); });
    b.appendChild(q);
    var a = el("div", "ta"), by = el("button", "", "Olish (" + Math.ceil(qty * v.price) + " 🪙)"), sl = el("button", "sell", "Sotish (" + Math.floor(qty * v.price * (1 - v.fee)) + " 🪙)");
    by.type = sl.type = "button";
    by.onclick = function () { act("/trade_buy?n=" + qty, function (j) { return "✅ Olindi. Sizda " + j.units + " ARCO."; }); };
    sl.onclick = function () { act("/trade_sell?n=" + qty, function (j) { return "✅ Sotildi: +" + j.cost + " 🪙."; }); };
    a.appendChild(by); a.appendChild(sl); b.appendChild(a);
    if (v.top.length) {
      b.appendChild(el("div", "tm", "🏆 Eng boy treyderlar"));
      v.top.forEach(function (t, i) { var r = el("div", "tr" + (t.me ? " me" : "")); r.appendChild(el("span", "", (i + 1) + ". " + t.name)); r.appendChild(el("b", "", t.worth + " 🪙")); b.appendChild(r); });
    }
  }
  function bozor(b, v) {
    b.appendChild(el("div", "tm", "Mavzu/animatsiyani boshqa foydalanuvchiga coin evaziga soting yoki oling. Sotuvchi " + Math.round(v.fee * 100) + "% komissiya to'laydi."));
    if (!v.list.length) b.appendChild(el("div", "tm", "Hozircha e'lonlar yo'q."));
    v.list.forEach(function (x) {
      var r = el("div", "tr"), l = el("div");
      l.appendChild(el("b", "", x.tid + ". " + nm(x.tid))); l.appendChild(el("small", "", x.seller + " · " + x.price + " 🪙"));
      var bt = el("button", "sm", x.mine ? "Bekor" : "Olish"); bt.type = "button";
      bt.onclick = function () {
        if (x.mine) act("/mkt_cancel?lid=" + x.id, function () { return "E'lon bekor qilindi."; });
        else act("/mkt_buy?lid=" + x.id, function (j) { return "✅ Sotib olindi: " + nm(j.tid); });
      };
      r.appendChild(l); r.appendChild(bt); b.appendChild(r);
    });
    b.appendChild(el("div", "tm", "Sotish uchun e'lon:"));
    var sel = el("select", "tin");
    (v.own || []).forEach(function (t) { var o = el("option", "", t + ". " + nm(t)); o.value = t; sel.appendChild(o); });
    var pr = el("input", "tin"); pr.type = "number"; pr.min = 1; pr.max = 5000; pr.placeholder = "Narx (coin)"; pr.inputMode = "numeric";
    var go = el("button", "go", "Joylash"); go.type = "button";
    go.onclick = function () { if (!sel.value) { msg = "Sizda sotiladigan mavzu yo'q (bepul mavzular sotilmaydi)."; draw(); return; } act("/mkt_sell?tid=" + sel.value + "&price=" + (parseInt(pr.value, 10) || 0), function () { return "✅ E'lon joylandi."; }); };
    b.appendChild(sel); b.appendChild(pr); b.appendChild(go);
  }
  function auksion(b, v) {
    b.appendChild(el("div", "tm", "Bugungi auksion"));
    b.appendChild(el("div", "tbig", v.tid + ". " + nm(v.tid)));
    var left = v.end - Date.now() / 1000;
    var t = el("div", "tm", v.active ? "⏳ Tugashiga: " + fmtT(left) : "Bugungi auksion tugadi. Yangisi yarim kechadan keyin.");
    t.id = "tcount"; b.appendChild(t);
    b.appendChild(el("div", "tr", v.bid ? "Hozirgi taklif: " + v.bid + " 🪙 · " + v.by + (v.mine ? " (siz)" : "") : "Boshlang'ich narx: " + v.min + " 🪙. Hali taklif yo'q."));
    if (v.active) {
      var need = Math.max(v.min, v.bid + v.step);
      var inp = el("input", "tin"); inp.type = "number"; inp.inputMode = "numeric"; inp.value = need; inp.min = need;
      var go = el("button", "go", "Taklif berish"); go.type = "button";
      go.onclick = function () { act("/auc_bid?n=" + (parseInt(inp.value, 10) || 0), function () { return "✅ Taklifingiz qabul qilindi."; }); };
      b.appendChild(inp); b.appendChild(go);
      b.appendChild(el("div", "tm", "Taklif oshib ketsa, coin avtomatik qaytariladi. Eng ko'p bergan yutadi."));
    }
    if (v.last) b.appendChild(el("div", "tm", "🏆 Oxirgi g'olib: " + v.last.by + " — " + v.last.tid + ". " + nm(v.last.tid) + " (" + v.last.bid + " 🪙)"));
  }
  function sovga(b) {
    b.appendChild(el("div", "tm", "Do'stingizga ARCO coin yuboring. U botga kirgan bo'lishi kerak. Kuniga 10 000 000 gacha."));
    var to = el("input", "tin"); to.placeholder = "@username yoki ID"; to.autocapitalize = "off";
    var n = el("input", "tin"); n.type = "number"; n.inputMode = "numeric"; n.placeholder = "Miqdor (1–10 000 000)";
    var go = el("button", "go", "🎁 Yuborish"); go.type = "button";
    go.onclick = function () { act("/gift?to=" + encodeURIComponent(to.value.trim()) + "&n=" + (parseInt(n.value, 10) || 0), function (j) { return "✅ " + j.to + " ga yuborildi."; }); };
    b.appendChild(to); b.appendChild(n); b.appendChild(go);
  }
  open.onclick = function () {
    if (sheet) return;
    sheet = el("div", "tsheet"); sheet.appendChild(el("div", "tbox"));
    sheet.addEventListener("click", function (e) { if (e.target === sheet) close(); });
    document.body.appendChild(sheet);
    tab = "birja"; msg = ""; d = {}; draw(); load();
    tick = setInterval(function () {
      var c = document.getElementById("tcount");
      if (tab === "auksion" && c && d.auksion && d.auksion.active) c.textContent = "⏳ Tugashiga: " + fmtT(d.auksion.end - Date.now() / 1000);
      if (tab === "birja" && !busy && (Date.now() / 1000 | 0) % 30 === 0) load();
    }, 1000);
  };
})();
