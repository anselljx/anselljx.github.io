import argparse
import io
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from PIL import Image

from blogkit import content as content_module

ROOT = Path(__file__).parent
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".tiff"}
SECRET_PATTERNS = [
    (re.compile("gh" + "p_" + r"[A-Za-z0-9]{8,}"), "GitHub token"),
    (re.compile("github" + r"_pat_[A-Za-z0-9_]{20,}"), "GitHub fine-grained token"),
    (re.compile("AK" + "IA" + r"[0-9A-Z]{16}"), "AWS access key"),
    (re.compile("-" * 5 + "BEGIN " + r"[A-Z ]*" + "PRIVATE" + " KEY" + "-" * 5), "private key"),
    (re.compile("s" + "k-" + r"[A-Za-z0-9_-]{20,}"), "sk token"),
]
LOCAL_PATHS = [
    "C:" + "\\Users\\",
    "E:" + "\\New User",
    "file:" + "///",
    "/ho" + "me/",
]
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.icon_links = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "link" and data.get("rel") in ("icon", "apple-touch-icon"):
            self.icon_links.append((data.get("rel"), data.get("href")))
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.links.append(value)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


class ResourceParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.findings = []

    def check_url(self, tag, value, line):
        if value and is_external(value):
            self.findings.append((line, tag, value))

    def check_srcset(self, tag, value, line):
        if not value:
            return
        for candidate in value.split(","):
            parts = candidate.strip().split()
            if parts and is_external(parts[0]):
                self.findings.append((line, tag, parts[0]))

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        line, _ = self.getpos()
        if tag == "img":
            self.check_url(tag, data.get("src"), line)
            self.check_srcset(tag, data.get("srcset"), line)
        elif tag == "script":
            self.check_url(tag, data.get("src"), line)
        elif tag == "link" and "stylesheet" in (data.get("rel") or "").split():
            self.check_url(tag, data.get("href"), line)
        elif tag == "iframe":
            self.check_url(tag, data.get("src"), line)
        elif tag == "source":
            self.check_url(tag, data.get("src"), line)
            self.check_srcset(tag, data.get("srcset"), line)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def is_external(value):
    return value.startswith(("http://", "https://", "//"))


def check_third_party(dist):
    issues = []
    for path in sorted(dist.rglob("*.html")):
        parser = ResourceParser()
        try:
            parser.feed(path.read_text(encoding="utf-8"))
        except Exception as error:
            issues.append(f"{path.relative_to(dist).as_posix()} → HTML 解析失败：{error}")
            continue
        for line, tag, value in parser.findings:
            issues.append(f"{path.relative_to(dist).as_posix()}:{line} → 第三方资源：<{tag}> {value}")
    for path in sorted(dist.rglob("*.css")):
        text = path.read_text(encoding="utf-8")
        for match in re.finditer(r"url\(([^)]*)\)", text, re.I):
            value = match.group(1).strip().strip("'\"")
            if is_external(value):
                line = text.count("\n", 0, match.start()) + 1
                issues.append(f"{path.relative_to(dist).as_posix()}:{line} → 第三方资源：{value}")
    return issues


def draft_warnings(root):
    names = []
    for section in ("blog", "notes"):
        for path in sorted((root / "src" / section).glob("*.md")):
            rel = path.relative_to(root).as_posix()
            try:
                text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
                meta, _, _ = content_module.split_front_matter(text, rel)
            except Exception:
                continue
            value = meta.get("draft")
            if value is True or str(value).strip().lower() == "true":
                names.append(rel)
    if not names:
        return []
    return ["提示：src/ 中存在 draft: true 的文章：" + "、".join(names) + "；这些文件在公开仓库里仍然可见。"]


def check_dist(root):
    dist = root / "dist"
    issues = []
    warnings = []
    if not dist.exists():
        return ["dist → 目录不存在"], [], 0
    html_files = [dist / "index.html", dist / "about.html", dist / "404.html"]
    for section in ("blog", "notes"):
        directory = dist / section
        if directory.exists():
            html_files.extend(sorted(directory.glob("*.html")))
    for path in html_files:
        rel = path.relative_to(dist).as_posix()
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
            target = dist / target_path.lstrip("/")
            if target_path.endswith("/"):
                target = target / "index.html"
            if not target.exists():
                issues.append(f"{rel} → 链接目标不存在：{link}")
        if not any(rel_name == "icon" and href == "/favicon.ico" for rel_name, href in parser.icon_links):
            issues.append(f"{rel} → head 缺少 /favicon.ico 的 icon 引用")
    for feed in (dist / "feed.xml", dist / "blog" / "feed.xml", dist / "notes" / "feed.xml"):
        rel = feed.relative_to(dist).as_posix()
        if not feed.exists():
            issues.append(f"{rel} → 文件不存在")
            continue
        try:
            ET.parse(feed)
        except ET.ParseError as error:
            issues.append(f"{rel} → XML 解析失败：{error}")
    for name in ("blog/posts.json", "notes/posts.json"):
        path = dist / name
        rel = path.relative_to(dist).as_posix()
        if not path.exists():
            issues.append(f"{rel} → 文件不存在")
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            issues.append(f"{rel} → JSON 解析失败：{error}")
    for name, expected_format in (("favicon.ico", "ICO"), ("favicon-32.png", "PNG"), ("apple-touch-icon.png", "PNG")):
        path = dist / name
        if not path.exists():
            issues.append(f"{name} → 文件不存在")
            continue
        try:
            with Image.open(path) as image:
                image.load()
                if image.format != expected_format:
                    issues.append(f"{name} → 格式不是 {expected_format}，实际为 {image.format}")
        except Exception as error:
            issues.append(f"{name} → 图片无法打开：{error}")
    images = dist / "images"
    if images.exists():
        for path in sorted(images.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(dist).as_posix()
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
    issues.extend(check_third_party(dist))
    warnings.extend(draft_warnings(root))
    return issues, warnings, len(html_files)


def allowed_emails(root, staged):
    data = None
    if staged:
        result = subprocess.run(["git", "show", ":site.json"], cwd=root, capture_output=True)
        if result.returncode == 0:
            data = result.stdout
    if data is None:
        try:
            data = (root / "site.json").read_bytes()
        except OSError:
            return set()
    try:
        site = json.loads(data.decode("utf-8-sig"))
    except Exception:
        return set()
    emails = set()
    for link in site.get("links", []):
        url = str(link.get("url", ""))
        if url.startswith("mailto:"):
            address = url[len("mailto:"):].split("?")[0].strip()
            if address:
                emails.add(address.lower())
    return emails


def scan_text(text, rel, allowed):
    issues = []
    for number, line in enumerate(text.splitlines(), 1):
        for pattern, label in SECRET_PATTERNS:
            if pattern.search(line):
                issues.append(f"{rel}:{number} → 发现疑似 {label}")
        for path in LOCAL_PATHS:
            if path in line:
                issues.append(f"{rel}:{number} → 发现本机路径")
        for match in EMAIL_RE.finditer(line):
            address = match.group(0).lower()
            if address not in allowed:
                issues.append(f"{rel}:{number} → 发现非白名单邮箱：{match.group(0)}")
    return issues


def image_issues(data, rel):
    try:
        with Image.open(io.BytesIO(data)) as image:
            if len(image.getexif()) > 0:
                return [f"{rel} → 图片含有 EXIF 信息"]
    except Exception:
        return []
    return []


def scan_privacy_file(rel, data, allowed, root, check_source_script):
    issues = []
    path = Path(rel)
    parts = path.parts
    if "vendor" in parts:
        return issues
    if parts and parts[0] == "fonts":
        issues.append(f"{rel} → 被跟踪的 fonts/ 文件")
    if path.name == ".env" or path.name.startswith(".env."):
        issues.append(f"{rel} → 被跟踪的 .env 文件")
    if rel.startswith("src/") and re.search(r"<script\b", data.decode("utf-8-sig", errors="ignore"), re.I):
        issues.append(f"{rel} → src 文章包含 <script 标签")
    if path.suffix.lower() in IMAGE_SUFFIXES and (rel.startswith("static/images/") or rel.startswith("dist/images/")):
        issues.extend(image_issues(data, rel))
    if b"\x00" in data:
        return issues
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return issues
    if check_source_script and rel.startswith("src/") and re.search(r"<script\b", text, re.I):
        if not any("src 文章包含 <script 标签" in issue for issue in issues):
            issues.append(f"{rel} → src 文章包含 <script 标签")
    issues.extend(scan_text(text, rel, allowed))
    return issues


def git_tracked(root):
    result = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True)
    if result.returncode != 0:
        return []
    return [item.decode("utf-8") for item in result.stdout.split(b"\x00") if item]


def git_staged(root):
    result = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z"], cwd=root, capture_output=True)
    if result.returncode != 0:
        return []
    return [item.decode("utf-8") for item in result.stdout.split(b"\x00") if item]


def staged_bytes(root, rel):
    result = subprocess.run(["git", "show", ":" + rel], cwd=root, capture_output=True)
    if result.returncode != 0:
        return None
    return result.stdout


def check_privacy(root, staged=False):
    issues = []
    allowed = allowed_emails(root, staged)
    if staged:
        for rel in git_staged(root):
            data = staged_bytes(root, rel)
            if data is not None:
                issues.extend(scan_privacy_file(rel, data, allowed, root, True))
        return issues
    for rel in git_tracked(root):
        try:
            data = (root / rel).read_bytes()
        except OSError:
            continue
        issues.extend(scan_privacy_file(rel, data, allowed, root, True))
    dist = root / "dist"
    if dist.exists():
        for path in sorted(dist.rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(root).as_posix()
            if "vendor" in Path(rel).parts:
                continue
            try:
                data = path.read_bytes()
            except OSError:
                continue
            issues.extend(scan_privacy_file(rel, data, allowed, root, False))
    return issues


def main():
    parser = argparse.ArgumentParser(description="Check the generated site.")
    parser.add_argument("--privacy", action="store_true")
    parser.add_argument("--staged", action="store_true")
    args = parser.parse_args()
    if args.privacy or args.staged:
        issues = check_privacy(ROOT, staged=args.staged)
        if issues:
            for issue in issues:
                print(issue)
            raise SystemExit(1)
        print("OK privacy")
        return
    issues, warnings, pages = check_dist(ROOT)
    if issues:
        for issue in issues:
            print(issue)
        for warning in warnings:
            print(warning)
        raise SystemExit(1)
    for warning in warnings:
        print(warning)
    print(f"OK {pages} pages")


if __name__ == "__main__":
    main()
