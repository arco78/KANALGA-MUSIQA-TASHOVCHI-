(function () {
  var ADJ = ["Nur", "Tun", "Shafaq", "Ipak", "Muz", "Cho'g'", "Bulut", "Yulduz", "Shabada", "Tuman", "Bahor", "Kuz", "Qish", "Yoz", "Tong", "Oqshom", "Kumush", "Oltin", "Billur", "Marjon",
    "Zangori", "Sehr", "Jilo", "Sirli", "Sokin", "Olov", "Dengiz", "Cho'l", "Tog'", "O'rmon", "Vodiy", "Samo", "Oy", "Quyosh", "Chaqmoq", "Yomg'ir", "Qor", "Shamol", "Gul", "Meva"];
  var NOUN = ["Neon", "Glass", "Velvet", "Aura", "Pulse", "Wave", "Dream", "Spark", "Bloom", "Drift", "Haze", "Flame", "Echo", "Prism", "Orbit", "Nova", "Mist", "Frost", "Ember", "Lumen",
    "Mirage", "Cosmos", "Opal", "Onyx", "Jade", "Amber", "Coral", "Pearl", "Ruby", "Topaz", "Quartz", "Satin", "Silk", "Chroma", "Vivid", "Dusk", "Dawn", "Zenith", "Rhythm", "Beat"];
  var FX = ["orb", "aur", "shim", "pls", "star", "orb+pls", "aur+star", "shim+orb", "star+orb", "snow+shim", "lite+star", "aur+orb"];
  var FONTS = ["Inter", "Poppins", "Syne", "Orbitron", "Playfair Display", "Space Mono"];
  var ROMAN = ["", " II", " III", " IV", " V", " VI", " VII", " VIII", " IX", " X"];
  function hsl(h, s, l) { return "hsl(" + Math.round(((h % 360) + 360) % 360) + "," + Math.round(s) + "%," + Math.round(l) + "%)"; }
  function hex(h, s, l) {
    h = ((h % 360) + 360) % 360; s /= 100; l /= 100;
    var a = s * Math.min(l, 1 - l), f = function (n) { var k = (n + h / 30) % 12, c = l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)); return ("0" + Math.round(255 * c).toString(16)).slice(-2); };
    return "#" + f(0) + f(8) + f(4);
  }
  function grp(h) { h = ((h % 360) + 360) % 360; return h < 20 || h >= 330 ? "r" : h < 70 ? "w" : h < 170 ? "g" : h < 255 ? "b" : h < 330 ? "p" : "n"; }
  window.ARCO_BIG = function (T) {
    var seed = 20260101;
    function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
    for (var k = 0; k < 8099; k++) {
      var id = 10001 + k, h = (k * 137.508 + rnd() * 40) % 360, sat = 55 + rnd() * 40, light = k % 17 === 16, ag = h + 25 + rnd() * 50;
      var c1, c2, c3, ac, ac2;
      if (light) { c1 = hex(h, 85, 97); c2 = hex(h, 80, 88); c3 = hex(h + 10, 75, 76); ac = hex(h, 80, 40); ac2 = hex(ag, 70, 50); }
      else { c1 = hex(h, sat, 5 + rnd() * 4); c2 = hex(h + 8, sat, 15 + rnd() * 7); c3 = hex(ag, sat, 28 + rnd() * 14); ac = hex(h, 95, 70 + rnd() * 6); ac2 = hex(ag, 90, 56); }
      var ai = k % ADJ.length, ni = Math.floor(k / ADJ.length) % NOUN.length, rep = Math.floor(k / (ADJ.length * NOUN.length));
      T.push({ n: ADJ[ai] + " " + NOUN[ni] + ROMAN[rep % 10] + (rep >= 10 ? " " + rep : ""), d: "ARCO #" + (k + 1), c: [c1, c2, c3], a: ac, a2: ac2, light: light,
        fx: FX[(k * 7 + ai) % FX.length], st: ["g", "g", "n", "o", "g"][k % 5], font: FONTS[(k + ni) % 6], g: grp(h), p: 50 + 10 * (id % 8), id: id });
    }
  };
})();
