(function () {
  var API = "https://kanalga-musiqa-tashovchi.onrender.com", sheet = null, me = null, trade = null, role = "";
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
      .then(cb).catch(function () { cb(null); });
  }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt != null) e.textContent = txt; return e; }
  function num(x) { return Number(x || 0).toLocaleString("ru"); }
  var u = null;
  try { u = window.Telegram.WebApp.initDataUnsafe.user; } catch (e) {}
  var nick = u ? (u.username ? "@" + u.username : ((u.first_name || "") + " " + (u.last_name || "")).trim()) : "Mehmon";
  var css = document.createElement("style");
  css.textContent = "body{padding-bottom:96px!important}" +
    ".pnav{position:fixed;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom,0px));z-index:58;display:flex;gap:4px;padding:6px;border-radius:24px;background:rgba(18,12,20,.72);" +
    "border:1px solid rgba(255,255,255,.16);-webkit-backdrop-filter:blur(16px);backdrop-filter:blur(16px);box-shadow:0 8px 28px rgba(0,0,0,.45)}" +
    ".pnav button{flex:1;min-width:0;border:0;border-radius:18px;padding:7px 2px;background:none;color:#fff;font:700 11px system-ui,sans-serif;display:flex;flex-direction:column;align-items:center;gap:2px}" +
    ".pnav button i{font-style:normal;font-size:19px;line-height:1}.pnav button.pf{background:linear-gradient(135deg,#ff5a6a,#a5003a)}" +
    ".pm{position:fixed;inset:0;z-index:92;background:linear-gradient(170deg,#12060c,#0b0a18);color:#fff;font:500 14px system-ui,sans-serif;overflow:auto;padding:16px 14px 30px}" +
    ".pm h2{margin:0;font-size:1.15rem}.ph{display:flex;align-items:center;gap:12px;margin-bottom:14px}.ph .av{width:54px;height:54px;border-radius:50%;flex:none;overflow:hidden;display:flex;align-items:center;justify-content:center;font:800 22px system-ui;background:linear-gradient(135deg,#ff5a6a,#a5003a)}" +
    ".ph .av img{width:100%;height:100%;object-fit:cover}.ph div.t{flex:1;min-width:0}.ph small{display:block;opacity:.7}.ph .x{flex:none;border:0;border-radius:50%;width:38px;height:38px;background:rgba(255,255,255,.12);color:#fff;font-size:18px}" +
    ".pbal{padding:18px;border-radius:22px;background:linear-gradient(135deg,rgba(255,200,60,.28),rgba(255,90,106,.22));border:1px solid rgba(255,215,0,.35);margin-bottom:12px}" +
    ".pbal span{opacity:.8;font-size:12px}.pbal b{display:block;font-size:2.1rem;line-height:1.15}.p3{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-bottom:12px}" +
    ".pc{padding:13px;border-radius:16px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12)}.pc span{opacity:.7;font-size:12px;display:block}.pc b{display:block;font-size:1.1rem;margin-top:2px}" +
    ".plv{padding:14px;border-radius:18px;background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);margin-bottom:12px}.pbar{height:10px;border-radius:99px;background:rgba(255,255,255,.12);overflow:hidden;margin:8px 0}" +
    ".pbar i{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#ffd700,#ff5a6a)}.pb{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}.pb span{padding:6px 10px;border-radius:99px;background:rgba(255,255,255,.1);font-size:12px}" +
    ".pa{display:grid;grid-template-columns:1fr 1fr;gap:10px}.pa button{border:1px solid rgba(255,255,255,.16);background:rgba(255,255,255,.08);color:#fff;border-radius:14px;padding:13px;font:700 13px system-ui}";
  document.head.appendChild(css);
  function press(emoji) {
    var bs = document.querySelectorAll("button");
    for (var i = 0; i < bs.length; i++) if (bs[i].textContent.trim() === emoji) { bs[i].click(); return true; }
    return false;
  }
  function close() { if (sheet) { sheet.remove(); sheet = null; } }
  function render() {
    if (!sheet) return;
    sheet.textContent = "";
    var h = el("div", "ph"), av = el("div", "av"), t = el("div", "t"), x = el("button", "x", "✕");
    if (u && u.photo_url) { var im = el("img"); im.src = u.photo_url; im.onerror = function () { im.remove(); av.textContent = (nick.replace("@", "")[0] || "A").toUpperCase(); }; av.appendChild(im); }
    else av.textContent = (nick.replace("@", "")[0] || "A").toUpperCase();
    t.appendChild(el("h2", "", nick)); t.appendChild(el("small", "", me ? me.level : "Yuklanmoqda…"));
    x.type = "button"; x.onclick = close; h.appendChild(av); h.appendChild(t); h.appendChild(x); sheet.appendChild(h);
    if (!me) { sheet.appendChild(el("p", "", INIT() ? "Ma'lumot yuklanmoqda… (server uyg'onayotgan bo'lishi mumkin)" : "Profilni botdagi Mini App tugmasi orqali oching.")); return; }
    var price = trade && trade.ok ? trade.price : 0, units = me.units || 0, val = Math.floor(units * price), worth = me.coins + val;
    var bal = el("div", "pbal"); bal.appendChild(el("span", "", "🪙 JORIY BALANS (ARCO coin)")); bal.appendChild(el("b", "", num(me.coins))); sheet.appendChild(bal);
    var g = el("div", "p3");
    [["📈 Birja koinlari", num(units) + " ta"], ["💵 Birja qiymati", num(val) + " 🪙"], ["💰 Umumiy boylik", num(worth) + " 🪙"], ["🏅 Reyting o'rni", "#" + me.rank]].forEach(function (a) {
      var c = el("div", "pc"); c.appendChild(el("span", "", a[0])); c.appendChild(el("b", "", a[1])); g.appendChild(c);
    });
    sheet.appendChild(g);
    var lv = el("div", "plv"), span = Math.max(1, me.nextAt - me.lvAt), pct = me.next ? Math.min(100, Math.max(0, 100 * (me.pts - me.lvAt) / span)) : 100;
    lv.appendChild(el("b", "", "🎚 Daraja " + num(me.lv) + " / " + num(me.lvmax)));
    var bar = el("div", "pbar"), fill = el("i"); fill.style.width = pct.toFixed(1) + "%"; bar.appendChild(fill); lv.appendChild(bar);
    lv.appendChild(el("small", "", me.next ? "Keyingi darajagacha: " + num(me.next) + " ball · mukofot +" + me.reward + " 🪙" : "🏆 Eng yuqori daraja!"));
    sheet.appendChild(lv);
    var s = el("div", "p3");
    [["🔥 Ketma-ket kun", me.streak], ["🤝 Takliflar", me.refs], ["🎮 O'yinlar", me.games], ["🔎 Qidiruvlar", me.found], ["🎨 Sotib olingan", (me.own || []).length], ["⭐ Jami topilgan", num(me.pts)]].forEach(function (a) {
      var c = el("div", "pc"); c.appendChild(el("span", "", a[0])); c.appendChild(el("b", "", String(a[1]))); s.appendChild(c);
    });
    sheet.appendChild(s);
    var bd = el("div", "pb"); (me.badges || []).forEach(function (b) { bd.appendChild(el("span", "", b)); }); sheet.appendChild(bd);
    var ac = el("div", "pa");
    [["🛍️ Do'kon", function () { close(); press("🛍️"); }], ["📈 Birja", function () { close(); press("📈"); }], ["🏅 Vazifalar", function () { close(); press("🏅"); }],
      ["🔗 Taklif havolasi", function () { try { navigator.clipboard.writeText(me.link); } catch (e) {} this.textContent = "✅ Nusxalandi"; }]].forEach(function (a) {
      var b = el("button", "", a[0]); b.type = "button"; b.onclick = a[1]; ac.appendChild(b);
    });
    if (role) { var ab = el("button", "", "👑 Admin panel"); ab.type = "button"; ab.style.gridColumn = "1/3"; ab.onclick = function () { close(); window.ARCO_ADMIN && ARCO_ADMIN.open(); }; ac.appendChild(ab); }
    sheet.appendChild(ac);
  }
  function openProfile() {
    if (sheet) return;
    sheet = el("div", "pm"); document.body.appendChild(sheet); render();
    var tries = 0;
    (function load() {
      call("/me", function (j) {
        if (j && j.ok && typeof j.coins === "number") { me = j; call("/trade", function (t) { trade = t; render(); }); render(); }
        else if (tries++ < 3 && sheet) setTimeout(load, 4000);
      });
    })();
  }
  var nav = el("div", "pnav");
  function item(ic, lb, fn, cls) { var b = el("button", cls || ""); b.type = "button"; b.appendChild(el("i", "", ic)); b.appendChild(document.createTextNode(lb)); b.onclick = fn; nav.appendChild(b); return b; }
  item("🏠", "Bosh", function () { close(); window.scrollTo({ top: 0, behavior: "smooth" }); });
  item("🛍️", "Do'kon", function () { close(); press("🛍️"); });
  item("📈", "Birja", function () { close(); press("📈"); });
  item("👤", "profile", openProfile, "pf");
  document.body.appendChild(nav);
  function adminItem() {
    if (!role || nav.querySelector(".adm")) return;
    var b = item("👑", "Panel", function () { close(); window.ARCO_ADMIN && ARCO_ADMIN.open(); }, "adm");
  }
  call("/adm", function (j) { if (j && j.ok) { role = j.role; adminItem(); } });
  var tabq = "";
  try { tabq = new URLSearchParams(location.search).get("tab") || ""; } catch (e) {}
  if (tabq === "profile") setTimeout(openProfile, 400);
  if (tabq === "admin") setTimeout(function () { window.ARCO_ADMIN && ARCO_ADMIN.open(); }, 600);
})();
