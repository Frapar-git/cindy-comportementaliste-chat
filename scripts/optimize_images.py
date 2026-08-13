"""Generate optimized WebP (and small PNG logo) assets for the site."""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1] / "src" / "assets"

# name, max_width, quality
JOBS = [
    ("approach.png", 900, 78),
    ("chat-cafe.png", 900, 78),
    ("map-castelnau.png", 720, 75),
    ("work.png", 800, 78),
    ("cat-hand-3.png", 800, 78),
    ("photo-04.png", 900, 78),
    ("willy.png", 900, 78),
    ("Cindy.png", 900, 78),
    ("cat-laptop.png", 900, 78),
    ("main.png", 1200, 80),
    ("animautopia.png", 320, 80),
    ("educhateur.png", 320, 80),
    ("parlons_chat.png", 320, 80),
    ("vox_animae.png", 320, 80),
    ("scar.png", 96, 82),
    ("litter-box.png", 96, 82),
    ("noise.png", 96, 82),
    ("cat-dog.png", 96, 82),
    ("box.png", 96, 82),
    ("paw.png", 96, 82),
]

MOBILE = [
    ("approach.png", 720, 75, "approach-sm.webp"),
    ("chat-cafe.png", 700, 75, "chat-cafe-sm.webp"),
]


def to_webp(src: Path, max_width: int, quality: int) -> None:
    out = src.with_suffix(".webp")
    with Image.open(src) as im:
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
        if im.width > max_width:
            ratio = max_width / im.width
            im = im.resize((max_width, int(im.height * ratio)), Image.Resampling.LANCZOS)
        # WebP: flatten alpha onto white for photos without transparency need
        if im.mode == "RGBA" and src.stem not in {
            "animautopia",
            "educhateur",
            "parlons_chat",
            "vox_animae",
            "logo-cindy",
        }:
            bg = Image.new("RGB", im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        elif im.mode == "RGBA":
            pass
        else:
            im = im.convert("RGB")
        im.save(out, "WEBP", quality=quality, method=6)
        print(f"{src.name:22} {src.stat().st_size/1024:8.0f} KB -> {out.name:22} {out.stat().st_size/1024:7.0f} KB")


def to_mobile(src_name: str, max_width: int, quality: int, out_name: str) -> None:
    src = ROOT / src_name
    out = ROOT / out_name
    with Image.open(src) as im:
        im = im.convert("RGB")
        if im.width > max_width:
            ratio = max_width / im.width
            im = im.resize((max_width, int(im.height * ratio)), Image.Resampling.LANCZOS)
        im.save(out, "WEBP", quality=quality, method=6)
        print(f"{src_name:22} -> {out_name:22} {out.stat().st_size/1024:7.0f} KB")


def optimize_logo() -> None:
    src = ROOT / "logo-cindy.png"
    with Image.open(src) as im:
        im = im.convert("RGBA")
        # Retina logo ~144px tall
        target_h = 144
        if im.height > target_h:
            ratio = target_h / im.height
            im = im.resize((int(im.width * ratio), target_h), Image.Resampling.LANCZOS)
        webp = ROOT / "logo-cindy.webp"
        im.save(webp, "WEBP", quality=85, method=6)
        # Keep a compact PNG for favicon
        fav = ROOT / "logo-cindy-icon.png"
        icon = im.copy()
        icon.thumbnail((64, 64), Image.Resampling.LANCZOS)
        icon.save(fav, "PNG", optimize=True)
        print(f"logo-cindy.png         {src.stat().st_size/1024:8.0f} KB -> logo-cindy.webp {webp.stat().st_size/1024:7.0f} KB / icon {fav.stat().st_size/1024:7.0f} KB")


def main() -> None:
    for name, max_w, q in JOBS:
        path = ROOT / name
        if not path.exists():
            print(f"SKIP missing {name}")
            continue
        to_webp(path, max_w, q)
    for name, max_w, q, out_name in MOBILE:
        if (ROOT / name).exists():
            to_mobile(name, max_w, q, out_name)
    optimize_logo()


if __name__ == "__main__":
    main()
