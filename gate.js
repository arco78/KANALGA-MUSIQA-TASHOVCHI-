(function () {
  var API = "https://kanalga-musiqa-tashovchi.onrender.com";
  var tg = window.Telegram && Telegram.WebApp;
  var T = {
    uz: { t: "Majburiy obuna", d: "Davom etish uchun quyidagi kanalga obuna bo'ling.", go: "Kanalga o'tish", ck: "Tekshirish", no: "Hali obuna bo'lmagansiz.", wait: "Tekshirilmoqda…" },
    ru: { t: "Обязательная подписка", d: "Чтобы продолжить, подпишитесь на канал.", go: "Перейти", ck: "Проверить", no: "Вы ещё не подписались.", wait: "Проверяем…" },
    en: { t: "Subscription required", d: "Subscribe to the channel below to continue.", go: "Open channel", ck: "Check", no: "You haven't subscribed yet.", wait: "Checking…" }
  };
  var code = "uz";
  try { code = (tg.initDataUnsafe.user.language_code || "uz").slice(0, 2); } catch (e) {}
  var L = T[code] || (code === "kk" || code === "uk" ? T.ru : code === "uz" ? T.uz : T.en);

  var css = document.createElement("style");
  css.textContent =
    "#gate{position:fixed;inset:0;z-index:9999;display:flex;align-items:flex-start;justify-content:center;padding:56px 14px 14px;" +
    "background:rgba(4,8,30,.55);-webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px)}" +
    "#gate .box{width:100%;max-width:440px;border-radius:34px;padding:56px 18px 18px;position:relative;text-align:center;color:#fff;" +
    "background:linear-gradient(180deg,rgba(40,52,120,.92),rgba(20,28,78,.94));border:1px solid rgba(255,255,255,.18);" +
    "box-shadow:0 20px 60px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.25)}" +
    "#gate .lock{position:absolute;top:-34px;left:50%;transform:translateX(-50%);width:72px;height:72px;border-radius:24px;font-size:2rem;" +
    "display:flex;align-items:center;justify-content:center;background:linear-gradient(180deg,#ff5a5f,#d6202e);border:2px solid rgba(255,255,255,.35);" +
    "box-shadow:0 10px 26px rgba(214,32,46,.55)}" +
    "#gate h2{font-size:1.5rem;font-weight:800;margin:6px 0 6px;color:#fff}" +
    "#gate p{opacity:.8;font-size:.95rem;margin-bottom:16px}" +
    "#gate .ch{display:flex;align-items:center;gap:12px;padding:10px 12px;margin-bottom:10px;border-radius:20px;text-align:left;" +
    "background:rgba(10,16,52,.55);border:1px solid rgba(255,255,255,.16)}" +
    "#gate .ch i{font-style:normal;width:44px;height:44px;border-radius:50%;display:flex;align-items:center;justify-content:center;" +
    "background:linear-gradient(180deg,#ff5a5f,#d6202e);border:1.5px solid #ffb4b8;font-size:1.15rem}" +
    "#gate .ch b{flex:1;min-width:0;font-size:1rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}" +
    "#gate button{font:inherit;color:#fff;font-weight:700;border:0;cursor:pointer;background:linear-gradient(180deg,#f2545b,#c91f2c);" +
    "box-shadow:inset 0 1px 0 rgba(255,255,255,.45),0 6px 16px rgba(201,31,44,.45)}" +
    "#gate .ch button{border-radius:12px;padding:10px 14px;font-size:.85rem}" +
    "#gate .ck{width:100%;margin-top:6px;border-radius:18px;padding:16px;font-size:1.1rem}" +
    "#gate .msg{min-height:20px;margin-top:10px;font-size:.88rem;color:#ffb4b8}" +
    "#gate button:active{transform:scale(.97)}" +
    "#musicBtn{position:fixed;right:16px;bottom:100px;z-index:60;width:58px;height:58px;border-radius:50%;padding:0;font-size:1.5rem;" +
    "display:flex;align-items:center;justify-content:center;color:#fff;cursor:pointer;" +
    "background:radial-gradient(circle at 30% 25%,#2b3a86,#121a4a);border:2.5px solid #f2c14e;" +
    "box-shadow:0 8px 22px rgba(0,0,0,.5),0 0 0 3px rgba(242,193,78,.18),inset 0 1px 0 rgba(255,255,255,.3)}" +
    "#musicBtn.on{animation:mspin 3s linear infinite}@keyframes mspin{to{transform:rotate(360deg)}}";
  document.head.appendChild(css);

  /* ---------- Majburiy obuna oynasi ---------- */
  var gate = null;
  function say(t) { var m = gate && gate.querySelector(".msg"); if (m) m.textContent = t || ""; }
  function open(url) {
    try { if (tg && tg.openTelegramLink) return tg.openTelegramLink(url); } catch (e) {}
    window.open(url, "_blank");
  }
  function ask(cb, tries) {
    if (!tg || !tg.initData) return cb(null);
    var ctl = window.AbortController ? new AbortController() : null;
    var timer = setTimeout(function () { if (ctl) ctl.abort(); }, 12000);
    fetch(API + "/check?initData=" + encodeURIComponent(tg.initData), ctl ? { signal: ctl.signal } : {})
      .then(function (r) { return r.json(); })
      .then(function (d) { clearTimeout(timer); cb(d); })
      .catch(function () { clearTimeout(timer); if ((tries || 0) < 1) ask(cb, 1); else cb(null); });
  }
  function show(missing) {
    if (gate) return;
    gate = document.createElement("div");
    gate.id = "gate";
    var rows = missing.map(function (m) {
      return '<div class="ch"><i>📢</i><b>' + m.channel + '</b><button type="button" data-u="' + m.url + '">' + L.go + "</button></div>";
    }).join("");
    gate.innerHTML = '<div class="box"><div class="lock">🔒</div><h2>' + L.t + "</h2><p>" + L.d + "</p>" + rows +
      '<button type="button" class="ck">' + L.ck + '</button><div class="msg"></div></div>';
    gate.addEventListener("click", function (e) {
      var u = e.target.getAttribute && e.target.getAttribute("data-u");
      if (u) open(u);
    });
    gate.querySelector(".ck").addEventListener("click", function () {
      say(L.wait);
      ask(function (d) {
        if (!d || d.ok) { gate.remove(); gate = null; return; }
        say(L.no);
      });
    });
    document.body.appendChild(gate);
  }
  if (tg && tg.initData) {
    ask(function (d) { if (d && !d.ok && d.missing && d.missing.length) show(d.missing); });
  }

  /* ---------- Musiqa tugmasi ---------- */
  var ARTISTS = ["Coldplay", "Imagine Dragons", "Dua Lipa", "The Weeknd", "Ed Sheeran", "Taylor Swift", "Bruno Mars", "Rihanna", "Adele", "Eminem"];
  var audio = new Audio();
  audio.preload = "none";
  var btn = document.createElement("button");
  btn.id = "musicBtn";
  btn.type = "button";
  btn.setAttribute("aria-label", "Music");
  btn.textContent = "♪";
  document.body.appendChild(btn);
  function next() {
    var a = ARTISTS[Math.floor(Math.random() * ARTISTS.length)];
    return fetch("https://itunes.apple.com/search?media=music&entity=song&limit=25&term=" + encodeURIComponent(a))
      .then(function (r) { return r.json(); })
      .then(function (d) {
        var list = (d.results || []).filter(function (x) { return x.previewUrl; });
        if (!list.length) throw new Error("empty");
        audio.src = list[Math.floor(Math.random() * list.length)].previewUrl;
        return audio.play();
      });
  }
  function setOn(on) { btn.classList.toggle("on", on); btn.textContent = on ? "❚❚" : "♪"; }
  audio.addEventListener("ended", function () { next().catch(function () { setOn(false); }); });
  btn.addEventListener("click", function () {
    if (!audio.paused) { audio.pause(); setOn(false); return; }
    if (audio.src) { audio.play().then(function () { setOn(true); }).catch(function () { setOn(false); }); return; }
    next().then(function () { setOn(true); }).catch(function () { setOn(false); });
  });
})();
