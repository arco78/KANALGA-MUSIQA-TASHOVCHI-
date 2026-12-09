(function () {
  var API = "https://kanalga-musiqa-tashovchi.onrender.com", role = "", sheet = null, data = null, tab = "stat";
  function INIT() {
    var d = "";
    try { var t = window.Telegram && Telegram.WebApp; d = (t && t.initData) || ""; } catch (e) {}
    if (!d) { try { d = new URLSearchParams((location.hash || "").slice(1)).get("tgWebAppData") || ""; } catch (e) {} }
    try { if (d) localStorage.setItem("arco_init", d); else d = localStorage.getItem("arco_init") || ""; } catch (e) {}
    return d;
  }
  function call(path, cb) {
    var d = INIT();
    if (!d) return cb(null);
    fetch(API + path + (path.indexOf("?") < 0 ? "?" : "&") + "initData=" + encodeURIComponent(d)).then(function (r) { return r.json(); })
      .then(cb).catch(function () { cb({ ok: false, error: "net" }); });
  }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  var css = document.createElement("style");
  css.textContent = ".am{position:fixed;inset:0;z-index:95;background:rgba(5,6,12,.78);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);display:flex;align-items:flex-end;color:#fff;font:500 14px system-ui,sans-serif}" +
    ".ab{width:100%;max-height:92vh;overflow:auto;background:linear-gradient(160deg,rgba(40,30,12,.96),rgba(14,12,22,.97));border:1px solid rgba(255,215,0,.28);border-radius:24px 24px 0 0;padding:18px 16px 28px}" +
    ".ab h2{margin:0 0 4px;font-size:1.25rem;background:linear-gradient(90deg,#ffd700,#ff9f1a);-webkit-background-clip:text;background-clip:text;color:transparent}" +
    ".ab .sub{opacity:.65;margin:0 0 12px;font-size:12px}.at{display:flex;gap:8px;overflow-x:auto;margin-bottom:12px;scrollbar-width:none}" +
    ".at button,.ab .go{flex:none;border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.07);color:#fff;border-radius:999px;padding:9px 14px;font:700 13px system-ui}" +
    ".at button.on,.ab .go{background:linear-gradient(135deg,#ffd700,#ff9f1a);color:#1a1200;border-color:transparent}.ab .go{width:100%;border-radius:14px;padding:13px;margin-top:10px}" +
    ".ag{display:grid;grid-template-columns:1fr 1fr;gap:10px}.ac{padding:14px;border-radius:16px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12)}" +
    ".ac b{display:block;font-size:1.35rem;margin-top:2px}.ac span{opacity:.7;font-size:12px}" +
    ".ab input[type=text],.ab input[type=number],.ab textarea{width:100%;box-sizing:border-box;margin:5px 0;padding:11px 12px;border-radius:12px;border:1px solid rgba(255,255,255,.16);background:rgba(0,0,0,.35);color:#fff;font:500 14px system-ui}" +
    ".acol{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin:8px 0}.acol label{font-size:10px;opacity:.75;text-align:center}.acol input{width:100%;height:42px;border:0;padding:0;border-radius:10px;background:none}" +
    ".apv{height:90px;border-radius:16px;margin:8px 0;display:flex;align-items:flex-end;padding:10px;font-weight:800;border:1px solid rgba(255,255,255,.2)}" +
    ".ar{display:flex;gap:10px;align-items:center;padding:10px;border-radius:14px;background:rgba(255,255,255,.06);margin-bottom:8px}.ar i{flex:none;width:46px;height:46px;border-radius:12px}" +
    ".ar div{flex:1;min-width:0}.ar small{display:block;opacity:.65}.ar button{flex:none;border:0;border-radius:10px;padding:8px 10px;background:#7a1022;color:#fff;font-weight:700}" +
    ".am .ms{margin:8px 0 0;font-size:13px;min-height:18px}";
  document.head.appendChild(css);
  function msg(box, t, ok) { box.textContent = t; box.style.color = ok ? "#7dffb0" : "#ff8a8a"; }
  function close() { if (sheet) { sheet.remove(); sheet = null; } }
  function load(cb) { call("/adm", function (j) { if (j && j.ok) { role = j.role; data = j; } cb && cb(j); }); }
  function view() {
    sheet.textContent = "";
    var box = el("div", "ab"), tabs = el("div", "at"), body = el("div"), ms = el("div", "ms");
    box.appendChild(el("h2", "", role === "owner" ? "👑 Ega paneli" : "🛡 Admin paneli"));
    box.appendChild(el("p", "sub", "Mavzular, coin va e'lonlarni shu yerdan boshqaring"));
    var T = role === "owner" ? [["stat", "📊 Statistika"], ["add", "🎨 Mavzu"], ["list", "🗂 Mavzular"], ["give", "🪙 Coin"], ["cast", "📢 E'lon"]] : [["add", "🎨 Mavzu"], ["list", "🗂 Mavzular"]];
    if (!T.some(function (x) { return x[0] === tab; })) tab = T[0][0];
    T.forEach(function (x) { var b = el("button", x[0] === tab ? "on" : "", x[1]); b.type = "button"; b.onclick = function () { tab = x[0]; view(); }; tabs.appendChild(b); });
    box.appendChild(tabs); box.appendChild(body); box.appendChild(ms);
    var cl = el("button", "go", "Yopish"); cl.type = "button"; cl.style.background = "rgba(255,255,255,.1)"; cl.style.color = "#fff"; cl.onclick = close; box.appendChild(cl);
    sheet.appendChild(box);
    if (tab === "stat") stat(body); else if (tab === "add") add(body, ms); else if (tab === "list") list(body, ms); else if (tab === "give") give(body, ms); else cast(body, ms);
  }
  function stat(b) {
    var s = (data && data.stats) || {}, g = el("div", "ag");
    [["👥 Foydalanuvchilar", s.users], ["🎮 O'yinchilar", s.players], ["🔎 Qidiruvlar", s.searches], ["💾 Saqlashlar", s.saves], ["📰 Postlar", s.posts], ["🛡 Adminlar", s.admins],
      ["🪙 Aylanmadagi coin", s.circulation], ["🎨 Maxsus mavzular", (data.custom || []).length]].forEach(function (x) {
      var c = el("div", "ac"); c.appendChild(el("span", "", x[0])); c.appendChild(el("b", "", String(x[1] == null ? "—" : Number(x[1]).toLocaleString("ru")))); g.appendChild(c);
    });
    b.appendChild(g);
  }
  function add(b, ms) {
    var name = el("input"), desc = el("input"), price = el("input"), cols = el("div", "acol"), pv = el("div", "apv"), ins = {}, light = false;
    name.type = desc.type = "text"; price.type = "number"; name.placeholder = "Mavzu nomi"; desc.placeholder = "Qisqa izoh"; price.placeholder = "Narxi (coin)"; price.value = "100";
    [["c1", "Fon 1", "#0a0a14"], ["c2", "Fon 2", "#1b1030"], ["c3", "Fon 3", "#3a1c71"], ["a", "Aksent", "#ffd700"], ["a2", "Aksent 2", "#ff6b6b"]].forEach(function (x) {
      var l = el("label", "", x[1]), i = el("input"); i.type = "color"; i.value = x[2]; ins[x[0]] = i; i.oninput = paint; l.appendChild(i); cols.appendChild(l);
    });
    var lt = el("button", "go", "🌙 Qorong'i rejim"); lt.type = "button"; lt.style.cssText = "background:rgba(255,255,255,.1);color:#fff;margin-top:4px"; lt.onclick = function () { light = !light; lt.textContent = light ? "☀️ Yorug' rejim" : "🌙 Qorong'i rejim"; };
    function paint() { pv.style.background = "linear-gradient(135deg," + ins.c1.value + "," + ins.c2.value + " 55%," + ins.c3.value + ")"; pv.style.color = ins.a.value; pv.textContent = name.value || "Ko'rinishi"; }
    name.oninput = paint; paint();
    var go = el("button", "go", "➕ Mavzuni qo'shish"); go.type = "button";
    go.onclick = function () {
      go.disabled = true; msg(ms, "Yuborilmoqda…", true);
      var q = "name=" + encodeURIComponent(name.value) + "&desc=" + encodeURIComponent(desc.value) + "&price=" + encodeURIComponent(price.value) + "&m=" + (light ? "l" : "d");
      Object.keys(ins).forEach(function (k) { q += "&" + k + "=" + encodeURIComponent(ins[k].value); });
      call("/adm_theme?" + q, function (j) {
        go.disabled = false;
        if (j && j.ok) { data.custom = j.custom; msg(ms, "✅ Qo'shildi! Raqami: " + j.id, true); if (window.ARCO_SHOP) window.ARCO_SHOP.reload(); }
        else msg(ms, "❌ Xato: " + ((j && j.error) || "?") + " (nom va ranglarni tekshiring)", false);
      });
    };
    [name, desc, price, cols, pv, lt, go].forEach(function (x) { b.appendChild(x); });
  }
  function list(b, ms) {
    var L = data.custom || [];
    if (!L.length) b.appendChild(el("p", "sub", "Hali maxsus mavzu yo'q."));
    L.slice().reverse().forEach(function (x) {
      var r = el("div", "ar"), i = el("i"), d = el("div"), del = el("button", "", "O'chirish");
      i.style.background = "linear-gradient(135deg," + x.c[0] + "," + x.c[1] + " 55%," + x.c[2] + ")";
      d.appendChild(el("b", "", x.id + ". " + x.name)); d.appendChild(el("small", "", x.price + " 🪙 · " + x.desc));
      del.type = "button"; del.onclick = function () {
        if (!confirm("O'chirilsinmi?")) return;
        call("/adm_theme_del?id=" + x.id, function (j) { if (j && j.ok) { data.custom = j.custom; if (window.ARCO_SHOP) window.ARCO_SHOP.reload(); view(); } else msg(ms, "❌ O'chirib bo'lmadi", false); });
      };
      r.appendChild(i); r.appendChild(d); r.appendChild(del); b.appendChild(r);
    });
  }
  function give(b, ms) {
    var to = el("input"), n = el("input"), go = el("button", "go", "🪙 Yuborish");
    to.type = "text"; to.inputMode = "numeric"; to.placeholder = "Foydalanuvchi ID"; n.type = "number"; n.placeholder = "Miqdor (manfiy bo'lsa ayiradi)"; go.type = "button";
    go.onclick = function () {
      call("/adm_give?to=" + encodeURIComponent(to.value.trim()) + "&n=" + encodeURIComponent(n.value), function (j) { msg(ms, j && j.ok ? "✅ Bajarildi" : "❌ Xato: " + ((j && j.error) || "?"), !!(j && j.ok)); });
    };
    b.appendChild(to); b.appendChild(n); b.appendChild(go);
  }
  function cast(b, ms) {
    var t = el("textarea"), go = el("button", "go", "📢 Hammaga yuborish");
    t.rows = 5; t.maxLength = 500; t.placeholder = "E'lon matni (500 belgigacha)"; go.type = "button";
    go.onclick = function () {
      if (!t.value.trim() || !confirm("Barcha foydalanuvchilarga yuborilsinmi?")) return;
      call("/adm_cast?text=" + encodeURIComponent(t.value), function (j) { msg(ms, j && j.ok ? "✅ " + j.queued + " ta foydalanuvchiga yuborilmoqda" : "❌ Xato: " + ((j && j.error) || "?"), !!(j && j.ok)); });
    };
    b.appendChild(t); b.appendChild(go);
  }
  window.ARCO_ADMIN = {
    role: function () { return role; },
    load: load,
    open: function () {
      if (sheet) return;
      sheet = el("div", "am"); sheet.addEventListener("click", function (e) { if (e.target === sheet) close(); }); document.body.appendChild(sheet);
      sheet.appendChild(el("div", "ab", "Yuklanmoqda…"));
      load(function (j) { if (!sheet) return; if (j && j.ok) view(); else sheet.firstChild.textContent = "Bu bo'lim faqat admin va ega uchun."; });
    }
  };
})();
