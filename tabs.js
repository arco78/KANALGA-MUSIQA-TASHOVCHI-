function bindLater(f) { f(); }
var TABS = {};
function pgEl(t) { return $("p-" + t); }
function link() { return "https://t.me/" + BOT + "?start=ref_" + ((TG.initDataUnsafe.user || {}).id || ""); }
function cdTxt(sec) { sec = Math.max(0, Math.floor(sec)); var d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60); return (d ? d + " kun " : "") + h + " soat " + m + " daq"; }
function bind(root, fn) { root.onclick = function (e) { var b = e.target.closest("[data-a]"); if (b && !b.disabled) fn(b.dataset.a, b.dataset.k, b); }; }
function bar(p) { return '<div class="pb"><i style="width:' + Math.min(100, p * 100) + '%"></i></div>'; }

// ---------- BOOST ----------
TABS.boost = {
  show: function () { this.live(); },
  live: function () {
    if (!S || !CFG) return; var h = "<h2>🚀 Boost</h2>";
    h += '<div class="box"><div class="ic">⚡</div><div class="in"><b>Energiyani to\'ldirish</b><small>Bugun qoldi: ' + S.fe + '/3</small></div><button class="btn g" data-a="energy"' + (S.fe < 1 ? " disabled" : "") + ">Olish</button></div>";
    h += "<h3>Yaxshilashlar</h3>";
    var ic = {mt: "👆", el: "🔋", rl: "⏱️"};
    for (var k in CFG.boosts) {
      var b = CFG.boosts[k], lv = S[k], mx = lv >= b[4];
      h += '<div class="box"><div class="ic">' + ic[k] + '</div><div class="in"><b>' + b[0] + ' · ' + lv + "/" + b[4] + "</b><small>" + b[1] + '</small></div><button class="btn" data-a="boost" data-k="' + k + '"' + (mx || S.b < S.bc[k] ? " disabled" : "") + ">" + (mx ? "MAX" : "🪙 " + sh(S.bc[k])) + "</button></div>";
    }
    h += "<h3>Profit kartalari · soatiga +" + sh(S.pph) + "</h3><div class=\"grid\">";
    CFG.cards.forEach(function (c) {
      var d = S.cd[c[0]], mx = d[0] >= CFG.cmax;
      h += '<div class="cd"><div class="ic">' + c[2] + "</div><b>" + c[1] + "</b><small>Daraja " + d[0] + "/" + CFG.cmax + " · +" + sh(c[4]) + "/soat</small>" +
        '<button class="btn b" data-a="card" data-k="' + c[0] + '"' + (mx || S.b < d[1] ? " disabled" : "") + ">" + (mx ? "MAX" : "🪙 " + sh(d[1])) + "</button></div>";
    });
    var p = pgEl("boost"), st = p.scrollTop; p.innerHTML = h + "</div>"; p.scrollTop = st;
  }
};
bindLater(function () { bind(pgEl("boost"), function (a, k) { act(a, k).then(function (r) { if (r.ok) { toast("✅ Tayyor!"); haptic("medium"); if (a === "energy") toast("⚡ Energiya to'ldi!"); } }); }); });

// ---------- EARN ----------
TABS.earn = {
  show: function () { this.live(); },
  live: function () {
    if (!S || !CFG) return; var h = "<h2>🎁 Topshiriqlar</h2>";
    h += '<div class="box" style="display:block"><b>📅 Kunlik sovg\'a · ketma-ket ' + S.dy + ' kun</b><div class="days" style="margin-top:8px">';
    var dn = S.dok ? S.dn : ((S.dy - 1) % 10) + 1;
    CFG.daily.forEach(function (v, i) { h += '<div class="dy ' + (i < dn ? "ok" : (S.dok && i === dn) ? "nx" : "") + '">' + (i + 1) + "-kun<b>" + sh(v) + "</b></div>"; });
    h += '</div><button class="btn g" style="width:100%" data-a="daily"' + (S.dok ? "" : " disabled") + ">" + (S.dok ? "🎁 +" + fmt(CFG.daily[S.dn]) + " olish" : "Ertaga qaytib keling") + "</button></div>";
    h += "<h3>Vazifalar</h3>";
    CFG.tasks.forEach(function (t) {
      var d = S.tasks.indexOf(t[0]) >= 0, cur = t[3] === "refs" ? S.r1 : t[3] === "cards" ? S.cards : t[3] === "league" ? S.lg : 0, ok = t[3] === "channel" || cur >= t[4];
      h += '<div class="box"><div class="in"><b>' + esc(t[1]) + "</b><small>+" + fmt(t[2]) + " $ARCO" + (t[4] ? " · " + Math.min(cur, t[4]) + "/" + t[4] : "") + "</small>" + (t[4] && !d ? bar(cur / t[4]) : "") + "</div>";
      if (d) h += '<button class="btn" disabled>✅</button>';
      else if (t[3] === "channel") h += '<button class="btn b" data-a="join">Obuna</button><button class="btn g" data-a="task" data-k="ch">Tekshir</button>';
      else h += '<button class="btn g" data-a="task" data-k="' + t[0] + '"' + (ok ? "" : " disabled") + ">Olish</button>";
      h += "</div>";
    });
    var p = pgEl("earn"), st = p.scrollTop; p.innerHTML = h; p.scrollTop = st;
  }
};
bindLater(function () {
  bind(pgEl("earn"), function (a, k) {
    if (a === "join") { var u = "https://t.me/arco_muzzz"; try { TG.openTelegramLink(u); } catch (e) { open(u); } return; }
    act(a, k).then(function (r) { if (r.ok) { toast("🎉 +" + fmt(r.reward || 0) + " $ARCO"); haptic("medium"); } });
  });
});

// ---------- FRIENDS ----------
TABS.friends = {
  show: function () { this.live(); var p = pgEl("friends"); act("friends").then(function (r) { if (r.ok) { TABS.friends.list = r.list; TABS.friends.live(); } }); },
  live: function () {
    if (!S || !CFG) return; var l = this.list || [], h = "<h2>👥 Do'stlar</h2>";
    h += '<div class="big"><div class="mu">Do\'st taklif qiling — ularning daromadidan 2 darajada ' + Math.round(CFG.ref[0] * 100) + "% / " + Math.round(CFG.ref[1] * 100) + '% olasiz</div><b>+' + fmt(CFG.ref[2]) + ' $ARCO</b><div class="mu">har bir do\'st uchun (do\'stingiz +' + fmt(CFG.ref[3]) + ")</div></div>";
    h += '<div class="lnk">' + esc(link()) + '</div><div style="display:flex;gap:8px"><button class="btn b" style="flex:1" data-a="share">📤 Yuborish</button><button class="btn" style="flex:1" data-a="copy">📋 Nusxa</button></div>';
    h += '<div class="stats" style="margin-top:14px"><div class="st"><small>1-daraja</small><b>' + S.r1 + '</b></div><div class="st"><small>2-daraja</small><b>' + S.r2 + '</b></div><div class="st"><small>Daromad</small><b>' + sh(S.re) + "</b></div></div><h3>Do'stlaringiz</h3>";
    h += l.length ? l.map(function (x, i) { return '<div class="row"><div class="rk">' + (i + 1) + '</div><div class="nm">' + esc(x.n) + '</div><div class="vl">' + sh(x.t) + "</div></div>"; }).join("") : '<div class="mu">Hozircha do\'st yo\'q.</div>';
    pgEl("friends").innerHTML = h;
  }
};
bindLater(function () {
  bind(pgEl("friends"), function (a) {
    var u = link();
    if (a === "share") { var url = "https://t.me/share/url?url=" + encodeURIComponent(u) + "&text=" + encodeURIComponent("🎄 ARCO Coin'da tanga ishlang! Menga qo'shiling:"); try { TG.openTelegramLink(url); } catch (e) { open(url); } }
    else { try { navigator.clipboard.writeText(u).then(function () { toast("Nusxalandi ✅"); }, cp); } catch (e) { cp(); } }
    function cp() { var t = document.createElement("textarea"); t.value = u; document.body.appendChild(t); t.select(); try { document.execCommand("copy"); toast("Nusxalandi ✅"); } catch (e) { toast(u); } t.remove(); }
  });
});

// ---------- SHOP (Mobile Legends / PUBG / bilet) ----------
var CATN = {ml: "📱 Mobile Legends", pubg: "🔫 PUBG Mobile", tk: "🎟 Konkurs biletlari"}, STN = ["⏳ Kutilmoqda", "✅ Bajarildi", "❌ Rad etildi"];
function shopHtml(T) {
  var h = '<div class="big"><div class="mu">Mukofot do\'koni: $ARCO evaziga o\'yin valyutasi. Buyurtma egasiga boradi, qo\'lda bajariladi.</div><b>' + fmt(S.b) + ' $ARCO</b><div class="mu">🎟 Biletlaringiz: ' + (S.tk || 0) + '</div></div>';
  h += '<div class="box" style="display:block"><b>🎮 O\'yin ID (Mobile Legends: ID(Server), PUBG: ID)</b><input id="gid" maxlength="40" placeholder="Masalan: 123456789(1234)" style="width:100%;margin-top:8px;padding:11px;border-radius:10px;border:1px solid var(--bd);background:#0007;color:#fff;font-size:15px;user-select:text;-webkit-user-select:text"></div>';
  ["ml", "pubg", "tk"].forEach(function (c) {
    h += "<h3>" + CATN[c] + '</h3><div class="grid">';
    CFG.rewards.filter(function (r) { return r[1] === c; }).forEach(function (r) {
      h += '<div class="cd"><div class="ic">' + (c === "tk" ? "🎟" : c === "ml" ? "💎" : "🪂") + "</div><b>" + r[2] + "</b><small>" + sh(r[3]) + ' $ARCO</small><button class="btn' + (c === "tk" ? " b" : "") + '" data-a="buy" data-k="' + r[0] + '"' + (S.b < r[3] ? " disabled" : "") + ">Olish</button></div>";
    });
    h += "</div>";
  });
  var o = T.ord || [];
  h += "<h3>Buyurtmalarim</h3>" + (o.length ? o.map(function (x) { var r = CFG.rewards.filter(function (q) { return q[0] === x.r; })[0] || [0, 0, x.r]; return '<div class="row"><div class="nm">#' + x.id + " · " + esc(r[2]) + ' <span class="mu">' + esc(x.g) + '</span></div><div class="vl">' + STN[x.st] + "</div></div>"; }).join("") : '<div class="mu">Hozircha buyurtma yo\'q.</div>');
  return h;
}
function buy(k) {
  var r = CFG.rewards.filter(function (q) { return q[0] === k; })[0], gi = $("gid"), g = gi ? gi.value.trim() : "";
  if (r[1] !== "tk" && g.length < 4) { toast("Avval o'yin ID ni yozing"); return; }
  function go() { act("order", k, {g: g}).then(function (x) { if (x.ok) { toast(r[1] === "tk" ? "🎟 Bilet olindi!" : "✅ Buyurtma #" + x.oid + " yuborildi"); haptic("medium"); TABS.top.load(); } }); }
  var q = r[2] + " — " + fmt(r[3]) + " $ARCO" + (r[1] === "tk" ? "" : "\nID: " + g) + "\nTasdiqlaysizmi?";
  try { TG.showConfirm(q, function (ok) { if (ok) go(); }); } catch (e) { go(); }
}

// ---------- TOP ----------
TABS.top = {
  s: "r", d: {},
  show: function () { this.load(); },
  sub: function (s) { this.s = s; this.load(); },
  load: function () {
    var s = this.s; this.live();
    if (s === "s") return;
    if (s === "w") { act("orders").then(function (r) { if (r.ok) { TABS.top.ord = r.orders; TABS.top.live(); } }); return; }
    act(s === "r" ? "top" : "contest").then(function (r) { if (r.ok) { TABS.top.d[s] = r; TABS.top.live(); } });
  },
  live: function () {
    if (!S || !CFG) return; var s = this.s, d = this.d[s], h = '<h2>🏆 Top</h2><div class="seg">';
    if (s === "w" && document.activeElement && document.activeElement.id === "gid") return;
    [["r", "Reyting"], ["c", "Tanlov"], ["s", "Skin"], ["w", "🛒 Shop"]].forEach(function (x) { h += '<button data-a="sub" data-k="' + x[0] + '" class="' + (s === x[0] ? "on" : "") + '">' + x[1] + "</button>"; });
    h += "</div>";
    if (s === "r") h += d ? rows(d.top, function (x) { return sh(x.t) + " " + CFG.leagues[x.lg][0].split(" ").pop(); }) : '<div class="mu">Yuklanmoqda…</div>';
    if (s === "c") {
      h += '<div class="big"><div class="mu">10 kunlik tanlov · tugashiga ' + cdTxt((d ? d.end : S.cend) - nowS()) + "</div><b>🥇 " + (d ? esc(d.prize) : "…") + '</b><div class="mu">🥈 ' + sh(CFG.prizes[1]) + " · 🥉 " + sh(CFG.prizes[2]) + " $ARCO</div>" + (d && d.rank ? '<div class="mu">Sizning o\'rningiz: #' + d.rank + " · " + fmt(S.ce) + "</div>" : '<div class="mu">Tanlovda qatnashish uchun bosing 👆</div>') + "</div>";
      h += d ? rows(d.top, function (x) { return sh(x.c); }) : "";
    }
    if (s === "s") {
      h += "<h3>Tanga ko'rinishlari</h3>";
      CFG.skins.forEach(function (k) {
        var own = S.sks.indexOf(k[0]) >= 0, on = S.sk === k[0];
        h += '<div class="box"><div class="ic">🪙</div><div class="in"><b>' + k[1] + "</b><small>" + (own ? "Sizda bor" : fmt(k[2]) + " $ARCO") + '</small></div><button class="btn' + (on ? "" : own ? " g" : "") + '" data-a="skin" data-k="' + k[0] + '"' + (on || (!own && S.b < k[2]) ? " disabled" : "") + ">" + (on ? "✅ Tanlangan" : own ? "Tanlash" : "Sotib olish") + "</button></div>";
      });
    }
    if (s === "w") h += shopHtml(this);
    var p = pgEl("top"), st = p.scrollTop; p.innerHTML = h; p.scrollTop = st;
    var gi = $("gid"); if (gi) { try { gi.value = this.gid || localStorage.getItem("gid") || ""; } catch (e) {} gi.oninput = function () { TABS.top.gid = gi.value; try { localStorage.setItem("gid", gi.value); } catch (e) {} }; }
    function rows(a, f) { return a.length ? a.map(function (x, i) { return '<div class="row' + (x.me ? " me" : "") + '"><div class="rk">' + (i < 3 ? ["🥇", "🥈", "🥉"][i] : i + 1) + '</div><div class="nm">' + esc(x.n) + '</div><div class="vl">' + f(x) + "</div></div>"; }).join("") : '<div class="mu">Hozircha bo\'sh.</div>'; }
  }
};
bindLater(function () {
  bind(pgEl("top"), function (a, k) {
    if (a === "sub") return TABS.top.sub(k);
    if (a === "buy") return buy(k);
    act("skin", k).then(function (r) { if (r.ok) { skin(); toast("🎨 Tayyor!"); } });
  });
});
