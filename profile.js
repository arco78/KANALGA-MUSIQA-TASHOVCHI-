(function () {
  var API = "https://kanalga-musiqa-tashovchi.onrender.com";
  function INIT() {
    var d = "";
    try { var t = window.Telegram && Telegram.WebApp; d = (t && t.initData) || ""; } catch (e) {}
    if (!d) { try { d = new URLSearchParams((location.hash || "").slice(1)).get("tgWebAppData") || ""; } catch (e) {} }
    try { if (d) localStorage.setItem("arco_init", d); else d = localStorage.getItem("arco_init") || ""; } catch (e) {}
    return d;
  }
  var u = null;
  try { u = window.Telegram.WebApp.initDataUnsafe.user; } catch (e) {}
  var nick = u ? (u.username ? "@" + u.username : ((u.first_name || "") + " " + (u.last_name || "")).trim()) : "Mehmon";
  var css = document.createElement("style");
  css.textContent = ".pf{display:flex;align-items:center;gap:10px;margin:8px 12px 0;padding:8px 12px;border-radius:16px;" +
    "background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.14);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);color:#fff;font:600 14px system-ui,sans-serif}" +
    ".pf .av{width:34px;height:34px;border-radius:50%;flex:none;display:flex;align-items:center;justify-content:center;font-weight:800;background:linear-gradient(135deg,#ff5a5f,#a5003a);overflow:hidden}" +
    ".pf .av img{width:100%;height:100%;object-fit:cover}" +
    ".pf .nm{flex:1;min-width:0}.pf .nm b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:14px}" +
    ".pf .nm small{opacity:.7;font-weight:500;font-size:11px}" +
    ".pf .cn{flex:none;padding:6px 12px;border-radius:999px;background:rgba(0,0,0,.35);font-weight:800;white-space:nowrap}";
  document.head.appendChild(css);
  var box = document.createElement("div"); box.className = "pf";
  var av = document.createElement("div"); av.className = "av";
  if (u && u.photo_url) { var im = document.createElement("img"); im.src = u.photo_url; im.onerror = function () { av.textContent = (nick.replace("@", "")[0] || "A").toUpperCase(); im.remove(); }; av.appendChild(im); }
  else av.textContent = (nick.replace("@", "")[0] || "A").toUpperCase();
  var nm = document.createElement("div"); nm.className = "nm";
  var b = document.createElement("b"); b.textContent = nick;
  var sm = document.createElement("small"); sm.textContent = "ARCO MUSIC";
  nm.appendChild(b); nm.appendChild(sm);
  var cn = document.createElement("div"); cn.className = "cn"; cn.textContent = "🪙 …";
  cn.onclick = function () { var q = document.getElementById("qbtn") || document.querySelector("[data-quest]"); if (q) q.click(); };
  box.appendChild(av); box.appendChild(nm); box.appendChild(cn);
  var h = document.querySelector("header");
  if (h && h.parentNode) h.parentNode.insertBefore(box, h); else document.body.insertBefore(box, document.body.firstChild);
  function load(n) {
    var d = INIT();
    if (!d) return;
    fetch(API + "/me?initData=" + encodeURIComponent(d)).then(function (r) { return r.json(); }).then(function (j) {
      if (j && j.ok && typeof j.coins === "number") { cn.textContent = "🪙 " + j.coins; sm.textContent = j.level + " · #" + j.rank; window.ARCO_COINS = j.coins; }
      else if (n < 3) setTimeout(function () { load(n + 1); }, 5000);
    }).catch(function () { if (n < 3) setTimeout(function () { load(n + 1); }, 5000); });
  }
  load(0);
  setInterval(function () { load(2); }, 60000);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) load(2); });
})();
          
