(function () {
  var SK = {
    ice: ["#eaf6ff", "#7d93a8", "#ffe28a", "#b8791a", "#ff6b6b", "#b3122b", "#241620"],
    gold: ["#fff3c4", "#c58a1d", "#fff0a0", "#d99a00", "#ffd34d", "#b36b00", "#2a1c08"],
    neon: ["#ffd1e0", "#7a1d3a", "#ff5c8a", "#c2185b", "#ff2e63", "#8b0030", "#14050b"],
    emerald: ["#d6ffe9", "#2d6b4a", "#8dffb8", "#1b8f5a", "#3ddc84", "#0a6b3a", "#07160e"],
    diamond: ["#ffffff", "#8fb7ff", "#bfe0ff", "#4b86d6", "#8fd3ff", "#2b5fb8", "#0a1424"],
    cosmic: ["#e3d4ff", "#4a3a8a", "#c18bff", "#5a2db0", "#ff6bf0", "#5b1fb3", "#0a0620"]
  };
  function flake(x, y, s, o) {
    var d = "";
    for (var a = 0; a < 3; a++) {
      var r = (a * 60 * Math.PI) / 180, dx = Math.cos(r) * s, dy = Math.sin(r) * s;
      d += "M" + (x - dx).toFixed(1) + " " + (y - dy).toFixed(1) + "L" + (x + dx).toFixed(1) + " " + (y + dy).toFixed(1);
    }
    return '<path d="' + d + '" stroke="#bfe6ff" stroke-width="2" stroke-linecap="round" opacity="' + o + '"/>';
  }
  function icicles() {
    var out = "";
    for (var a = 200; a <= 340; a += 11) {
      var r = (a * Math.PI) / 180, nx = 150 + Math.cos(r) * 146, ny = 150 - Math.sin(r) * 146, len = 16 + ((a * 7) % 18);
      out += '<path d="M' + (nx - 5).toFixed(1) + " " + ny.toFixed(1) + "L" + nx.toFixed(1) + " " + (ny + len).toFixed(1) + "L" + (nx + 5).toFixed(1) + " " + ny.toFixed(1) + 'Z" fill="#eaf7ff" opacity=".92"/>';
    }
    return out;
  }
  window.COIN_VARS = function (id) {
    var p = SK[id] || SK.ice;
    return "--r1:" + p[0] + ";--r2:" + p[1] + ";--g1:" + p[2] + ";--g2:" + p[3] + ";--m1:" + p[4] + ";--m2:" + p[5] + ";--fc:" + p[6];
  };
  window.COIN_SVG = function () {
    var fl = flake(80, 120, 12, ".55") + flake(222, 110, 10, ".5") + flake(70, 190, 9, ".45") + flake(235, 195, 12, ".55") + flake(150, 70, 8, ".4") + flake(150, 232, 9, ".4");
    return '<svg viewBox="0 0 300 330" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs>' +
      '<linearGradient id="cr" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--r1)"/><stop offset=".55" style="stop-color:var(--r2)"/><stop offset="1" style="stop-color:var(--r1)"/></linearGradient>' +
      '<linearGradient id="cg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--g1)"/><stop offset="1" style="stop-color:var(--g2)"/></linearGradient>' +
      '<radialGradient id="cf" cx=".5" cy=".4" r=".7"><stop offset="0" style="stop-color:var(--fc)"/><stop offset="1" stop-color="#050308"/></radialGradient>' +
      '<linearGradient id="cm" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--m1)"/><stop offset="1" style="stop-color:var(--m2)"/></linearGradient>' +
      '<path id="ta" d="M 36 150 A 114 114 0 0 1 264 150"/><path id="tb" d="M 26 150 A 124 124 0 0 0 274 150"/></defs>' +
      icicles() +
      '<circle cx="150" cy="150" r="146" fill="url(#cr)"/><circle cx="150" cy="150" r="146" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="2"/>' +
      '<circle cx="150" cy="150" r="128" fill="url(#cg)"/><circle cx="150" cy="150" r="117" fill="url(#cf)" stroke="#000" stroke-opacity=".5" stroke-width="3"/>' +
      '<text font-family="system-ui,Arial" font-weight="900" font-size="25" letter-spacing="9" fill="#fff3c9" stroke="#7a4d0a" stroke-width=".8"><textPath href="#ta" startOffset="50%" text-anchor="middle">ARCO</textPath></text>' +
      '<text font-family="system-ui,Arial" font-weight="900" font-size="24" letter-spacing="8" fill="#fff3c9" stroke="#7a4d0a" stroke-width=".8"><textPath href="#tb" startOffset="50%" text-anchor="middle" dominant-baseline="hanging">COIN</textPath></text>' +
      fl +
      '<polygon points="82,222 134,88 160,88 120,222" fill="url(#cm)"/><polygon points="160,88 186,88 218,222 178,222" fill="#6b0f22" style="fill:var(--m2)"/>' +
      '<polygon points="160,88 186,88 178,126 154,126" fill="#fff" opacity=".28"/><polygon points="116,176 184,176 192,200 108,200" fill="#20242e"/>' +
      '<polygon points="116,176 184,176 178,184 122,184" fill="#fff" opacity=".35"/><polygon points="134,88 160,88 142,132 124,160" fill="#fff" opacity=".22"/>' +
      '<g><ellipse cx="86" cy="236" rx="15" ry="7" fill="#2e8b3d" transform="rotate(-25 86 236)"/><ellipse cx="104" cy="242" rx="15" ry="7" fill="#37a24a" transform="rotate(15 104 242)"/>' +
      '<circle cx="96" cy="238" r="5" fill="#e8223a"/><circle cx="104" cy="234" r="4" fill="#ff4a5f"/>' +
      '<ellipse cx="214" cy="236" rx="15" ry="7" fill="#2e8b3d" transform="rotate(25 214 236)"/><ellipse cx="196" cy="242" rx="15" ry="7" fill="#37a24a" transform="rotate(-15 196 242)"/>' +
      '<circle cx="204" cy="238" r="5" fill="#e8223a"/><circle cx="196" cy="234" r="4" fill="#ff4a5f"/></g></svg>';
  };
})();
