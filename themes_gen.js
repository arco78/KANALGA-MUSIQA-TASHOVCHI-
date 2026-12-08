window.ARCO_GEN = function (T) {
  var ADJ = "Silliq,Yorqin,Sokin,Tungi,Oltin,Kumush,Shirin,Sirli,Yengil,Chuqur,Nafis,Jozibali,Sof,Tiniq,Iliq,Salqin,Porloq,Mayin,Baland,Zarhal,Noyob,Ajoyib,Go'zal,Bahaybat,Charaqlagan,Xushbo'y,Rangin,Jonli,Tezkor,Mard,Nurli,Daydil,Ravshan,Shaffof,Qadimiy,Zamonaviy,Sehrli,Samoviy,Yashirin,Mag'rur".split(",");
  var NOUN = "Tong,Shom,Tun,Bahor,Yoz,Kuz,Qish,Dengiz,Tog',Cho'l,O'rmon,Daryo,Ko'l,Osmon,Yulduz,Oy,Quyosh,Bulut,Yomg'ir,Shamol,Olov,Muz,Gul,Bog',Vodiy,Sahro,Orol,Soy,Chashma,Qum,Tosh,Bayroq,Sayohat,Orzu,Ertak,Kuy,Navo,Raqs,Sado,Nur,Soya,Iz".split(",");
  var FXL = ["orb", "aur", "star", "shim", "pls", "orb+shim", "aur+orb", "star+orb", "snow", "snow+star", "aur+pls", "orb+pls"];
  var FONTS = ["Inter", "Poppins", "Syne", "Playfair Display", "Orbitron"];
  function hx(h, s, l) {
    s /= 100; l /= 100;
    var a = s * Math.min(l, 1 - l);
    function f(n) { var k = (n + h / 30) % 12, c = l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)); return ("0" + Math.round(255 * c).toString(16)).slice(-2); }
    return "#" + f(0) + f(8) + f(4);
  }
  for (var k = 0; k < 1600; k++) {
    var h = (k * 137.508) % 360, h2 = (h + 30 + (k % 5) * 40) % 360, lt = k % 9 === 8;
    var fx = FXL[k % FXL.length];
    if (lt && fx.indexOf("snow") === 0) fx = "orb";
    T.push({
      n: ADJ[k % 40] + " " + NOUN[Math.floor(k / 40)], d: lt ? "yorug'" : "tungi",
      c: lt ? [hx(h, 70, 95), hx(h2, 70, 88), hx(h2, 75, 80)] : [hx(h, 60, 8), hx(h, 55, 18), hx(h2, 60, 32)],
      a: lt ? hx(h2, 75, 40) : hx(h2, 90, 68), a2: lt ? hx(h, 70, 55) : hx(h, 80, 46), light: lt, fx: fx, st: "g",
      font: FONTS[k % 5], g: (h < 20 || h >= 340) ? "r" : h < 70 ? "w" : h < 170 ? "g" : h < 260 ? "b" : "p",
      p: 40 + 10 * ((101 + k) % 9)
    });
  }
};
