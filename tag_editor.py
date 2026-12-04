import os
import requests
from mutagen.id3 import ID3, TIT2, TPE1, TALB, APIC, error


def edit_mp3_tags(
    mp3_path: str,
    title: str,
    artist: str,
    album: str = "Telegram Music Channel",
    cover_url: str | None = None,
    cover_local_path: str | None = None,
) -> str:
    try:
        audio = ID3(mp3_path)
    except error:
        audio = ID3()

    audio.delall("TIT2")
    audio.delall("TPE1")
    audio.delall("TALB")
    audio.delall("APIC")

    audio.add(TIT2(encoding=3, text=title))
    audio.add(TPE1(encoding=3, text=artist))
    audio.add(TALB(encoding=3, text=album))

    cover_bytes = None
    mime_type = "image/jpeg"

    if cover_local_path and os.path.exists(cover_local_path):
        with open(cover_local_path, "rb") as f:
            cover_bytes = f.read()
        if cover_local_path.lower().endswith(".png"):
            mime_type = "image/png"
    elif cover_url:
        try:
            resp = requests.get(cover_url, timeout=15)
            resp.raise_for_status()
            cover_bytes = resp.content
            content_type = resp.headers.get("Content-Type", "").lower()
            if "png" in content_type:
                mime_type = "image/png"
        except Exception as e:
            print(f"Muqova rasmini yuklashda xatolik: {e}")

    if cover_bytes:
        audio.add(
            APIC(
                encoding=3,
                mime=mime_type,
                type=3,
                desc="Cover",
                data=cover_bytes,
            )
        )

    audio.save(mp3_path, v2_version=3)
    return mp3_path
  
