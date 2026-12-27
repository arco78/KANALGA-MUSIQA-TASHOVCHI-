# ARCO Coin v2.9 — Uptodown'ga Yuklash Yo'riqnomasi

Uptodown'ga yuklash uchun **imzolangan Release APK (`arco-coin-release.apk`)** tayyor! (App Store emas — bepul va tez tasdiqlanadi!)

## 1-qadam: Release APK'ni olish
1. GitHub repozitoriyangiz (`arco78/KANALGA-MUSIQA-TASHOVCHI-`) ga yangi fayllarni yuklang.
2. **Actions → Build ARCO Coin APK (Uptodown Release) → Run workflow** ni bosing.
3. 3–5 daqiqada **Releases → latest** ichida:
   - **`arco-coin-release.apk`** (Uptodown'ga yuklanadigan rasmiy imzolangan Release APK, `versionCode 53`, `versionName 2.9.0`, `uz.arcocoin.app`)
   - **`arco-coin.apk`** (xuddi shu fayl — eski havolalar ham ishlashi uchun!)
4. **JUDA MUHIM (bitta marta qilasiz):** Actions sahifasidan **`arco-release-keystore-BACKUP-THIS`** faylini yuklab oling va o'zingizda saqlang! Uptodown keyingi yangilanishlarda **aynan shu kalit** bilan imzolangan APK talab qiladi.
   - Xohlasangiz keyinchalik GitHub **Settings → Secrets** ga qo'shing:
     - `ANDROID_KEYSTORE_BASE64` (`base64 -w0 arco-release.jks`)
     - `ANDROID_KEYSTORE_PASSWORD` (`ArcoRelease2026!`)
     - `ANDROID_KEY_ALIAS` (`arcocoin`)
     - `ANDROID_KEY_PASSWORD` (`ArcoRelease2026!`)

## 2-qadam: Uptodown Developer Console'da yuklash
1. Saytga kiring: **`https://developers.uptodown.com`**
2. Bepul ro'yxatdan o'ting (`arcopubgm@gmail.com`).
3. **Add new app / Yangi ilova qo'shish** tugmasini bosing.
4. Quyidagilarni to'ldiring:
   - **Platform:** Android *(xohlasangiz Windows uchun `arco-coin.exe` ni ham alohida qo'shishingiz mumkin!)*
   - **Package Name:** `uz.arcocoin.app`
   - **App Name:** `ARCO Coin`
   - **Category:** `Games → Casual` (yoki `Simulation`)
   - **Icon (512×512 PNG):** arxivdagi `icon-512x512.png`
   - **Screenshots:** kamida 3–4 ta telefon skrinshoti (Bosh ekran, Top Reyting, Inferno Dragon temasi, Yangi Yil Katta Baraban)
   - **APK File:** `arco-coin-release.apk`
   - **Version:** `2.9.0` (`versionCode: 53`)
   - **Privacy Policy URL:** `https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/download.html`

## 3-qadam: Tayyor tavsif (nusxa olib joylang!)
**Qisqa tavsif (EN):**
`Tap, unlock stunning live Liquid Glass themes, join the 15s New Year Wheel & climb the live global leaderboard!`

**To'liq tavsif (UZ / EN):**
`ARCO Coin v2.9 — ultra-clean Liquid Glass dizaynidagi zamonaviy klik-o'yin! Tanga yig'ing, jonli temalarni (shu jumladan olovli Inferno Dragon temasini) oching, klanlarga qo'shiling, jonli Top reytingda bellashing va 15 sekundli Yangi Yil Katta Baraban o'yinida qatnashing. (ARCO Coin virtual ballari faqat o'yin ichidagi ko'ngilochar reyting va bezaklar uchun mo'ljallangan.)`

## 4-qadam: Tasdiqlanish muddati
- Uptodown APK'ni virus-skanerdan o'tkazib **1–3 kun ichida** bepul chiqaradi!
- Keyinchalik yangi `index.html` ni GitHub'ga yuklasangiz **o'yin ichidagi barcha o'zgarishlar foydalanuvchilarda srazu yangilanadi!**
