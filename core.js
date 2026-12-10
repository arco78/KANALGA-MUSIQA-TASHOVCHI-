var TG = window.Telegram && Telegram.WebApp, API = (new URLSearchParams(location.search).get("api")) || "https://kanalga-musiqa-tashovchi.onrender.com";
var LC = ["#d98b4a", "#c5ccd6", "#ffd34d", "#7fe0ff", "#58c4ff", "#b48cff", "#ff6b6b"], S = null, CFG = null, BOT = "", pend = 0, sending = false, off = 0, curTab = "mine", ERR = {
  coins: "Tanga yetmaydi 💸", max: "Maksimal daraja ✅", wait: "Hali tayyor emas ⏳", limit: "Bugungi limit tugadi", done: "Allaqachon olingan",
  locked: "Hali ochilmagan 🔒", notyet: "Shart bajarilmagan", ban: "Hisob bloklangan", auth: "Telegram ichida oching", bad: "Xato so'rov",
  net: "Internet yoki server javob bermadi", member: "Avval kanalga obuna bo'ling", rate: "Juda tez, sekinroq", gid: "O'yin ID ni to'g'ri yozing", pending: "3 ta buyurtma kutilmoqda, bajarilishini kuting"};
function $(i) { return document.getElementById(i); }
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]; }); }
function fmt(n) { return Math.floor(n).toLocaleString("en-US"); }
function sh(n) { n = Math.floor(n); if (n >= 1e9) return (n / 1e9).toFixed(1).replace(".0", "") + "B"; if (n >= 1e6) return (n / 1e6).toFixed(n >= 1e7 ? 0 : 1).replace(".0", "") + "M"; if (n >= 1e4) return Math.round(n / 1e3) + "K"; return fmt(n); }
function nowS() { return Date.now() / 1000 + off; }
function haptic(t) { try { TG.HapticFeedback.impactOccurred(t || "light"); } catch (e) {} }
var tt = 0;
function toast(m) { var e = $("toast"); e.textContent = m; e.classList.add("on"); clearTimeout(tt); tt = setTimeout(function () { e.classList.remove("on"); }, 2200); }
function turboOn() { return S && nowS() < S.tu; }
function tmul() { return turboOn() ? CFG.turbo[2] : 1; }

function api(body, tmo, max) {
  body.d = TG ? TG.initData : "";
  var tries = 0; max = max || 3; tmo = tmo || 25000;
  function go() {
    var c = new AbortController(), to = setTimeout(function () { c.abort(); }, tmo);
    return fetch(API + "/api", {method: "POST", headers: {"Content-Type": "text/plain"}, body: JSON.stringify(body), signal: c.signal, keepalive: JSON.stringify(body).length < 6e4})
      .then(function (r) { clearTimeout(to); if (r.status === 403) return {ok: false, e: "auth"}; return r.json(); })
      .catch(function () { clearTimeout(to); if (++tries < max) return new Promise(function (r) { setTimeout(r, 1500 * tries); }).then(go); return {ok: false, e: "net"}; });
  }
  return go();
}
function apply(r) {
  if (r.bot) BOT = r.bot;
  if (r.cfg) CFG = r.cfg;
  if (r.s) { S = r.s; off = S.now - Date.now() / 1000; var m = pend * S.tap * tmul(); S.b += m; S.t += m; S.en = Math.max(0, S.en - (turboOn() ? 0 : pend * S.tap)); }
  paint();
}
// amal: serverga so'rov, xato bo'lsa xabar
function act(a, k, extra) {
  var b = {a: a, k: k, n: pend}; if (extra) for (var x in extra) b[x] = extra[x];
  var n = pend; pend = 0;
  return api(b).then(function (r) { if (!r.ok && !r.s) { pend += n; } if (r.s) apply(r); if (!r.ok) toast(ERR[r.e] || "Xato: " + r.e); return r; });
}
function sync() {
  if (sending || !S) return; sending = true; var n = pend; pend = 0;
  api({a: "sync", n: n}).then(function (r) {
    sending = false;
    if (r.s) { apply(r); try { localStorage.setItem("ac", JSON.stringify({b: S.b})); } catch (e) {} } else pend += n;
  });
}
function flush() { if (pend > 0 && S) { var n = pend; pend = 0; try { fetch(API + "/api", {method: "POST", body: JSON.stringify({a: "sync", n: n, d: TG.initData}), keepalive: true}); } catch (e) {} } }

// ----- chizish -----
function paint() {
  if (!S || !CFG) return;
  var l = CFG.leagues[S.lg];
  $("lgn").textContent = l[0]; $("lgp").style.width = (S.lgp * 100) + "%"; $("lgn").parentNode.style.setProperty("--lc", LC[S.lg] || "#d98b4a");
  $("s-tap").textContent = "+" + S.tap * tmul() + " / tap"; $("s-pph").textContent = "+" + sh(S.pph) + " / hr";
  $("bal").textContent = fmt(S.b);
  $("enb").style.width = (S.en / S.emax * 100) + "%"; $("ent").innerHTML = fmt(S.en) + ' <small style="color:#9fb0d0;font-weight:600">/ ' + fmt(S.emax) + "</small>";
  $("coin").classList.toggle("tb", turboOn());
  var ban = $("ban"), t = nowS();
  if (t < S.tu) { ban.className = "ban live"; ban.textContent = "🔥 TURBO x" + CFG.turbo[2] + " — " + Math.ceil(S.tu - t) + " s"; }
  else if (t >= S.tr) { ban.className = "ban"; ban.textContent = "🎄 HOLIDAY TURBO x" + CFG.turbo[2] + " READY! 🔥"; }
  else { ban.className = "ban off"; var w = Math.ceil(S.tr - t), h = Math.floor(w / 3600), m = Math.floor(w % 3600 / 60); ban.textContent = "❄️ Turbo " + (h ? h + " s " : "") + m + " daq dan keyin"; }
  var tb = $("tbtn"); tb.disabled = t < S.tr;
  tb.textContent = t < S.tu ? "🔥 " + Math.ceil(S.tu - t) + " s" : t >= S.tr ? "🔥 TURBO x" + CFG.turbo[2] + " READY!" : "❄️ " + Math.ceil((S.tr - t) / 60) + " daq";
  var th = "", ic = {t10: "🎁", t100: "🎀", t200: "🎗️", t1m: "👑"};
  CFG.tiers.forEach(function (x) {
    var d = S.tiers.indexOf(x[0]) >= 0, ok = !d && S.t >= x[3];
    th += '<div class="tr ' + (d ? "dn" : ok ? "ok" : "") + '" data-k="' + x[0] + '"><div class="ic">' + x[5] + "</div><small>" + x[1] + "</small><b>" + x[2] + "</b></div>";
  });
  th += '<div class="tr" data-k="contest"><div class="ic">🎅</div><small>10-DAY CONTEST</small><b>1st Place Winner Coin 🏆</b></div>';
  if ($("tiers").dataset.h !== th) { $("tiers").innerHTML = th; $("tiers").dataset.h = th; }
  if (TABS[curTab]) TABS[curTab].live && TABS[curTab].live();
}
function floatTxt(x, y, txt) {
  var w = $("coinwrap"); if (w.children.length > 16) return;
  var r = w.getBoundingClientRect(), e = document.createElement("div"); e.className = "fl"; e.textContent = txt;
  e.style.left = (x - r.left - 10) + "px"; e.style.top = (y - r.top - 20) + "px"; w.appendChild(e);
  e.addEventListener("animationend", function () { e.remove(); });
}
function tap(x, y) {
  if (!S) return; var v = S.tap * tmul(), turbo = turboOn();
  if (!turbo && S.en < S.tap) { haptic("rigid"); return; }
  S.b += v; S.t += v; if (!turbo) S.en -= S.tap; pend++;
  floatTxt(x, y, "+" + v); haptic("light");
  if (!tap.q) tap.q = requestAnimationFrame(function () { tap.q = 0; paint(); });
}
function initCoin() {
  var c = $("coin"); c.setAttribute("style", COIN_VARS("ice")); c.innerHTML = COIN_SVG();
  c.addEventListener("pointerdown", function (e) { e.preventDefault(); c.classList.add("pr"); tap(e.clientX, e.clientY); });
  var up = function () { c.classList.remove("pr"); };
  c.addEventListener("pointerup", up); c.addEventListener("pointercancel", up); c.addEventListener("pointerleave", up);
  c.addEventListener("contextmenu", function (e) { e.preventDefault(); });
}
function skin() { if (S) $("coin").setAttribute("style", COIN_VARS(S.sk)); }
function setTab(t) {
  curTab = t;
  document.querySelectorAll("#nav button").forEach(function (b) { b.classList.toggle("on", b.dataset.t === t); });
  document.querySelectorAll(".pg").forEach(function (p) { p.classList.toggle("on", p.id === "p-" + t); });
  if (TABS[t] && TABS[t].show) TABS[t].show();
}
function snow() {
  var cv = $("snow"), x = cv.getContext("2d"), W, H, f = [], i;
  function rs() { W = cv.width = innerWidth; H = cv.height = innerHeight; }
  rs(); addEventListener("resize", rs);
  for (i = 0; i < 38; i++) f.push({x: Math.random() * 400, y: Math.random() * 800, r: 1 + Math.random() * 2.4, v: .3 + Math.random() * .8, p: Math.random() * 6});
  (function d() {
    if (!document.hidden) {
      x.clearRect(0, 0, W, H); x.fillStyle = "rgba(255,255,255,.75)";
      f.forEach(function (s) { s.y += s.v; s.p += .02; s.x += Math.sin(s.p) * .4; if (s.y > H) { s.y = -5; s.x = Math.random() * W; } x.beginPath(); x.arc(s.x, s.y, s.r, 0, 6.3); x.fill(); });
    }
    requestAnimationFrame(d);
  })();
}
function lights() {
  var c = ["#ff3b4e", "#ffd34d", "#35d07f", "#58c4ff"], h = "";
  for (var i = 0; i < 18; i++) h += '<i style="background:' + c[i % 4] + ";color:" + c[i % 4] + ";animation-delay:" + (i % 5) * .3 + 's"></i>';
  $("lights").innerHTML = h;
}
function offToast(r) { if (r.off > 0) toast("🌙 Yo'qligingizda +" + fmt(r.off) + " $ARCO topildi"); }
function fail(m) { $("ldt").innerHTML = esc(m) + '<br><br><button class="btn" onclick="location.reload()">Qayta urinish</button>'; $("ld").querySelector(".sp").style.display = "none"; }
function boot() {
  try { fetch(API + "/", {mode: "no-cors"}).catch(function () {}); } catch (e) {}
  try { TG.ready(); TG.expand(); TG.setHeaderColor("#0a0f24"); TG.setBackgroundColor("#0a0f24"); TG.disableVerticalSwipes && TG.disableVerticalSwipes(); } catch (e) {}
  if (!TG || !TG.initData) { return fail("Bu o'yinni Telegram botidagi tugma orqali oching."); }
  snow(); lights(); initCoin();
  var u = (TG.initDataUnsafe && TG.initDataUnsafe.user) || {}; $("un").textContent = u.username ? "@" + u.username : (u.first_name || "O'yinchi");
  $("dcl").innerHTML = $("dcr").innerHTML = DECO();
  if (u.photo_url) { var im = new Image(); im.onload = function () { $("av").innerHTML = ""; $("av").appendChild(im); }; im.src = u.photo_url; } else $("av").textContent = (u.first_name || "A").charAt(0).toUpperCase();
  $("av").onclick = function () { var o = ["", "aurora", "royal"], i = 0; try { i = (o.indexOf(localStorage.getItem("th") || "") + 1) % 3; localStorage.setItem("th", o[i]); } catch (e) { i = 1; } document.documentElement.setAttribute("data-theme", o[i]); toast("🎨 Mavzu: " + (o[i] || "classic")); };
  document.querySelectorAll("#nav button").forEach(function (b) { b.onclick = function () { setTab(b.dataset.t); haptic("soft"); }; });
  $("tbtn").onclick = function () { act("turbo").then(function (r) { if (r.ok) toast("🔥 TURBO boshlandi!"); }); };
  $("ban").onclick = $("tbtn").onclick;
  $("tiers").onclick = function (e) {
    var t = e.target.closest(".tr"); if (!t) return; var k = t.dataset.k;
    if (k === "contest") { setTab("top"); TABS.top.sub("c"); return; }
    var x = CFG.tiers.filter(function (a) { return a[0] === k; })[0];
    if (S.tiers.indexOf(k) >= 0) return toast("Olingan ✅");
    if (S.t < x[3]) return toast(x[1] + ": yana " + fmt(x[3] - S.t) + " $ARCO kerak");
    act("tier", k).then(function (r) { if (r.ok) toast("🎁 +" + fmt(r.reward) + " $ARCO!"); });
  };
  var tries = 0, t0 = Date.now();
  (function init() {
    var sp = (TG.initDataUnsafe && TG.initDataUnsafe.start_param) || "";
    api({a: "init", n: 0, sp: sp}, 10000, 1).then(function (r) {
      if (!r.s) {
        if (r.e === "auth" || r.e === "ban") return fail(ERR[r.e] + " (" + r.e + ")");
        if (r.e && r.e !== "net") return fail("Server xatosi: " + r.e + ". Render'da bot.py yangilanganini va Logs'ni tekshiring.");
        if (r.ok === undefined && r.e === undefined) return fail("Server eski versiyada (bot.py yangilanmagan).");
        if (++tries < 9) { $("ldt").innerHTML = "Server uyg'onmoqda… " + Math.round((Date.now() - t0) / 1000) + " s<br><small style='color:#9fb0d0'>Render bepul tarifda 30–60 soniya uxlab qoladi</small>"; return setTimeout(init, 1500); }
        return fail("Serverga ulanib bo'lmadi (" + API.replace("https://", "") + "). Render'da servis ishlayotganini tekshiring.");
      }
      apply(r); skin(); $("ld").remove(); offToast(r);
      setInterval(function () {
        if (!S) return;
        S.en = Math.min(S.emax, S.en + S.regen); S.b += S.pph / 3600; S.t += S.pph / 3600; paint();
      }, 1000);
      var k8 = 0; setInterval(function () { if (pend > 0 || ++k8 % 8 === 0) sync(); }, 2500);
    });
  })();
  document.addEventListener("visibilitychange", function () { if (document.hidden) flush(); else sync(); });
  addEventListener("pagehide", flush);
  }
