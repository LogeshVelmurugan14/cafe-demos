"""Download free Unsplash photos once and save them as small WebP: python fetch_images.py"""
import io, pathlib, httpx
from PIL import Image

OUT = pathlib.Path(__file__).parent / "assets" / "img"
OUT.mkdir(parents=True, exist_ok=True)

# name: (unsplash photo id, width). Heroes are wide, cards are small.
PHOTOS = {
    "hero-interior-1": ("1567880905822-56f8e06fe630", 1600),
    "hero-interior-2": ("1521017432531-fbd92d768814", 1600),
    "hero-interior-3": ("1511081692775-05d0f180a065", 1600),
    "hero-barista": ("1532713107108-dfb5d8d2fc42", 1600),
    "hero-latte-art": ("1541167760496-1628856ab772", 1600),
    "hero-pour": ("1507915135761-41a0a222c709", 1600),
    "about-beans": ("1511920170033-f8396924c348", 900),
    "about-friends": ("1495474472287-4d71bcdd2085", 900),
    "latte": ("1529892485617-25f63cd7b1e9", 700),
    "heart-latte": ("1512568400610-62da28bc8a13", 700),
    "frappe": ("1572490122747-3968b75cc699", 700),
    "iced-coffee": ("1592663527359-cf6642f54cff", 700),
    "croissant": ("1623334044303-241021148842", 700),
    "cheesecake": ("1524351199678-941a58a3df50", 700),
    "cheesecake-coffee": ("1676300185983-d5f242babe34", 700),
    "burger": ("1568901346375-23c9450c58cd", 700),
    "pasta": ("1621996346565-e3dbc646d9a9", 700),
    "spaghetti": ("1556761223-4c4282c73f77", 700),
    "strawberry-shake": ("1579954115545-a95591f28bfc", 700),
    "choco-shake": ("1577805947697-89e18249d767", 700),
    "sandwich": ("1528735602780-2552fd46c7af", 700),
    "fries": ("1518013431117-eb1465fa5752", 700),
    "waffle": ("1568051243851-f9b136146e97", 700),
    "samosa": ("1601050690597-df0568f70950", 700),
    "chai-pots": ("1619581073186-5b4ae1b0caad", 700),
    "tea-cookies": ("1544787219-7f47ccb76574", 700),
    "egg-toast": ("1525351484163-7529414344d8", 700),
    "pastries": ("1777544575746-96654957db13", 700),
}

with httpx.Client(timeout=60, follow_redirects=True) as http:
    for name, (pid, w) in PHOTOS.items():
        dest = OUT / f"{name}.webp"
        if dest.exists():
            continue
        r = http.get(f"https://images.unsplash.com/photo-{pid}", params={"w": w, "q": 85, "fm": "jpg"})
        r.raise_for_status()
        img = Image.open(io.BytesIO(r.content)).convert("RGB")
        if name.startswith("hero-"):  # full-screen backgrounds: centre-crop to 16:9
            h = round(img.width * 9 / 16)
            if img.height > h:
                top = (img.height - h) // 2
                img = img.crop((0, top, img.width, top + h))
        img.thumbnail((w, w * 2))
        img.save(dest, "WEBP", quality=72, method=6)
        print(f"{name}: {img.size[0]}x{img.size[1]}  {dest.stat().st_size // 1024} KB")
