(function () {
  var SK = {
    ice: ["#c4d0de", "#2f3846", "#ffe28a", "#b8791a", "#ff4d5e", "#a50f27", "#0d1224"],
    gold: ["#fff3c4", "#8a5a10", "#fff0a0", "#d99a00", "#ffd34d", "#b36b00", "#1f1608"],
    neon: ["#ffd1e0", "#5a1230", "#ff5c8a", "#c2185b", "#ff2e63", "#8b0030", "#14050b"],
    emerald: ["#d6ffe9", "#1d4b34", "#8dffb8", "#1b8f5a", "#3ddc84", "#0a6b3a", "#07160e"],
    diamond: ["#ffffff", "#5f86c8", "#bfe0ff", "#4b86d6", "#8fd3ff", "#2b5fb8", "#0a1424"],
    cosmic: ["#e3d4ff", "#33286a", "#c18bff", "#5a2db0", "#ff6bf0", "#5b1fb3", "#0a0620"],
    ruby: ["#ffd1d6", "#4a0a16", "#ffb3b8", "#c4122b", "#ff5a6a", "#8f0f22", "#1a0509"],
    aurora: ["#c9fff1", "#0d4a47", "#7dffd8", "#13a08a", "#58ffc4", "#2b6fd6", "#04141a"],
    sunset: ["#ffe2c4", "#6a2a10", "#ffcf7a", "#e0701a", "#ff8a3d", "#c4285e", "#1c0a10"],
    obsidian: ["#9aa0b4", "#14161f", "#c9ced9", "#4a4f60", "#b7bcc9", "#3a3f50", "#050508"]
  };
  function flake(x, y, s, o) {
    var d = "";
    for (var a = 0; a < 3; a++) {
      var r = (a * 60 * Math.PI) / 180, dx = Math.cos(r) * s, dy = Math.sin(r) * s;
      d += "M" + (x - dx).toFixed(1) + " " + (y - dy).toFixed(1) + "L" + (x + dx).toFixed(1) + " " + (y + dy).toFixed(1);
      var bx = Math.cos(r) * s * .6, by = Math.sin(r) * s * .6, px = -Math.sin(r) * s * .3, py = Math.cos(r) * s * .3;
      [1, -1].forEach(function (k) {
        d += "M" + (x + k * bx).toFixed(1) + " " + (y + k * by).toFixed(1) + "l" + (k * bx * .3 + px).toFixed(1) + " " + (k * by * .3 + py).toFixed(1) +
          "M" + (x + k * bx).toFixed(1) + " " + (y + k * by).toFixed(1) + "l" + (k * bx * .3 - px).toFixed(1) + " " + (k * by * .3 - py).toFixed(1);
      });
    }
    return '<path d="' + d + '" stroke="#cfeaff" stroke-width="2" stroke-linecap="round" fill="none" opacity="' + o + '"/>';
  }
  function icicles() {
    var out = "";
    for (var a = 195; a <= 345; a += 9) {
      var r = (a * Math.PI) / 180, nx = 150 + Math.cos(r) * 144, ny = 150 - Math.sin(r) * 144, len = 14 + ((a * 7) % 22);
      out += '<path d="M' + (nx - 5).toFixed(1) + " " + (ny - 4).toFixed(1) + "L" + nx.toFixed(1) + " " + (ny + len).toFixed(1) + "L" + (nx + 5).toFixed(1) + " " + (ny - 4).toFixed(1) + 'Z" fill="#dff1ff" opacity=".9"/>';
    }
    return out;
  }
  function frost() {
    var o = '<path d="M16 100A148 148 0 0 1 284 100" fill="none" stroke="#f4fbff" stroke-width="7" stroke-linecap="round" opacity=".95"/>';
    for (var a = 28; a <= 152; a += 12) {
      var r = (a * Math.PI) / 180;
      o += '<circle cx="' + (150 + Math.cos(r) * 147).toFixed(1) + '" cy="' + (150 - Math.sin(r) * 147).toFixed(1) + '" r="' + (4 + (a % 4)) + '" fill="#f4fbff"/>';
    }
    return o;
  }
  window.COIN_VARS = function (id) {
    var p = SK[id] || SK.ice;
    return "--r1:" + p[0] + ";--r2:" + p[1] + ";--g1:" + p[2] + ";--g2:" + p[3] + ";--m1:" + p[4] + ";--m2:" + p[5] + ";--fc:" + p[6];
  };
  window.COIN_SVG = function () {
    var fl = flake(88, 118, 22, ".38") + flake(214, 104, 18, ".34") + flake(76, 196, 18, ".3") + flake(226, 200, 22, ".36") + flake(150, 72, 12, ".3") + flake(150, 238, 12, ".28");
    var txt = 'font-family="system-ui,Arial" font-weight="900" fill="#f6d77f" stroke="#4a2f05" stroke-width=".9"';
    return '<svg viewBox="0 0 300 330" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs>' +
      '<linearGradient id="cr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--r1)"/><stop offset=".5" style="stop-color:var(--r2)"/><stop offset="1" style="stop-color:var(--r1)"/></linearGradient>' +
      '<linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--g1)"/><stop offset="1" style="stop-color:var(--g2)"/></linearGradient>' +
      '<radialGradient id="cf" cx=".5" cy=".4" r=".7"><stop offset="0" style="stop-color:var(--fc)"/><stop offset="1" stop-color="#03040a"/></radialGradient>' +
      '<linearGradient id="cm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--m1)"/><stop offset="1" style="stop-color:var(--m2)"/></linearGradient>' +
      '<path id="ta" d="M 20 150 A 130 130 0 0 1 280 150"/><path id="tb" d="M 5 150 A 145 145 0 0 0 295 150"/></defs>' +
      icicles() +
      '<circle cx="150" cy="150" r="146" fill="url(#cr)"/><circle cx="150" cy="150" r="146" fill="none" stroke="#fff" stroke-opacity=".45" stroke-width="2"/>' +
      '<circle cx="150" cy="150" r="127" fill="url(#cg)" stroke="#5a3a08" stroke-width="2"/>' +
      '<circle cx="150" cy="150" r="118" fill="none" stroke="#ff2e4a" stroke-opacity=".35" stroke-width="9"/><circle cx="150" cy="150" r="118" fill="none" style="stroke:var(--m1)" stroke-width="2.5"/>' +
      '<circle cx="150" cy="150" r="111" fill="url(#cf)" stroke="#000" stroke-opacity=".6" stroke-width="3"/>' + frost() +
      '<text ' + txt + ' font-size="20" letter-spacing="10"><textPath href="#ta" startOffset="50%" text-anchor="middle">ARCO</textPath></text>' +
      '<text ' + txt + ' font-size="21" letter-spacing="10"><textPath href="#tb" startOffset="50%" text-anchor="middle">COIN</textPath></text>' +
      fl +
      '<polygon points="78,224 132,86 160,86 118,224" fill="url(#cm)"/><polygon points="160,86 188,86 222,224 182,224" style="fill:var(--m2)"/>' +
      '<polygon points="160,86 188,86 180,128 156,128" fill="#fff" opacity=".3"/><polygon points="132,86 160,86 142,132 122,170" fill="#fff" opacity=".25"/>' +
      '<polygon points="152,124 182,196 140,196" fill="#2a2e3a"/><polygon points="152,124 182,196 166,196" fill="#fff" opacity=".18"/>' +
      '<polygon points="112,178 190,178 198,204 104,204" fill="#14171f" opacity=".92"/><polygon points="112,178 190,178 184,186 118,186" fill="#fff" opacity=".35"/>' +
      '<g><ellipse cx="40" cy="150" rx="17" ry="7" fill="#2e8b3d" transform="rotate(-50 40 150)"/><ellipse cx="38" cy="166" rx="17" ry="7" fill="#37a24a" transform="rotate(30 38 166)"/><circle cx="42" cy="158" r="5" fill="#e8223a"/><circle cx="48" cy="153" r="4" fill="#ff4a5f"/>' +
      '<ellipse cx="260" cy="150" rx="17" ry="7" fill="#2e8b3d" transform="rotate(50 260 150)"/><ellipse cx="262" cy="166" rx="17" ry="7" fill="#37a24a" transform="rotate(-30 262 166)"/><circle cx="258" cy="158" r="5" fill="#e8223a"/><circle cx="252" cy="153" r="4" fill="#ff4a5f"/>' +
      '<circle cx="282" cy="196" r="7" fill="#ffd34d" stroke="#7a4d0a"/></g></svg>';
  };
  // qarag'ay shoxi + gulchambar
  window.DECO = function () {
    var o = "", cols = ["#ff3b4e", "#ffd34d", "#35d07f", "#58c4ff"], n = 0;
    for (var i = 0; i < 6; i++) {
      var ang = (12 + i * 14) * Math.PI / 180, L = 70 + (i % 3) * 22, dx = Math.cos(ang), dy = Math.sin(ang);
      o += '<line x1="0" y1="0" x2="' + (dx * L).toFixed(1) + '" y2="' + (dy * L).toFixed(1) + '" stroke="#1a4d2b" stroke-width="3"/>';
      for (var s = 8; s < L; s += 5) {
        var x = dx * s, y = dy * s, w = 15 - s / L * 7;
        o += '<path d="M' + x.toFixed(1) + " " + y.toFixed(1) + "l" + (dy * w + dx * 4).toFixed(1) + " " + (-dx * w + dy * 4).toFixed(1) + "M" + x.toFixed(1) + " " + y.toFixed(1) + "l" + (-dy * w + dx * 4).toFixed(1) + " " + (dx * w + dy * 4).toFixed(1) + '" stroke="' + (s % 10 ? "#2e8b4a" : "#1f6b3a") + '" stroke-width="2" stroke-linecap="round"/>';
      }
      if (i % 2 === 0) { var c = cols[n++ % 4]; o += '<circle cx="' + (dx * L * .7).toFixed(1) + '" cy="' + (dy * L * .7 + 6).toFixed(1) + '" r="3.2" fill="' + c + '" style="filter:drop-shadow(0 0 3px ' + c + ')"/>'; }
    }
    return '<svg viewBox="0 0 110 130" xmlns="http://www.w3.org/2000/svg">' + o + "</svg>";
  };
})();
