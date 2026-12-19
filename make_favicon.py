from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).parent
SOURCE = ROOT / "static" / "images" / "favicon-source.png"
FAVICON = ROOT / "static" / "favicon.ico"
FAVICON_32 = ROOT / "static" / "favicon-32.png"
APPLE_TOUCH_ICON = ROOT / "static" / "apple-touch-icon.png"


def main():
    if not SOURCE.exists():
        raise SystemExit(f"错误：缺少图标源文件 {SOURCE.relative_to(ROOT).as_posix()}。")
    with Image.open(SOURCE) as image:
        image = image.convert("RGBA")
        side = min(image.width, image.height)
        square = ImageOps.fit(
            image,
            (side, side),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
    square.save(FAVICON, format="ICO", sizes=[(16, 16), (32, 32), (48, 48)])
    square.resize((32, 32), Image.Resampling.LANCZOS).save(FAVICON_32, format="PNG")
    background = Image.new("RGB", square.size, (255, 255, 255))
    background.paste(square, mask=square.getchannel("A"))
    background.resize((180, 180), Image.Resampling.LANCZOS).save(APPLE_TOUCH_ICON, format="PNG")


if __name__ == "__main__":
    main()
