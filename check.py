import json
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image

ROOT = Path(__file__).parent


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.links.append(value)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def main():
    issues = []
    warnings = []
    html_files = [ROOT / "index.html", ROOT / "about.html", ROOT / "404.html"]
    for section in ("blog", "notes"):
        directory = ROOT / section
        if directory.exists():
            html_files.extend(sorted(directory.glob("*.html")))
    for path in html_files:
        rel = path.relative_to(ROOT).as_posix()
        if not path.exists():
            issues.append(f"{rel} → 文件不存在")
            continue
        parser = LinkParser()
        try:
            parser.feed(path.read_text(encoding="utf-8"))
        except Exception as error:
            issues.append(f"{rel} → HTML 解析失败：{error}")
            continue
        for link in parser.links:
            if link.startswith(("http://", "https://", "mailto:", "#", "data:", "javascript:", "//")):
                continue
            if not link.startswith("/"):
                continue
            parts = urlsplit(link)
            if parts.scheme or parts.netloc:
                continue
            target_path = unquote(parts.path)
            if not target_path:
                continue
            target = ROOT / target_path.lstrip("/")
            if target_path.endswith("/"):
                target = target / "index.html"
            if not target.exists():
                issues.append(f"{rel} → 链接目标不存在：{link}")
    for feed in (ROOT / "feed.xml", ROOT / "blog" / "feed.xml", ROOT / "notes" / "feed.xml"):
        rel = feed.relative_to(ROOT).as_posix()
        if not feed.exists():
            issues.append(f"{rel} → 文件不存在")
            continue
        try:
            ET.parse(feed)
        except ET.ParseError as error:
            issues.append(f"{rel} → XML 解析失败：{error}")
    for name in ("blog/posts.json", "notes/posts.json"):
        path = ROOT / name
        rel = path.relative_to(ROOT).as_posix()
        if not path.exists():
            issues.append(f"{rel} → 文件不存在")
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            issues.append(f"{rel} → JSON 解析失败：{error}")
    images = ROOT / "images"
    if images.exists():
        for path in sorted(images.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT).as_posix()
            size = path.stat().st_size
            if size > 800 * 1024:
                warnings.append(f"警告：{rel} 大小为 {size} 字节，超过 800KB")
            if path.suffix.lower() in (".jpg", ".jpeg", ".webp"):
                try:
                    with Image.open(path) as image:
                        gps = image.getexif().get_ifd(0x8825)
                        if gps:
                            issues.append(f"{rel} → 含有 GPS EXIF 信息")
                except Exception as error:
                    issues.append(f"{rel} → 图片读取失败：{error}")
    if issues:
        for issue in issues:
            print(issue)
        for warning in warnings:
            print(warning)
        raise SystemExit(1)
    for warning in warnings:
        print(warning)
    print(f"OK {len(html_files)} pages")


if __name__ == "__main__":
    main()
