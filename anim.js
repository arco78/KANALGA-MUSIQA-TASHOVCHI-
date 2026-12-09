(function () {
  var TYPES = [["snow", "Qor", "❄️"], ["rain", "Yomg'ir", "🌧️"], ["heart", "Yurakchalar", "❤️"], ["star", "Yulduzlar", "⭐"], ["bubble", "Pufakchalar", "🫧"],
    ["conf", "Konfetti", "🎊"], ["fly", "Olovpardalar", "✨"], ["leaf", "Barglar", "🍂"], ["aur", "Shimol nuri", "🌌"], ["note", "Notalar", "🎵"]];
  var VARS = [["Klassik", 0, 1, 1, 1], ["Oltin", 1, 1, 1, 1], ["Pushti", 2, 1, 1, 1], ["Ko'k", 3, 1, 1, 1], ["Yashil", 4, 1, 1, 1],
    ["Binafsha", 5, 1, 1, 1], ["Tez", 0, 1, 2.2, 1], ["Sekin", 0, 1, .45, 1.1], ["Quyuq", 0, 2, 1, .8], ["Yirik", 0, .6, .8, 1.8]];
  var PAL = [null, ["#ffd700", "#ffec99"], ["#ff7ab8", "#ffc2dd"], ["#6cb6ff", "#b9dcff"], ["#59e08a", "#b6f5c9"], ["#b388ff", "#dcc8ff"]];
  var BASE = { snow: ["#ffffff"], rain: ["#9fd0ff"], star: ["#ffffff", "#ffe9a8"], bubble: ["#9fe8ff"], conf: ["#ff4d6d", "#ffd166", "#06d6a0", "#4cc9f0", "#b388ff"], fly: ["#d4ff5a"], aur: ["#4dffb4", "#8a7bff"] };
  var EMO = { heart: ["❤️", "💛", "💖", "💙", "💚", "💜"], note: ["♪", "♫", "🎵", "🎶", "🎼", "🎸"], leaf: ["🍂", "🍁", "🌸", "💧", "🍀", "🍇"] };
  var CNT = { snow: 60, rain: 70, star: 50, heart: 26, bubble: 26, conf: 40, fly: 26, leaf: 26, aur: 3, note: 26 };
  var SPD = { snow: 1, rain: 7, star: 1, heart: .8, bubble: .7, conf: 2, fly: .6, leaf: 1.2, aur: 1, note: .8 };
  var list = [];
  TYPES.forEach(function (t) {
    VARS.forEach(function (v) { list.push({ t: t[0], n: t[1] + " · " + v[0], d: t[1], icon: t[2], c: v[1], cm: v[2], sm: v[3], zm: v[4] }); });
  });
  var cv = null, raf = 0;
  function stop() { cancelAnimationFrame(raf); if (cv) { cv.remove(); cv = null; } }
  function start(i) {
    stop();
    var A = list[i];
    if (!A || (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)) return;
    cv = document.createElement("canvas"); cv.id = "anim100";
    cv.style.cssText = "position:fixed;inset:0;width:100%;height:100%;z-index:96;pointer-events:none";
    document.body.appendChild(cv);
    var c = cv.getContext("2d"), dpr = Math.min(window.devicePixelRatio || 1, 2), w = 0, h = 0;
    function size() { w = innerWidth; h = innerHeight; cv.width = w * dpr; cv.height = h * dpr; c.setTransform(dpr, 0, 0, dpr, 0, 0); }
    size(); addEventListener("resize", size);
    var cols = A.hue != null ? ["hsl(" + A.hue + ",90%,68%)", "hsl(" + ((A.hue + 35) % 360) + ",92%,80%)"] : A.c > 0 ? PAL[A.c] : (BASE[A.t] || ["#fff"]),
      emo = A.t === "sk" ? A.emo : EMO[A.t] ? EMO[A.t][A.hue != null ? (A.e || 0) : A.c] : null;
    var n = Math.min(160, Math.round((CNT[A.t] || 22) * A.cm * (w * h > 500000 ? 1 : .7))), ps = [], t0 = 0;
    for (var k = 0; k < n; k++) {
      ps.push({ x: Math.random() * w, y: Math.random() * h, d: Math.random() * 6.28, s: .004 + Math.random() * .012, ph: Math.random() * 6.28,
        z: (.6 + Math.random() * .9) * A.zm, v: (.5 + Math.random()) * (SPD[A.t] || .9) * A.sm, col: cols[k % cols.length] });
    }
    function draw(ms) {
      raf = requestAnimationFrame(draw);
      if (document.hidden) return;
      c.clearRect(0, 0, w, h);
      var T = A.t;
      if (T === "aur") {
        c.save(); c.lineCap = "round";
        for (var b = 0; b < 3; b++) {
          c.beginPath();
          for (var x = 0; x <= w; x += 12) {
            var y = h * (.2 + .13 * b) + Math.sin(x / w * 5 + ms * .0004 * A.sm + b * 2) * h * .06 * A.zm;
            if (x) c.lineTo(x, y); else c.moveTo(x, y);
          }
          c.strokeStyle = cols[b % cols.length]; c.globalAlpha = .22; c.lineWidth = 46 + b * 14; c.shadowColor = cols[b % cols.length]; c.shadowBlur = 40; c.stroke();
        }
        c.restore(); return;
      }
      for (var j = 0; j < ps.length; j++) {
        var p = ps[j];
        p.d += p.s;
        if (T === "sk") {
          var M = A.m;
          if (M === 0) { p.y += p.v; p.x += Math.sin(p.d) * .5; } else if (M === 1) { p.y -= p.v; p.x += Math.sin(p.d) * .6; }
          else if (M === 2) { p.x += Math.cos(p.d * 2) * p.v * .8; p.y += Math.sin(p.d * 1.7) * p.v * .8; }
          else if (M === 3) { p.x += Math.sin(p.d * 2) * 1.6; p.y += p.v * .3; }
        } else if (T === "snow" || T === "leaf" || T === "conf") { p.y += p.v; p.x += Math.sin(p.d) * (T === "conf" ? 1.2 : .6); }
        else if (T === "rain") { p.y += p.v * 1.6; p.x += p.v * .25; }
        else if (T === "heart" || T === "note" || T === "bubble") { p.y -= p.v; p.x += Math.sin(p.d) * .7; }
        else if (T === "fly") { p.x += Math.cos(p.d * 3) * p.v; p.y += Math.sin(p.d * 2.3) * p.v; }
        if (p.y > h + 30) { p.y = -20; p.x = Math.random() * w; }
        if (p.y < -30) { p.y = h + 20; p.x = Math.random() * w; }
        if (p.x > w + 30) p.x = -20; if (p.x < -30) p.x = w + 20;
        c.globalAlpha = 1;
        if (T === "snow") { c.globalAlpha = .45 + p.z * .3; c.fillStyle = p.col; c.beginPath(); c.arc(p.x, p.y, 1.2 + p.z * 1.6, 0, 6.2832); c.fill(); }
        else if (T === "rain") { c.globalAlpha = .55; c.strokeStyle = p.col; c.lineWidth = 1.2; c.beginPath(); c.moveTo(p.x, p.y); c.lineTo(p.x - p.v * .5 * p.z, p.y - 12 * p.z - p.v); c.stroke(); }
        else if (T === "star") { c.globalAlpha = .25 + .75 * Math.abs(Math.sin(ms * .001 * p.v + p.ph)); c.fillStyle = p.col; c.beginPath(); c.arc(p.x, p.y, .6 + p.z * 1.2, 0, 6.2832); c.fill(); }
        else if (T === "bubble") { c.globalAlpha = .55; c.strokeStyle = p.col; c.lineWidth = 1.4; c.beginPath(); c.arc(p.x, p.y, 3 + p.z * 6, 0, 6.2832); c.stroke(); }
        else if (T === "conf") { c.save(); c.translate(p.x, p.y); c.rotate(p.d * 3); c.fillStyle = p.col; c.globalAlpha = .85; c.fillRect(-3 * p.z, -2 * p.z, 6 * p.z, 4 * p.z); c.restore(); }
        else if (T === "fly") { var g = .25 + .75 * Math.abs(Math.sin(ms * .002 + p.ph)); c.globalAlpha = g; c.fillStyle = p.col; c.shadowColor = p.col; c.shadowBlur = 12; c.beginPath(); c.arc(p.x, p.y, 1.3 + p.z * 1.6, 0, 6.2832); c.fill(); c.shadowBlur = 0; }
        else { c.globalAlpha = T === "sk" && A.m === 4 ? .2 + .8 * Math.abs(Math.sin(ms * .0012 * p.v + p.ph)) : .9; c.font = Math.round((13 + p.z * 11) * (A.sz || 1)) + "px system-ui"; c.fillText(emo, p.x, p.y); }
      }
      c.globalAlpha = 1;
    }
    raf = requestAnimationFrame(draw);
  }
  window.ARCO_A = { list: list, types: TYPES, start: start, stop: stop };
  var saved = -1;
  try { saved = parseInt(localStorage.getItem("arco_anim") || "-1", 10); } catch (e) {}
  if (saved >= 0 && saved < list.length) start(saved);
})();
