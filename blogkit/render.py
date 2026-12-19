import html
import re
from urllib.parse import quote, unquote, urlsplit

import markdown
from markdown.extensions.toc import slugify_unicode
from PIL import Image
from pygments.formatters import HtmlFormatter

MARKDOWN_EXTENSIONS = ["fenced_code", "codehilite", "tables", "attr_list", "pymdownx.arithmatex", "footnotes", "admonition", "toc", "sane_lists"]
MARKDOWN_CONFIG = {
    "codehilite": {
        "guess_lang": False,
        "pygments_style": "monokai",
    },
    "pymdownx.arithmatex": {
        "generic": True,
    },
    "toc": {
        "permalink": "#",
        "toc_depth": "2-3",
        "slugify": slugify_unicode,
    },
}
MATH_JS = r"""renderMathInElement(document.querySelector("article"), {
  delimiters: [
    { left: "\\[", right: "\\]", display: true },
    { left: "\\(", right: "\\)", display: false }
  ],
  throwOnError: false
});
"""


def esc(value):
    return html.escape(str(value), quote=True)


def get_attribute(tag, name):
    match = re.search(rf'\b{name}=(["\'])(.*?)\1', tag, re.I | re.S)
    return match.group(2) if match else None


def set_attribute(tag, name, value):
    pattern = re.compile(rf'(\b{name}=)(["\'])(.*?)\2', re.I | re.S)
    escaped = esc(value)
    if pattern.search(tag):
        return pattern.sub(lambda match: f"{match.group(1)}{match.group(2)}{escaped}{match.group(2)}", tag, count=1)
    return re.sub(r"(\s*/?>)$", lambda match: f' {name}="{escaped}"{match.group(1)}', tag, count=1)


def remove_attribute(tag, name):
    return re.sub(rf'\s+\b{name}=(["\']).*?\1', "", tag, flags=re.I | re.S)


def count_toc_entries(tokens):
    total = 0
    for token in tokens:
        total += 1
        total += count_toc_entries(token.get("children", []))
    return total


def resolve_images(path, content, root):
    rel = path.relative_to(root).as_posix()
    pattern = re.compile(r"""(<img\b[^>]*?\bsrc=)(["'])([^"']+)\2""", re.I)

    def repl(match):
        prefix, quote_char, src = match.group(1), match.group(2), match.group(3)
        if src.startswith(("http://", "https://", "data:", "//")):
            return match.group(0)
        parts = urlsplit(src)
        raw_path = unquote(parts.path)
        suffix = (f"?{parts.query}" if parts.query else "") + (f"#{parts.fragment}" if parts.fragment else "")
        images_root = (root / "static" / "images").resolve()
        if raw_path.startswith("/"):
            target = root / "static" / raw_path.lstrip("/")
            if not target.exists():
                print(f"警告：{rel} 引用的图片 {src} 不存在")
            return match.group(0)
        target = (path.parent / raw_path).resolve()
        if not target.exists():
            print(f"警告：{rel} 引用的图片 {src} 不存在")
        try:
            relative = target.relative_to(images_root)
        except ValueError:
            return match.group(0)
        new_src = "/images/" + quote(relative.as_posix(), safe="/") + suffix
        return f"{prefix}{quote_char}{new_src}{quote_char}"

    return pattern.sub(repl, content)


def image_dimensions(path, src, root):
    if src.startswith(("http://", "https://", "data:", "//")):
        return None
    parts = urlsplit(src)
    raw_path = unquote(parts.path)
    if not raw_path:
        return None
    images_root = root / "static" / "images"
    if raw_path.startswith("/"):
        target = root / "static" / raw_path.lstrip("/")
    else:
        target = (path.parent / raw_path).resolve()
    if not target.is_file():
        return None
    if target.suffix.lower() == ".svg":
        try:
            text = target.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            return None
        match = re.search(
            r"""viewBox\s*=\s*["']\s*([+-]?\d*\.?\d+)[\s,]+([+-]?\d*\.?\d+)[\s,]+([+-]?\d*\.?\d+)[\s,]+([+-]?\d*\.?\d+)\s*["']""",
            text,
            re.I,
        )
        if not match:
            return None
        width = float(match.group(3))
        height = float(match.group(4))
        if width <= 0 or height <= 0:
            return None
        return (f"{width:g}", f"{height:g}")
    try:
        with Image.open(target) as image:
            return (str(image.width), str(image.height))
    except Exception:
        return None


def enhance_images(path, content, root):
    count = 0

    def repl(match):
        nonlocal count
        tag = match.group(0)
        src = get_attribute(tag, "src") or ""
        classes = (get_attribute(tag, "class") or "").split()
        user_sized = get_attribute(tag, "width") is not None or any(name in classes for name in ("small", "medium", "full"))
        if user_sized:
            tag = remove_attribute(tag, "height")
        else:
            dimensions = image_dimensions(path, src, root)
            if dimensions:
                tag = set_attribute(tag, "width", dimensions[0])
                tag = set_attribute(tag, "height", dimensions[1])
        tag = set_attribute(tag, "decoding", "async")
        if count == 0:
            tag = remove_attribute(tag, "loading")
        else:
            tag = set_attribute(tag, "loading", "lazy")
        count += 1
        return tag

    return re.sub(r"<img\b[^>]*>", repl, content, flags=re.I)


def convert_figures(content):
    pattern = re.compile(r'<p>\s*(<img\b[^>]*\btitle="([^"]*)"[^>]*>)\s*</p>', re.S)

    def repl(match):
        image = match.group(1)
        caption = esc(html.unescape(match.group(2)))
        image = re.sub(r'\s+title="[^"]*"', "", image, count=1)
        return f"<figure>{image}<figcaption>{caption}</figcaption></figure>"

    return pattern.sub(repl, content)


def wrap_tables(content):
    return re.sub(r"(<table\b.*?</table>)", r'<div class="table-wrap">\1</div>', content, flags=re.S | re.I)


def strip_navigation(content):
    content = re.sub(r'<details\b[^>]*class="toc"[^>]*>.*?</details>', "", content, flags=re.S | re.I)
    return re.sub(r'<a\b[^>]*class="headerlink"[^>]*>.*?</a>', "", content, flags=re.S | re.I)


def strip_math(content):
    content = re.sub(r'<span\b[^>]*class="arithmatex"[^>]*>.*?</span>', "", content, flags=re.S | re.I)
    return re.sub(r'<div\b[^>]*class="arithmatex"[^>]*>.*?</div>', "", content, flags=re.S | re.I)


def first_paragraph_text(content):
    for match in re.finditer(r"<p\b[^>]*>(.*?)</p>", content, re.S | re.I):
        text = re.sub(r"<[^>]+>", "", match.group(1))
        text = html.unescape(text)
        text = re.sub(r"\s+", " ", text).strip()
        if text:
            return text
    return ""


def make_auto_summary(content, summary_length=60):
    text = first_paragraph_text(strip_math(strip_navigation(content)))
    if len(text) > summary_length:
        return text[:summary_length] + "…"
    return text


def plain_text(content):
    content = strip_navigation(content)
    content = re.sub(r"<br\s*/?>", "\n", content, flags=re.I)
    content = re.sub(
        r"</(?:p|div|li|h[1-6]|pre|blockquote|tr|table|ul|ol)>",
        "\n",
        content,
        flags=re.I,
    )
    content = re.sub(r"<[^>]+>", "", content)
    content = html.unescape(content)
    lines = []
    for line in content.split("\n"):
        line = re.sub(r"[ \t]+", " ", line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def encode_mailto_address(address):
    return "".join(f"&#{ord(character)};" for character in address)


def encode_mailto_url(url):
    if not url.startswith("mailto:"):
        return url
    return "mailto:" + encode_mailto_address(url[len("mailto:"):])


def encode_mailto_links(content):
    pattern = re.compile(r"""(<a\b[^>]*\bhref=)(["'])(mailto:)([^"']*)(\2)""", re.I)
    return pattern.sub(
        lambda match: f"{match.group(1)}{match.group(2)}{match.group(3)}{encode_mailto_address(match.group(4))}{match.group(5)}",
        content,
    )


def add_external_link_rel(content):
    def repl(match):
        tag = match.group(0)
        href = get_attribute(tag, "href")
        if href is None:
            return tag
        value = html.unescape(href)
        if not value.startswith(("http://", "https://", "//")):
            return tag
        existing = get_attribute(tag, "rel")
        parts = html.unescape(existing).split() if existing else []
        for token in ("noopener", "noreferrer"):
            if token not in parts:
                parts.append(token)
        return set_attribute(tag, "rel", " ".join(parts))

    return re.sub(r"<a\b[^>]*>", repl, content, flags=re.I)


def render_markdown(body, path, root, auto_toc=True, toc_setting=None, summary_length=60):
    md = markdown.Markdown(
        extensions=MARKDOWN_EXTENSIONS,
        extension_configs=MARKDOWN_CONFIG,
    )
    content = md.convert(body)
    content = resolve_images(path, content, root)
    content = enhance_images(path, content, root)
    content = convert_figures(content)
    content = wrap_tables(content)
    content = encode_mailto_links(content)
    feed_content = content
    content = add_external_link_rel(content)
    heading_count = count_toc_entries(md.toc_tokens)
    show_toc = False
    if toc_setting is True:
        show_toc = True
    elif toc_setting is None and auto_toc and heading_count >= 3:
        show_toc = True
    toc_html = md.toc if show_toc and md.toc else ""
    clean_content = strip_navigation(feed_content)
    summary = make_auto_summary(clean_content, summary_length)
    return {
        "content": content,
        "feed_content": feed_content,
        "text": plain_text(clean_content),
        "summary": summary,
        "toc_html": toc_html,
        "show_toc": bool(toc_html),
        "has_math": 'class="arithmatex"' in content,
    }


def highlight_css():
    css = HtmlFormatter(style="monokai").get_style_defs(".codehilite")
    lines = []
    for line in css.splitlines():
        if line.startswith("pre {"):
            continue
        line = re.sub(r"\s*/\*.*?\*/", "", line)
        if line.strip():
            lines.append(line)
    return "\n".join(lines) + "\n"
