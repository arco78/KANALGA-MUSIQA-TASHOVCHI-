# ARCO Coin — Barcha Qurilmalarga Chiqarish (Android, iOS, Windows, macOS, Linux, AirPods)

Arxiv ichida **2 ta tayyor GitHub Actions workflow** bor:
1. **`.github/workflows/build-apk.yml`** → Android **`arco-coin.apk`**
2. **`.github/workflows/build-desktop.yml`** → Kompyuter va Noutbuklar uchun:
   - **Windows**: `ARCO-Coin-Setup.exe`
   - **macOS**: `ARCO-Coin.dmg`
   - **Linux**: `ARCO-Coin.AppImage`

## 1. GitHub'da tayyor fayllarni chiqarish
1. ZIP ichidagi **hamma fayl va papkalarni** (`index.html`, `download.html`, `assets/`, `.github/`, `manifest.webmanifest`, `sw.js`, `pwa-*.png`, `apple-touch-icon.png`, `robots.txt`, `sitemap.xml`) GitHub repongizga (`arco78/KANALGA-MUSIQA-TASHOVCHI-`) yuklang.
2. GitHub → **Actions** bo'limiga kiring:
   - **`Build ARCO Coin APK`** → **Run workflow** (Android `.apk` chiqadi).
   - **`Build ARCO Coin Desktop`** → **Run workflow** (Windows `.exe`, macOS `.dmg`, Linux `.AppImage` chiqadi).
3. Barcha fayllar avtomatik **Releases → Latest** sahifasiga joylanadi!

## 2. iPhone / iPad (iOS)
- Safari orqali ochib **Ulashish → Ekraningizga qo'shish** bosilsa to'liq ekran ilova bo'lib o'rnatiladi (App Store to'lovisiz!).
- Alohida App Store / TestFlight `.ipa` fayl esa Apple Developer pulli akkaunti va macOS/Xcode talab qiladi.

## 3. AirPods haqida (ochiq ma'lumot)
- AirPods'da ekran va OS bo'lmagani uchun ilova to'g'ridan-to'g'ri AirPods ichiga o'rnatilmaydi.
- **Lekin MediaSession API qo'shildi:** AirPods bilan iPhone/iPad/Mac/Android/Windows ga ulanganda quloqchinni bosib musiqani yoqish/o'chirish (Play/Pause) va qulf ekranida **ARCO Coin** boshqaruvi ishlaydi!

## 4. Login / Parol, Avto Obnovleniya va Offlayn rejim (v48)
- **Login / Parol:** APK, Web va Desktop ilovaga birinchi kirishda login va parol so'raladi. O'yinchilar **Telegram → `@musiqatashabot` → Ilova → `Profilim`** bo'limidan o'z loginini ko'rib parol yaratadi (Owner uchun `@ra1kxim` / `6546431946` tayyor turadi).
- **Telegram Top & Rasm sinxron:** Ilovada yig'ilgan tangalar avtomatik Telegram **Top Reyting**ida ham ko'rinadi va o'yinchining Telegram profil rasmi olinadi.
- **Avto Obnovleniya:** Owner Panel → **Umumiy** → **Ilova Versiyasi & Obnovleniya** dan yangi versiya e'lon qilinganda barcha foydalanuvchilarda kirishda **`Obnovleniya qilish`** oynasi chiqib `download.html` ga olib boradi.
- **Offlayn rejim:** Internet o'chganda faqat **Coin, Top Reyting va Profil** ishlaydi; qolgan barcha bo'limlar (ARCO Watch, Boost, Earn, Friends, Tema/Bank/Hub va h.k.) internet yoqilganda ochiladi.

## 5. Google'da `"arcoin skachat"` deb chiqishi uchun
1. GitHub → **Settings → Pages** da `main` branch va `/ (root)` ni yoqing.
2. **Google Search Console** ga `https://arco78.github.io/KANALGA-MUSIQA-TASHOVCHI-/` ni qo'shing.
3. **Sitemaps** ga `sitemap.xml` ni yuboring va `/` hamda `/download.html` ga **Request Indexing** bosing.
