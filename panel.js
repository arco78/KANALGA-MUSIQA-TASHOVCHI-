(function () {
  var role = null;
  try {
    role = new URLSearchParams(location.search).get("role");
    if (role) localStorage.setItem("arco_role", role);
    else role = localStorage.getItem("arco_role") || (localStorage.getItem("arco_owner") === "1" ? "owner" : null);
  } catch (e) {}
  if (role !== "owner" && role !== "admin") return;
  var owner = role === "owner";

  var ADMIN = [["🗓 Rejalar", "rejalar"], ["🏆 Top qidiruv", "top"]];
  var OWNER = [["📊 Statistika", "stats"], ["👥 Foydalanuvchilar", "users"], ["📨 Xabar yuborish", "xabar"],
    ["🎁 Konkurs", "konkurs"], ["💾 Zaxira", "backup"], ["🌅 Kun qo'shig'i", "kunqoshigi"],
    ["🛡 Adminlar", "admins"], ["🚫 Banlar", "banlar"]];

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function act(action) {
    var payload = { action: action };
    if (typeof send === "function") send(payload);
    else if (window.Telegram && Telegram.WebApp) Telegram.WebApp.sendData(JSON.stringify(payload));
  }
  function card(title) {
    var c = el("div", "card");
    c.appendChild(el("h2", "", title));
    return c;
  }
  function btn(text, fn, primary) {
    var b = el("button", primary ? "primary send" : "send", text);
    b.type = "button";
    b.addEventListener("click", fn);
    return b;
  }

  var screen = null;
  function build() {
    screen = el("div");
    screen.id = "adm";
    screen.hidden = true;

    var top = el("div", "adm-top");
    var back = el("button", "", "‹ Orqaga");
    back.type = "button";
    back.addEventListener("click", close);
    top.appendChild(back);
    top.appendChild(el("b", "", (owner ? "👑 Boshqaruv" : "🛡 Boshqaruv")));
    screen.appendChild(top);

    var c1 = card("📋 Amallar");
    var grid = el("div", "grid");
    (owner ? ADMIN.concat(OWNER) : ADMIN).forEach(function (it) {
      grid.appendChild(btn(it[0], function () { act(it[1]); }));
    });
    c1.appendChild(grid);
    c1.appendChild(el("p", "sub", "Javob botning chatida chiqadi."));
    screen.appendChild(c1);

    if (owner) {
      var c2 = card("🛡 Adminlarni boshqarish");
      var id = el("input");
      id.setAttribute("inputmode", "numeric");
      id.placeholder = "Telegram ID: 123456789";
      id.maxLength = 16;
      c2.appendChild(id);
      var row = el("div", "grid");
      row.style.marginTop = "10px";
      function manage(which) {
        var real = document.getElementById("adminId");
        if (!real) return;
        real.value = id.value.trim();
        document.getElementById(which).click();
      }
      row.appendChild(btn("➕ Admin qo'shish", function () { manage("addBtn"); }, true));
      row.appendChild(btn("➖ Admin olish", function () { manage("removeBtn"); }));
      c2.appendChild(row);
      screen.appendChild(c2);

      var c3 = card("🖼 Orqa fon");
      var row3 = el("div", "grid");
      row3.appendChild(btn("Rasm yuklash", function () { var b = document.getElementById("bgBtn"); if (b) b.click(); }));
      row3.appendChild(btn("Asl holatga", function () { var b = document.getElementById("bgReset"); if (b) b.click(); }));
      c3.appendChild(row3);
      c3.appendChild(el("p", "sub", "Tanlangan rasm faqat sizning telefoningizda ko'rinadi. Hamma uchun fon bg.js orqali o'zgaradi."));
      screen.appendChild(c3);
    }

    var c4 = card("🪟 Shaffoflik");
    var val = el("p", "sub");
    var range = el("input");
    range.type = "range";
    range.min = "5";
    range.max = "90";
    var cur = Math.round(((window.__arcoOp ? window.__arcoOp.get() : .25)) * 100);
    range.value = String(cur);
    function label() { val.textContent = "Shaffoflik: " + (100 - parseInt(range.value, 10)) + "%"; }
    label();
    range.addEventListener("input", function () {
      if (window.__arcoOp) window.__arcoOp.set(parseInt(range.value, 10) / 100);
      label();
    });
    c4.appendChild(range);
    c4.appendChild(val);
    var reset = btn("75% ga qaytarish", function () {
      range.value = "25";
      if (window.__arcoOp) window.__arcoOp.set(.25);
      label();
    });
    reset.style.marginTop = "6px";
    c4.appendChild(reset);
    screen.appendChild(c4);

    document.body.appendChild(screen);
  }
  function open() { if (!screen) build(); screen.hidden = false; document.body.style.overflow = "hidden"; }
  function close() { if (screen) screen.hidden = true; document.body.style.overflow = ""; }

  var g = el("button", "gadm", "⚙️");
  g.type = "button";
  g.setAttribute("aria-label", "Admin");
  g.addEventListener("click", open);
  document.body.appendChild(g);
})();
                    
