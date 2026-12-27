# ARCO Coin — iOS (.IPA), Android (.APK) va Windows (.EXE) yo'riqnoma

## 1. GitHub'ga yuklash (srazu hammasi yangilanadi!)
Ushbu arxivdagi fayllarni GitHub repozitoriyangizga (`arco78/KANALGA-MUSIQA-TASHOVCHI-`) yuklang:
- `index.html` (1:1 Liquid Glass Top Reyting + jonli IPA/APK/EXE yangilanish!)
- `download.html` (iPhone 90% foydalanuvchilar uchun .IPA va Safari tugmalari)
- `sw.js` (`cache: 'no-store'` — yangilanish srazu ko'rinadi)
- `.github/workflows/build-ios-ipa.yml` (iPhone uchun **arco-coin.ipa** yasaydi!)
- `.github/workflows/build-apk.yml` (Android uchun **arco-coin.apk** yasaydi!)
- `.github/workflows/build-desktop.yml` (Windows uchun **arco-coin.exe** yasaydi!)

## 2. Srazu yangilanish qanday ishlaydi?
- Endi uchala ilova ham (`arco-coin.ipa`, `arco-coin.apk`, `arco-coin.exe`) **to'g'ridan-to'g'ri GitHub Pages'dan jonli ochiladi** (internet o'chsa zaxira fayl ochiladi).
- Shuning uchun GitHub'ga yangi `index.html` yuklasangiz **IPA, APK va EXE ilovalarining barchasida srazu ko'rinadi!**
- Yangi `.ipa` / `.apk` / `.exe` fayl chiqarganda botda `/setver 52` yuborsangiz — **faqat IPA, APK va EXE ilovalarida** yangilanish oynasi chiqadi (Telegram bot va oddiy brauzerda chiqmaydi!).

## 3. iPhone / iPad (90% foydalanuvchilar) uchun o'rnatish:
### A) Eng tez usul (kompyutersiz, 3 soniya):
1. iPhone'da **Safari** bilan `https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/download.html` ni oching.
2. **Ulashish (↑)** tugmasini bosing → **Ekraningizga qo'shish (Add to Home Screen)**.
3. Tayyor! To'liq ekran ilova bo'lib ochiladi.

### B) Alohida `.ipa` fayl (imzosiz sideload):
1. GitHub repoda **Actions → Build ARCO Coin iOS IPA → Run workflow** tugmasini bosing (yoki `main` ga push qilinganida o'zi boshlanadi).
2. 3–5 daqiqada **Releases → latest** ichida `arco-coin.ipa` tayyor bo'ladi!
3. iPhone'ga **AltStore**, **Sideloadly** (Windows/Mac), **Scarlet** yoki **TrollStore** orqali o'rnating.
