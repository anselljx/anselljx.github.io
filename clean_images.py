from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).parent
IMAGES = ROOT / "static" / "images"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
TECHNICAL_INFO = {
    "jfif",
    "jfif_version",
    "jfif_unit",
    "jfif_density",
    "progressive",
    "progression",
    "adobe",
    "adobe_transform",
    "transparency",
    "background",
    "duration",
    "loop",
    "timestamp",
}


def has_metadata(image):
    if len(image.getexif()) > 0:
        return True
    for key in image.info:
        if key.lower() not in TECHNICAL_INFO:
            return True
    return False


def clean_image(path):
    with Image.open(path) as image:
        image_format = image.format
        if image_format not in ("JPEG", "PNG", "WEBP"):
            return False
        if not has_metadata(image) and image.width <= 1600:
            return False
        transparency = image.info.get("transparency") if image.mode == "P" else None
        image.load()
        image = ImageOps.exif_transpose(image)
        image.info.clear()
        if image.width > 1600:
            height = max(1, round(image.height * 1600 / image.width))
            image = image.resize((1600, height), Image.Resampling.LANCZOS)
        if image_format == "JPEG":
            if image.mode not in ("RGB", "L"):
                image = image.convert("RGB")
            image.save(path, format="JPEG", quality=85, optimize=True)
        elif image_format == "PNG":
            save_kwargs = {"optimize": True}
            if transparency is not None and image.mode == "P":
                save_kwargs["transparency"] = transparency
            image.save(path, format="PNG", **save_kwargs)
        else:
            image.save(path, format="WEBP", quality=85, method=6)
        return True


def main():
    processed = 0
    saved = 0
    if IMAGES.exists():
        for path in sorted(IMAGES.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
                continue
            before = path.stat().st_size
            if clean_image(path):
                processed += 1
                saved += before - path.stat().st_size
    print(f"处理了 {processed} 张图片，节省了 {saved} 字节")


if __name__ == "__main__":
    main()
