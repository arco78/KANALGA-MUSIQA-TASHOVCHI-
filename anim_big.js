(function () {
  var AN = window.ARCO_A;
  if (!AN) return;
  var HN = ["Qizil", "To'q sariq", "Sariq", "Lime", "Yashil", "Zumrad", "Fayruza", "Moviy", "Ko'k", "Binafsha", "Pushti", "Atirgul"];
  var SK = ("💎 👑 🔥 ⭐ 🌟 ✨ 💫 🎵 🎶 🎧 🎸 🎹 🎤 🥁 🎷 🎺 🪩 💿 📀 🎬 🍀 🌈 🌸 🌺 🌹 🌻 🍒 🍓 🍑 🍉 🍇 🦋 🐉 🦄 🐱 🐶 🐼 🦊 🐯 🦁 🐧 🕊️ 🪽 ❄️ ⛄ 🎄 🎁 🎅 🔔 🕯️ " +
    "🧸 🎈 🎉 🎊 🏆 🥇 🚀 🛸 🌙 ☀️ ⚡ 🌊 🍁 🍃 🌵 🍭 🍩 🍪 🍦 🍕 🍔 🥂 🍾 💖 💜 💙 💚 💛 🧡 🤍 🖤 💋 👀 🫶 🙌 👏 🤩 😎 🥳 😍 🤑 🪙 💰 💸 🔮 🧿 🪄 🎯 🎲 🎮 🕹️ 🏀 ⚽ 🏐").split(" ").slice(0, 100);
  var MN = ["Yog'ilish", "Ko'tarilish", "Suzish", "Tebranish", "Yaltirash"];
  AN.types.push(["sk", "Stikerlar", "✨"]);
  var T0 = AN.types.length - 1, SM = [.5, .75, 1, 1.4, 2], CM = [.6, 1, 1.6], ZM = [.8, 1, 1.4];
  for (var k = 0; k < 4900; k++) {
    var ty = AN.types[k % 10], j = Math.floor(k / 10), hue = (j * 47 + Math.floor(j / 360) * 13) % 360;
    AN.list.push({ t: ty[0], n: ty[1] + " · " + HN[Math.floor(hue / 30)] + " " + (k + 1), d: ty[1], icon: ty[2], c: 0, hue: hue, e: j % 6,
      cm: CM[Math.floor(j / 5) % 3], sm: SM[j % 5], zm: ZM[Math.floor(j / 15) % 3], id: 20001 + k });
  }
  for (var q = 0; q < 5000; q++) {
    var em = SK[q % 100], m = Math.floor(q / 100) % 5, c = Math.floor(q / 500);
    AN.list.push({ t: "sk", n: em + " " + MN[m] + " " + (q + 1), d: "Premium stiker", icon: em, emo: em, m: m, sz: c % 2 ? 1.5 : 1,
      cm: [.5, .8, 1, 1.4, 2][Math.floor(c / 2)], sm: 1 + (c % 3) * .3, zm: 1, id: 30001 + q });
  }
  var saved = -1;
  try { saved = parseInt(localStorage.getItem("arco_anim") || "-1", 10); } catch (e) {}
  if (saved >= 100 && saved < AN.list.length) AN.start(saved);
})();
