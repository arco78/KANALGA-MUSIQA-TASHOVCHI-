# ARCO Coin — iOS .IPA Tuzatildi + App Store Qo'llanma

## 1. Nima uchun oldingi `.ipa` ishlamayotgandi?
1. **Xcode / Capacitor mosligi:** Yangi Capacitor 7/8 SwiftPM bilan `App.xcworkspace` yaratmasligi sababli build yiqilayotgandi. Endi **barqaror Capacitor 6** + `macos-15` + avtomatik `workspace / project` aniqlash qo'shildi.
2. **Shaffof 1024×1024 ikonka:** Apple/Sideloadly alpha-kanalli PNG ikonkalarini rad etadi — endi `sips` bilan **100% qattiq RGB 1024×1024 PNG** ga o'tkaziladi.
3. **`Payload/App.app` ZIP tuzilmasi:** Endi eski `_CodeSignature` tozalanadi, `-destination 'generic/platform=iOS'` ishlatiladi va `zip -r -y` bilan symlink'lar buzilmaydi.
4. **GitHub Release to'qnashuvi:** Endi `gh release upload latest arco-coin.ipa --clobber` bilan boshqa platforma build'lari bilan to'qnashmaydi.

## 2. Sideload `.ipa` (bepul, Apple Developer'siz)
- GitHub → **Actions → Build ARCO Coin iOS IPA → Run workflow** ni bosing.
- 3–5 daqiqada **Releases → latest** ichida ishlaydigan `arco-coin.ipa` tayyor bo'ladi!
- iPhone'ga o'rnatish: **AltStore**, **Sideloadly** (Windows/Mac), **Scarlet** yoki **TrollStore**.
- *Eslatma:* imzosiz `.ipa` ni Safari'dan bosib to'g'ridan-to'g'ri o'rnatib bo'lmaydi — Apple faqat imzolangan App Store yoki AltStore/Sideloadly orqali o'rnatishga ruxsat beradi.

## 3. Rasmiy App Store'ga chiqarish (Apple Developer $99/yil)
App Store Connect'ga yuborish uchun `.github/workflows/build-ios-appstore.yml` tayyorlab qo'ydim!
1. Apple Developer hisobingiz tasdiqlangach, **Settings → Secrets and variables → Actions** ga quyidagilarni qo'shing:
   - `APPLE_CERTIFICATE_P12_BASE64`
   - `APPLE_CERTIFICATE_PASSWORD`
   - `APPLE_PROVISIONING_PROFILE_BASE64`
   - `APPLE_TEAM_ID`
   - `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8_CONTENT`
2. **Actions → Build & Upload ARCO Coin to App Store Connect → Run workflow** ni bosing.
3. Build **TestFlight → App Store Connect** ga o'zi yuklanadi!
4. **Muhim (Apple rad etmasligi uchun — Guideline 4.2):**
   - `build-ios-appstore.yml` da barcha fayllar **ilova ichida lokal (`www/`)** joylashtirilgan (faqat tashqi sayt ochadigan oddiy WebView bo'lmasligi uchun).
   - App Store Review izohida demo akkaunt va o'yin maqsadini (tanga yig'ish, temalar, do'stlar, kunlik/Yangi Yil baraban o'yini) tushuntiring.
   - Real pul / kripto va'da qilmang — `$ARCO` ni **faqat o'yin ichidagi virtual ball** deb yozing.
   - Tashqi Telegram Stars to'lov havolalarini App Store build'ida yashirib qo'yish tavsiya etiladi (Apple **Guideline 3.1.1 In-App Purchase** qoidasi).
