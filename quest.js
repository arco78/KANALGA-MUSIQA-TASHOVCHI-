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
  function get(k, d) { try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; } }
  function put(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }

  var css = document.createElement("style");
  css.textContent =
    "#snow{position:fixed;inset:0;width:100%;height:100%;z-index:40;pointer-events:none}" +
    ".qbtn{position:fixed;left:16px;z-index:60;width:52px;height:52px;border-radius:50%;padding:0;font-size:1.35rem;" +
    "display:flex;align-items:center;justify-content:center;color:#fff;border:.5px solid rgba(255,255,255,.4);" +
    "background:rgba(var(--gt,25,6,12),.55);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);" +
    "box-shadow:inset 0 1.5px 0 rgba(255,255,255,.5),0 8px 22px rgba(0,0,0,.35)}" +
    ".qbtn.off{opacity:.55}" +
    ".qsheet{position:fixed;inset:0;z-index:90;background:rgba(0,0,0,.5);-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}" +
    ".qbox{position:absolute;left:0;right:0;bottom:0;max-height:88vh;overflow:auto;border-radius:30px 30px 0 0;padding:18px 16px 30px;color:#fff;" +
    "border:.5px solid rgba(255,255,255,.34);box-shadow:inset 0 1.5px 0 rgba(255,255,255,.55);" +
    "background:linear-gradient(180deg,rgba(255,255,255,.14),rgba(255,255,255,.04) 45%),rgba(var(--gt,25,6,12),.82)}" +
    ".qbox h2{margin:0 0 4px;font-size:1.15rem}.qmuted{opacity:.72;font-size:.82rem}" +
    ".qhead{display:flex;gap:12px;align-items:center;margin-bottom:10px}" +
    ".qpts{font-size:2rem;font-weight:700;line-height:1}" +
    ".qstats{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 12px}" +
    ".qchip{padding:6px 11px;border-radius:999px;font-size:.78rem;background:rgba(255,255,255,.14);border:.5px solid rgba(255,255,255,.25)}" +
    ".qtabs{display:flex;gap:8px;margin:6px 0 12px}" +
    ".qtabs button{flex:1;padding:10px 4px;font-size:.82rem;border-radius:14px;color:#fff;border:.5px solid rgba(255,255,255,.28);background:rgba(255,255,255,.08)}" +
    ".qtabs button.on{background:linear-gradient(180deg,var(--a1,#ff6e64),var(--a2,#ff2d55));border-color:transparent}" +
    ".qrow{padding:11px 12px;border-radius:16px;margin-bottom:8px;background:rgba(255,255,255,.08);border:.5px solid rgba(255,255,255,.2)}" +
    ".qline{display:flex;justify-content:space-between;gap:8px;font-size:.88rem}" +
    ".qbar{height:7px;border-radius:99px;background:rgba(255,255,255,.16);margin-top:8px;overflow:hidden}" +
    ".qbar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,var(--a1,#ff6e64),var(--a2,#ff2d55))}" +
    ".qme{border-color:rgba(255,255,255,.7)}" +
    ".qlink{word-break:break-all;font-size:.8rem;padding:10px;border-radius:12px;background:rgba(0,0,0,.28);margin:8px 0}" +
    ".qact{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}" +
    ".qact button,.qclose{padding:12px 6px;font-size:.88rem;border-radius:14px;color:#fff;border:.5px solid rgba(255,255,255,.3);background:rgba(255,255,255,.12)}" +
    ".qclose{width:100%;margin-top:12px}";
  document.head.appendChild(css);

  /* ---------- Qor ---------- */
  var snowOn = get("arco_snow", "1") === "1", cv = null, raf = 0, flakes = [];
  var reduce = false;
  try { reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) {}
  function startSnow() {
    if (cv || reduce) return;
    cv = el("canvas"); cv.id = "snow"; document.body.appendChild(cv);
    var c = cv.getContext("2d"), w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
    function size() { w = innerWidth; h = innerHeight; cv.width = w * dpr; cv.height = h * dpr; c.setTransform(dpr, 0, 0, dpr, 0, 0); }
    size(); addEventListener("resize", size);
    var n = (w * h > 500000) ? 70 : 50;
    flakes = [];
    for (var i = 0; i < n; i++) flakes.push({ x: Math.random() * w, y: Math.random() * h, r: 1 + Math.random() * 2.6, v: .5 + Math.random() * 1.1, d: Math.random() * 6.28, s: .004 + Math.random() * .01 });
    (function loop() {
      raf = requestAnimationFrame(loop);
      if (document.hidden) return;
      c.clearRect(0, 0, w, h);
      c.fillStyle = "rgba(255,255,255,.85)";
      for (var j = 0; j < flakes.length; j++) {
        var f = flakes[j];
        f.y += f.v; f.d += f.s; f.x += Math.sin(f.d) * .6;
        if (f.y > h + 5) { f.y = -5; f.x = Math.random() * w; }
        c.globalAlpha = .35 + f.r / 5;
        c.beginPath(); c.arc(f.x, f.y, f.r, 0, 6.2832); c.fill();
      }
      c.globalAlpha = 1;
    })();
  }
  function stopSnow() { cancelAnimationFrame(raf); if (cv) { cv.remove(); cv = null; } }
  function applySnow() {
    snowBtn.classList.toggle("off", !snowOn);
    if (snowOn) startSnow(); else stopSnow();
  }
  var snowBtn = el("button", "qbtn", "❄️");
  snowBtn.type = "button"; snowBtn.style.bottom = "164px"; snowBtn.setAttribute("aria-label", "Snow");
  snowBtn.onclick = function () { snowOn = !snowOn; put("arco_snow", snowOn ? "1" : "0"); applySnow(); };
  var qBtn = el("button", "qbtn", "🏅");
  qBtn.type = "button"; qBtn.style.bottom = "100px"; qBtn.setAttribute("aria-label", "Rewards");
  document.body.appendChild(snowBtn); document.body.appendChild(qBtn);
  applySnow();

  /* ---------- Yutuqlar oynasi ---------- */
  var sheet = null, data = null, tab = "tasks";
  function close() { if (sheet) { sheet.remove(); sheet = null; } }
  function load(cb) {
    if (!INIT()) return cb(null, "Bu bo'limni Telegram ichida oching.");
    var ctl = window.AbortController ? new AbortController() : null;
    var t = setTimeout(function () { if (ctl) ctl.abort(); }, 25000);
    fetch(API + "/me?initData=" + encodeURIComponent(INIT()), ctl ? { signal: ctl.signal } : {})
      .then(function (r) { return r.json(); })
      .then(function (j) { clearTimeout(t); j && j.ok ? cb(j) : cb(null, "Ma'lumot olinmadi. Birozdan keyin urinib ko'ring."); })
      .catch(function () { clearTimeout(t); cb(null, "Server uyg'onmoqda. 20 soniyadan keyin qayta urinib ko'ring."); });
  }
  function draw(box) {
    box.textContent = "";
    var head = el("div", "qhead");
    var left = el("div");
    left.appendChild(el("div", "qpts", "🪙 " + data.coins));
    left.appendChild(el("div", "qmuted", "ARCO coin · " + data.level + (data.next ? " · keyingi daraja: " + data.next : "")));
    head.appendChild(left);
    box.appendChild(head);
    var st = el("div", "qstats");
    st.appendChild(el("span", "qchip", "🔥 " + data.streak + " kun"));
    st.appendChild(el("span", "qchip", "📊 #" + data.rank));
    st.appendChild(el("span", "qchip", "🤝 " + data.refs + " do'st"));
    box.appendChild(st);
    var tabs = el("div", "qtabs");
    [["tasks", "📅 Vazifalar"], ["top", "🏆 Reyting"], ["ref", "🤝 Do'stlar"]].forEach(function (t) {
      var b = el("button", t[0] === tab ? "on" : "", t[1]); b.type = "button";
      b.onclick = function () { tab = t[0]; draw(box); };
      tabs.appendChild(b);
    });
    box.appendChild(tabs);
    if (tab === "tasks") {
      data.tasks.forEach(function (t) {
        var r = el("div", "qrow"), l = el("div", "qline");
        l.appendChild(el("span", "", (t.done >= t.goal ? "✅ " : "⬜ ") + t.title));
        l.appendChild(el("span", "qmuted", "+" + t.reward));
        r.appendChild(l);
        var bar = el("div", "qbar"), i = el("i");
        i.style.width = Math.round(100 * t.done / t.goal) + "%";
        bar.appendChild(i); r.appendChild(bar);
        r.appendChild(el("div", "qmuted", t.done + " / " + t.goal));
        box.appendChild(r);
      });
      var bd = el("div", "qrow");
      bd.appendChild(el("div", "qline", "🎖 Nishonlar"));
      var wrap = el("div", "qstats");
      data.badges.forEach(function (b) { wrap.appendChild(el("span", "qchip", b)); });
      bd.appendChild(wrap); box.appendChild(bd);
      box.appendChild(el("div", "qmuted", "Har kuni kirish +2 coin, 3 / 7 / 30 kun ketma-ket bo'lsa bonus. Coin evaziga 🛍️ do'konda mavzu oling."));
    } else if (tab === "top") {
      if (!data.top.length) box.appendChild(el("div", "qmuted", "Reyting hozircha bo'sh."));
      data.top.forEach(function (u, i) {
        var r = el("div", "qrow" + (u.me ? " qme" : "")), l = el("div", "qline");
        l.appendChild(el("span", "", (i < 3 ? ["🥇", "🥈", "🥉"][i] : (i + 1) + ".") + " " + u.name));
        l.appendChild(el("b", "", String(u.pts)));
        r.appendChild(l); box.appendChild(r);
      });
    } else {
      box.appendChild(el("div", "qmuted", "Har bir do'st botdan foydalansa +10 ARCO coin olasiz."));
      box.appendChild(el("div", "qlink", data.link));
      var act = el("div", "qact");
      var s = el("button", "", "📤 Yuborish"); s.type = "button";
      s.onclick = function () {
        var u = "https://t.me/share/url?url=" + encodeURIComponent(data.link) + "&text=" + encodeURIComponent("🎧 ARCO MUSIC STUDIO — musiqa bir bosishda!");
        try { tg.openTelegramLink(u); } catch (e) { window.open(u, "_blank"); }
      };
      var c = el("button", "", "📋 Nusxa"); c.type = "button";
      c.onclick = function () {
        function ok() { c.textContent = "✅ Nusxalandi"; }
        try { navigator.clipboard.writeText(data.link).then(ok, function () { c.textContent = "Havolani qo'lda oling"; }); }
        catch (e) { c.textContent = "Havolani qo'lda oling"; }
      };
      act.appendChild(s); act.appendChild(c); box.appendChild(act);
    }
    var sw = el("button", "qclose", "❄️ Qor: " + (snowOn ? "yoqilgan" : "o'chiq")); sw.type = "button";
    sw.onclick = function () { snowOn = !snowOn; put("arco_snow", snowOn ? "1" : "0"); applySnow(); draw(box); };
    box.appendChild(sw);
    var x = el("button", "qclose", "Yopish"); x.type = "button"; x.onclick = close;
    box.appendChild(x);
  }
  qBtn.onclick = function () {
    close();
    sheet = el("div", "qsheet");
    var box = el("div", "qbox");
    box.appendChild(el("h2", "", "🏅 Yutuqlar"));
    box.appendChild(el("div", "qmuted", "Yuklanmoqda…"));
    sheet.appendChild(box);
    sheet.addEventListener("click", function (e) { if (e.target === sheet) close(); });
    document.body.appendChild(sheet);
    load(function (j, err) {
      if (!sheet) return;
      if (!j) {
        box.textContent = "";
        box.appendChild(el("h2", "", "🏅 Yutuqlar"));
        box.appendChild(el("div", "qmuted", err));
        var x = el("button", "qclose", "Yopish"); x.type = "button"; x.onclick = close;
        box.appendChild(x);
        return;
      }
      data = j; draw(box);
    });
  };
})();
      
