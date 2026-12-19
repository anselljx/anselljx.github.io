import html
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

import markdown
from markdown.extensions.toc import slugify_unicode
from PIL import Image
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).parent
SRC = ROOT / "src"
SECTIONS = {
    "blog": {"label": "Blog", "src": SRC / "blog", "out": ROOT / "blog"},
    "notes": {"label": "Notes", "src": SRC / "notes", "out": ROOT / "notes"},
}
ABOUT_SRC = SRC / "about.md"
ABOUT_OUT = ROOT / "about.html"
NOT_FOUND_OUT = ROOT / "404.html"
INDEX_OUT = ROOT / "index.html"
HIGHLIGHT_OUT = ROOT / "highlight.css"
MATH_OUT = ROOT / "math.js"
FEED_OUT = ROOT / "feed.xml"
SITE_FILE = ROOT / "site.json"
ICON_DIR = ROOT / "images" / "icons"

MONTH_NAMES = [
    "",
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]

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

SLUG_RE = re.compile(r"^[a-z0-9-]+$")

THEME_SCRIPT = """<script>
(function(){var t=null;try{t=localStorage.getItem("theme")}catch(e){}if(t!=="light"&&t!=="dark"){t=window.matchMedia&&window.matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"}document.documentElement.setAttribute("data-theme",t)})();
</script>"""

MATH_CSS = '<link rel="stylesheet" href="/vendor/katex/katex.min.css">'
MATH_SCRIPTS = '<script src="/vendor/katex/katex.min.js"></script><script src="/vendor/katex/auto-render.min.js"></script><script src="/math.js"></script>'
MATH_JS = r"""renderMathInElement(document.querySelector("article"), {
  delimiters: [
    { left: "\\[", right: "\\]", display: true },
    { left: "\\(", right: "\\)", display: false }
  ],
  throwOnError: false
});
"""

ICON_CACHE = {}
DEFAULT_ICON_COLORS = {
    "github": "#181717",
    "linkedin": "#0A66C2",
    "youtube": "#FF0000",
    "substack": "#FF6719",
    "rss": "#FFA500",
    "gmail": "#EA4335",
}


def esc(value):
    return html.escape(str(value), quote=True)


def load_site():
    try:
        text = SITE_FILE.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise SystemExit("site.json：文件不存在")
    try:
        site = json.loads(text)
    except json.JSONDecodeError as error:
        raise SystemExit(
            f"site.json：JSON 格式错误（第 {error.lineno} 行第 {error.colno} 列）：{error.msg}"
        )
    if not isinstance(site, dict):
        raise SystemExit("site.json：顶层必须是 JSON 对象")
    site.setdefault("display_name", site.get("name", ""))
    site.setdefault("avatar", "/images/avatar.svg")
    site.setdefault("page_size", 10)
    site.setdefault("summary_length", 60)
    site.setdefault("home_limit", 8)
    site.setdefault("links", [])
    return site


SITE = load_site()


def hex_luminance(value):
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        return None
    channels = [int(value[index:index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4
        for channel in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def is_dark_on_dark(value):
    luminance = hex_luminance(value)
    if luminance is None:
        return False
    dark = hex_luminance("#141414")
    return (luminance + 0.05) / (dark + 0.05) < 3


def clean_svg_colors(svg):
    def fill_repl(match):
        if match.group(2).lower() == "none":
            return match.group(0)
        return ""

    def stroke_repl(match):
        if match.group(2).lower() == "none":
            return match.group(0)
        return ' stroke="currentColor"'

    def tag_repl(match):
        tag = match.group(1)
        attrs = match.group(2) or ""
        attrs = re.sub(r"""\s+fill=(["'])([^"']*)\1""", fill_repl, attrs, flags=re.I)
        attrs = re.sub(r"""\s+stroke=(["'])([^"']*)\1""", stroke_repl, attrs, flags=re.I)
        return f"<{tag}{attrs}>"

    return re.sub(r"<([a-zA-Z][\w:-]*)(\s[^>]*)?>", tag_repl, svg)


def clean_svg_root(match):
    attrs = re.sub(
        r"""\s+(?:width|height|aria-hidden|focusable)\s*=\s*(?:"[^"]*"|'[^']*')""",
        "",
        match.group(1),
        flags=re.I,
    )
    attrs = attrs.rstrip()
    if not re.search(r"""\sfill\s*=""", attrs, flags=re.I):
        attrs += ' fill="currentColor"'
    return f'<svg{attrs} aria-hidden="true" focusable="false">'


def icon_svg(icon, name):
    if icon in ICON_CACHE:
        return ICON_CACHE[icon]
    path = ICON_DIR / f"{icon}.svg"
    if not path.exists():
        print(f"警告：图标 {path.relative_to(ROOT).as_posix()} 不存在，使用备用图标")
        letter = esc((name or "?").strip()[:1].upper() or "?")
        svg = f'<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><text x="12" y="17" text-anchor="middle" font-size="14" font-weight="700">{letter}</text></svg>'
    else:
        raw = path.read_text(encoding="utf-8-sig")
        raw = re.sub(r"<\?xml[^>]*\?>", "", raw, flags=re.S)
        raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
        raw = clean_svg_colors(raw)
        svg = re.sub(r"<svg\b([^>]*)>", clean_svg_root, raw, count=1, flags=re.S).strip()
    ICON_CACHE[icon] = svg
    return svg


def social_links():
    items = []
    for link in SITE.get("links", []):
        url = str(link.get("url", "")).strip()
        if not url:
            continue
        name = str(link.get("name", ""))
        icon = str(link.get("icon", ""))
        color = str(link.get("color") or DEFAULT_ICON_COLORS.get(icon, "")).strip()
        external = url.startswith("http://") or url.startswith("https://")
        attrs = f' href="{esc(url)}" aria-label="{esc(name)}" title="{esc(name)}"'
        if external:
            attrs += ' target="_blank" rel="noopener noreferrer"'
        if color:
            attrs += f' style="--icon-color: {esc(color)}"'
            if is_dark_on_dark(color):
                attrs += ' data-dark="true"'
        items.append(f"<a{attrs}>{icon_svg(icon, name)}</a>")
    if not items:
        return ""
    return f'<nav class="social" aria-label="Social links">{"".join(items)}</nav>'


def hidden_link_names():
    names = []
    for link in SITE.get("links", []):
        if not str(link.get("url", "")).strip():
            names.append(str(link.get("name", "")))
    return names


def validate_date(value, rel, field):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise SystemExit(f"{rel}：{field} 字段格式错误，应为 YYYY-MM-DD，当前为：{value}")
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise SystemExit(f"{rel}：{field} 字段不是有效日期：{value}")


def git_first_commit_date(path):
    rel = path.relative_to(ROOT).as_posix()
    try:
        result = subprocess.run(
            ["git", "log", "--follow", "--diff-filter=A", "--format=%ad", "--date=short", "--", rel],
            cwd=ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except (FileNotFoundError, OSError):
        return None
    if result.returncode != 0:
        return None
    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if not lines:
        return None
    return lines[-1]


def file_modified_date(path):
    return datetime.fromtimestamp(path.stat().st_mtime).date().isoformat()


def split_front_matter(text, rel):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        raise SystemExit(f"{rel}：文件头没有结束标记 ---")
    meta = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        if ":" not in line:
            raise SystemExit(f"{rel}：文件头格式错误，应为 key: value，当前行：{line}")
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, "\n".join(lines[end + 1:])


def strip_first_h1(body):
    lines = body.split("\n")
    in_fence = False
    for index, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if not in_fence and line.startswith("# "):
            title = line[2:].strip()
            if title:
                del lines[index]
                return title, "\n".join(lines)
    return None, body


def validate_slug(path):
    stem = path.stem
    if SLUG_RE.fullmatch(stem):
        return
    rel = path.relative_to(ROOT).as_posix()
    suggested = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or "post"
    raise SystemExit(
        f"{rel}：文件名不符合规则，只能包含小写英文字母、数字和短横线；建议改为 {suggested}.md"
    )


def count_toc_entries(tokens):
    total = 0
    for token in tokens:
        total += 1
        total += count_toc_entries(token.get("children", []))
    return total


def resolve_images(path, content):
    rel = path.relative_to(ROOT).as_posix()
    pattern = re.compile(r"""(<img\b[^>]*?\bsrc=)(["'])([^"']+)\2""", re.I)

    def repl(match):
        prefix, quote_char, src = match.group(1), match.group(2), match.group(3)
        if src.startswith(("http://", "https://", "data:", "//")):
            return match.group(0)
        parts = urlsplit(src)
        raw_path = unquote(parts.path)
        suffix = (f"?{parts.query}" if parts.query else "") + (f"#{parts.fragment}" if parts.fragment else "")
        if raw_path.startswith("/"):
            target = ROOT / raw_path.lstrip("/")
            if not target.exists():
                print(f"警告：{rel} 引用的图片 {src} 不存在")
            return match.group(0)
        target = (path.parent / raw_path).resolve()
        if not target.exists():
            print(f"警告：{rel} 引用的图片 {src} 不存在")
        images_root = (ROOT / "images").resolve()
        try:
            relative = target.relative_to(images_root)
        except ValueError:
            return match.group(0)
        new_src = "/images/" + quote(relative.as_posix(), safe="/") + suffix
        return f"{prefix}{quote_char}{new_src}{quote_char}"

    return pattern.sub(repl, content)


def convert_figures(content):
    pattern = re.compile(r'<p>\s*(<img\b[^>]*\btitle="([^"]*)"[^>]*>)\s*</p>', re.S)

    def repl(match):
        image = match.group(1)
        caption = esc(html.unescape(match.group(2)))
        image = re.sub(r'\s+title="[^"]*"', "", image, count=1)
        return f"<figure>{image}<figcaption>{caption}</figcaption></figure>"

    return pattern.sub(repl, content)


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


def image_dimensions(path, src):
    if src.startswith(("http://", "https://", "data:", "//")):
        return None
    parts = urlsplit(src)
    raw_path = unquote(parts.path)
    if not raw_path:
        return None
    if raw_path.startswith("/"):
        target = ROOT / raw_path.lstrip("/")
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


def enhance_images(path, content):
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
            dimensions = image_dimensions(path, src)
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


def wrap_tables(content):
    return re.sub(r"(<table\b.*?</table>)", r'<div class="table-wrap">\1</div>', content, flags=re.S | re.I)


def strip_navigation(content):
    content = re.sub(r'<details\b[^>]*class="toc"[^>]*>.*?</details>', "", content, flags=re.S | re.I)
    return re.sub(r'<a\b[^>]*class="headerlink"[^>]*>.*?</a>', "", content, flags=re.S | re.I)


def read_document(path, auto_toc=True):
    rel = path.relative_to(ROOT).as_posix()
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    meta, body = split_front_matter(text, rel)
    title = meta.get("title", "").strip()
    if not title:
        h1_title, body = strip_first_h1(body)
        title = h1_title or path.stem.replace("-", " ").capitalize()
    date_value = meta.get("date", "").strip()
    if date_value:
        validate_date(date_value, rel, "date")
    else:
        date_value = git_first_commit_date(path) or file_modified_date(path)
    updated_value = meta.get("updated", "").strip()
    if updated_value:
        validate_date(updated_value, rel, "updated")
    draft = meta.get("draft", "").strip().lower() == "true"
    fold = meta.get("fold", "").strip().lower() != "false"
    zoom = meta.get("zoom", "").strip().lower() != "false"
    toc_setting = None
    if "toc" in meta:
        toc_value = meta["toc"].strip().lower()
        if toc_value == "true":
            toc_setting = True
        elif toc_value == "false":
            toc_setting = False
    tags = parse_tags(meta.get("tags", ""))
    md = markdown.Markdown(
        extensions=MARKDOWN_EXTENSIONS,
        extension_configs=MARKDOWN_CONFIG,
    )
    content = md.convert(body)
    content = resolve_images(path, content)
    content = enhance_images(path, content)
    content = convert_figures(content)
    content = wrap_tables(content)
    heading_count = count_toc_entries(md.toc_tokens)
    show_toc = False
    if toc_setting is True:
        show_toc = True
    elif toc_setting is None and auto_toc and heading_count >= 3:
        show_toc = True
    toc_html = ""
    if show_toc and md.toc:
        toc_html = (
            '<details class="toc article-toc" open><summary>Contents</summary>'
            f'<div class="toc-panel"><p class="sidebar-title toc-title">On this page</p>{md.toc}</div>'
            "</details>"
        )
    clean_content = strip_navigation(content)
    summary = meta.get("summary", "").strip()
    if not summary:
        summary = make_auto_summary(clean_content)
    return {
        "title": title,
        "date": date_value,
        "updated": updated_value,
        "tags": tags,
        "summary": summary,
        "text": plain_text(clean_content),
        "content": content,
        "draft": draft,
        "toc": toc_setting,
        "toc_html": toc_html,
        "fold": fold,
        "zoom": zoom,
    }


def parse_tags(value):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        value = value[1:-1]
    tags = []
    for part in re.split(r"[,，]", value):
        tag = part.strip()
        if tag and tag not in tags:
            tags.append(tag)
    return tags


def first_paragraph_text(content):
    match = re.search(r"<p\b[^>]*>(.*?)</p>", content, re.S | re.I)
    if not match:
        return ""
    text = re.sub(r"<[^>]+>", "", match.group(1))
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def make_auto_summary(content):
    text = first_paragraph_text(strip_navigation(content))
    length = int(SITE.get("summary_length", 60))
    if len(text) > length:
        return text[:length] + "…"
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


def load_post(path, section):
    validate_slug(path)
    document = read_document(path)
    if document["draft"]:
        print(f"已跳过草稿：{path.relative_to(ROOT).as_posix()}")
        return None
    slug = path.stem
    document["slug"] = slug
    document["section"] = section
    document["url"] = f"/{section}/{quote(slug, safe='')}.html"
    return document


def tag_counts(posts):
    counts = {}
    for post in posts:
        for tag in post["tags"]:
            counts[tag] = counts.get(tag, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


def archive_counts(posts):
    years = {}
    for post in posts:
        year = post["date"][0:4]
        month = post["date"][5:7]
        if year not in years:
            years[year] = {"count": 0, "months": {}}
        years[year]["count"] += 1
        years[year]["months"][month] = years[year]["months"].get(month, 0) + 1
    archive = []
    for year in sorted(years, reverse=True):
        months = sorted(years[year]["months"].items(), reverse=True)
        archive.append((year, years[year]["count"], months))
    return archive


def sidebar_section(section, posts):
    base = f"/{section}/"
    tags = tag_counts(posts)
    archive = archive_counts(posts)
    tag_items = "".join(
        f'<li><a href="{esc(base + "?tag=" + quote(tag, safe=""))}" data-filter data-tag="{esc(tag)}">{esc(tag)}<span class="tag-count">{count}</span></a></li>'
        for tag, count in tags
    )
    year_items = []
    for index, (year, count, months) in enumerate(archive):
        month_items = "".join(
            f'<li><a href="{esc(base + f"?year={year}&month={month}")}" data-filter data-year="{esc(year)}" data-month="{esc(month)}"><span>{MONTH_NAMES[int(month)]}</span><span class="tag-count">{month_count}</span></a></li>'
            for month, month_count in months
        )
        open_attr = " open" if index == 0 else ""
        year_items.append(
            f'<details class="archive-year"{open_attr}><summary><a href="{esc(base + f"?year={year}")}" data-filter data-year="{esc(year)}">{esc(year)}</a><span class="tag-count">{count}</span></summary><ul class="archive-months">{month_items}</ul></details>'
        )
    return (
        '<div class="sidebar-section">'
        '<h2 class="sidebar-title">Tags</h2>'
        f'<ul class="tag-list">{tag_items}</ul>'
        "</div>"
        '<div class="sidebar-section">'
        '<h2 class="sidebar-title">Time</h2>'
        f'<div class="archive">{"".join(year_items)}</div>'
        "</div>"
    )


def post_items(posts, show_section):
    items = []
    for post in posts:
        mark = ""
        if show_section:
            mark = f'<span class="post-section">{esc(SECTIONS[post["section"]]["label"])}</span>'
        items.append(
            '<li class="post-item">'
            '<div class="post-head">'
            f'<a class="post-title" href="{esc(post["url"])}">{esc(post["title"])}</a>'
            f'<time class="post-date" datetime="{esc(post["date"])}">{esc(post["date"])}</time>'
            f'{mark}'
            '</div>'
            f'<p class="post-summary">{esc(post["summary"])}</p>'
            '</li>'
        )
    return "".join(items)


def article_content(post):
    tags = ""
    if post["tags"]:
        base = f"/{post['section']}/"
        tag_links = "".join(
            f'<a href="{esc(base + "?tag=" + quote(tag, safe=""))}">{esc(tag)}</a>'
            for tag in post["tags"]
        )
        tags = f'<span class="post-tags">{tag_links}</span>'
    updated = ""
    if post.get("updated"):
        updated = f'<span class="post-updated">Updated {esc(post["updated"])}</span>'
    toc = post.get("toc_html", "")
    layout_class = "article-layout has-toc" if toc else "article-layout"
    fold = "true" if post.get("fold", True) else "false"
    zoom = "true" if post.get("zoom", True) else "false"
    return (
        f'<article class="post" data-fold="{fold}" data-zoom="{zoom}">'
        f'<h1>{esc(post["title"])}</h1>'
        f'<p class="post-meta"><time datetime="{esc(post["date"])}">{esc(post["date"])}</time>{updated}{tags}</p>'
        f'<div class="{layout_class}">{toc}<div class="article-body">{post["content"]}</div></div>'
        '</article>'
    )


def list_content(section, posts):
    label = SECTIONS[section]["label"]
    page_size = int(SITE.get("page_size", 10))
    if posts:
        list_html = f'<ul class="post-list" data-post-list>{post_items(posts, False)}</ul>'
        empty_text = "No posts match your filters."
        empty_attr = " hidden"
    else:
        list_html = '<ul class="post-list" data-post-list hidden></ul>'
        empty_text = "No posts yet."
        empty_attr = ""
    return (
        f'<div class="list-page" data-list-page data-section="{section}" data-posts-url="{esc(f"/{section}/posts.json")}" data-page-size="{page_size}">'
        f'<h1 class="page-title">{esc(label)}</h1>'
        '<div class="filter-status" data-filter-status hidden>Filters: <span data-filter-summary></span><button type="button" class="clear-filters" data-clear-filters>Clear all</button></div>'
        f'{list_html}'
        f'<p class="empty" data-empty{empty_attr}>{esc(empty_text)}</p>'
        '<nav class="pagination" data-pagination aria-label="Pagination" hidden></nav>'
        '</div>'
    )


def home_content(posts):
    if posts:
        return f'<ul class="post-list">{post_items(posts, True)}</ul>'
    return '<p class="empty">No posts yet.</p>'


def absolute_url(path):
    return SITE["site_url"].rstrip("/") + path


def absolutize_html(content):
    base = SITE["site_url"].rstrip("/")
    content = re.sub(
        r"""(\b(?:href|src)=["'])(/(?!/))""",
        lambda match: match.group(1) + base + match.group(2),
        content,
        flags=re.I,
    )

    def srcset_repl(match):
        candidates = []
        for candidate in match.group(2).split(","):
            parts = candidate.strip().split()
            if not parts:
                continue
            url = parts[0]
            if url.startswith("/") and not url.startswith("//"):
                url = base + url
            parts[0] = url
            candidates.append(" ".join(parts))
        return match.group(1) + ", ".join(candidates) + match.group(3)

    return re.sub(
        r"""(\bsrcset=["'])([^"']*)(["'])""",
        srcset_repl,
        content,
        flags=re.I,
    )


def feed_xml(posts, title, feed_url, alternate_url):
    feed = ET.Element("feed", {"xmlns": "http://www.w3.org/2005/Atom", "xml:lang": "en"})
    ET.SubElement(feed, "title").text = title
    ET.SubElement(feed, "subtitle").text = SITE["intro"]
    ET.SubElement(feed, "id").text = feed_url
    ET.SubElement(feed, "link", {"href": alternate_url, "rel": "alternate", "type": "text/html"})
    ET.SubElement(feed, "link", {"href": feed_url, "rel": "self", "type": "application/atom+xml"})
    author = ET.SubElement(feed, "author")
    ET.SubElement(author, "name").text = SITE.get("display_name", SITE["name"])
    ET.SubElement(feed, "generator").text = SITE["name"]
    if posts:
        updated = max(post.get("updated") or post["date"] for post in posts[:20])
        updated = f"{updated}T00:00:00+08:00"
    else:
        updated = f"{datetime.now().date().isoformat()}T00:00:00+08:00"
    ET.SubElement(feed, "updated").text = updated
    for post in posts[:20]:
        entry = ET.SubElement(feed, "entry")
        ET.SubElement(entry, "title").text = post["title"]
        ET.SubElement(entry, "id").text = absolute_url(post["url"])
        ET.SubElement(entry, "link", {"href": absolute_url(post["url"]), "rel": "alternate", "type": "text/html"})
        ET.SubElement(entry, "published").text = f"{post['date']}T00:00:00+08:00"
        entry_updated = post.get("updated") or post["date"]
        ET.SubElement(entry, "updated").text = f"{entry_updated}T00:00:00+08:00"
        ET.SubElement(entry, "summary").text = post["summary"]
        for tag in post["tags"]:
            ET.SubElement(entry, "category", {"term": tag})
        content = ET.SubElement(entry, "content", {"type": "html"})
        content.text = absolutize_html(strip_navigation(post["content"]))
    ET.indent(feed, space="  ")
    xml = '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(feed, encoding="unicode") + "\n"
    ET.fromstring(xml.encode("utf-8"))
    return xml


def render_shell(title, active, content, sidebar_extra="", search_action=None, list_js=False, article_page=False):
    site_name = SITE["name"]
    display_name = SITE.get("display_name", site_name)
    full_title = f"{title} - {site_name}" if title else site_name
    feed_href = "/feed.xml"
    if active == "blog":
        feed_href = "/blog/feed.xml"
    elif active == "notes":
        feed_href = "/notes/feed.xml"
    nav_items = [
        ("home", "Home", "/"),
        ("blog", "Blog", "/blog/"),
        ("notes", "Notes", "/notes/"),
        ("about", "About", "/about.html"),
    ]
    nav_html = ""
    for key, label, href in nav_items:
        current = ' class="is-active" aria-current="page"' if key == active else ""
        nav_html += f'<li><a href="{href}"{current}>{label}</a></li>'
    social_html = social_links()
    quote_html = ""
    if SITE.get("quote"):
        quote_html = f'<p class="site-quote">{esc(SITE["quote"])}</p>'
        source = SITE.get("quote_source", "")
        if source:
            quote_html += f'<p class="quote-source">—— {esc(source)}</p>'
    search_html = ""
    if search_action:
        placeholder = "Search Blog" if search_action == "/blog/" else "Search Notes"
        search_html = (
            f'<form class="search-form" action="{esc(search_action)}" method="get">'
            f'<input type="search" name="q" placeholder="{placeholder}" aria-label="Search">'
            '</form>'
        )
    scripts = '<script src="/site.js"></script>'
    if list_js:
        scripts += '<script src="/list.js"></script>'
    if article_page:
        scripts += '<script src="/article.js"></script>'
    has_math = 'class="arithmatex"' in content
    math_head = f"{MATH_CSS}\n" if has_math else ""
    if has_math:
        scripts += MATH_SCRIPTS
    favicon_svg = ""
    if (ROOT / "favicon.svg").exists():
        favicon_svg = '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
    layout_class = " article-page" if article_page else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{esc(SITE.get("intro", ""))}">
{favicon_svg}<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="alternate" type="application/atom+xml" title="{esc(site_name)}" href="{feed_href}">
<title>{esc(full_title)}</title>
{THEME_SCRIPT}
<link rel="stylesheet" href="/highlight.css">
<link rel="stylesheet" href="/style.css">
{math_head}</head>
<body>
<div class="layout{layout_class}">
<aside class="sidebar">
<div class="profile">
<a class="avatar" href="/about.html" aria-label="About {esc(site_name)}"><img src="{esc(SITE["avatar"])}" alt="{esc(site_name)}"></a>
<p class="display-name">{esc(display_name)}</p>
{social_html}
</div>
{sidebar_extra}
</aside>
<div class="main">
<header class="intro-card">
<a class="site-name" href="/">{esc(site_name)}</a>
{quote_html}
</header>
<nav class="top-nav" aria-label="Main navigation">
<ul class="nav-links">{nav_html}</ul>
<div class="nav-tools">{search_html}<button type="button" class="theme-toggle" aria-label="Toggle theme" title="Toggle theme"></button></div>
</nav>
<main class="content">{content}</main>
<footer class="site-footer">© {datetime.now().year} {esc(site_name)}</footer>
</div>
</div>
{scripts}
</body>
</html>
'''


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


def clean_section(directory):
    directory.mkdir(exist_ok=True)
    for path in directory.glob("*.html"):
        path.unlink()
    posts_json = directory / "posts.json"
    if posts_json.exists():
        posts_json.unlink()
    feed = directory / "feed.xml"
    if feed.exists():
        feed.unlink()


def build():
    hidden = hidden_link_names()
    if hidden:
        print("已隐藏（url 为空）：" + "、".join(hidden))
    else:
        print("已隐藏（url 为空）：无")
    for section in SECTIONS:
        clean_section(SECTIONS[section]["out"])
    section_posts = {}
    for section, info in SECTIONS.items():
        posts = []
        for path in sorted(info["src"].glob("*.md")):
            post = load_post(path, section)
            if post is not None:
                posts.append(post)
        posts.sort(key=lambda post: (post["date"], post["title"]), reverse=True)
        section_posts[section] = posts
        sidebar = sidebar_section(section, posts)
        for post in posts:
            page = render_shell(
                post["title"],
                section,
                article_content(post),
                sidebar,
                f"/{section}/",
                False,
                article_page=True,
            )
            (info["out"] / f"{post['slug']}.html").write_text(page, encoding="utf-8")
        json_posts = [
            {
                "title": post["title"],
                "url": post["url"],
                "date": post["date"],
                "tags": post["tags"],
                "summary": post["summary"],
                "text": post["text"],
            }
            for post in posts
        ]
        (info["out"] / "posts.json").write_text(
            json.dumps(json_posts, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        section_feed = feed_xml(
            posts,
            f"{SITE['name']} - {info['label']}",
            absolute_url(f"/{section}/feed.xml"),
            absolute_url(f"/{section}/"),
        )
        (info["out"] / "feed.xml").write_text(section_feed, encoding="utf-8")
        index_page = render_shell(
            info["label"],
            section,
            list_content(section, posts),
            sidebar,
            f"/{section}/",
            True,
        )
        (info["out"] / "index.html").write_text(index_page, encoding="utf-8")
    all_posts = [
        post
        for section in SECTIONS
        for post in section_posts[section]
    ]
    all_posts.sort(key=lambda post: (post["date"], post["title"]), reverse=True)
    home_page = render_shell(
        "",
        "home",
        home_content(all_posts[:int(SITE.get("home_limit", 8))]),
        "",
        None,
        False,
    )
    INDEX_OUT.write_text(home_page, encoding="utf-8")
    if not ABOUT_SRC.exists():
        raise SystemExit("src/about.md：文件不存在")
    about = read_document(ABOUT_SRC, auto_toc=False)
    about_page = render_shell(
        about["title"],
        "about",
        f'<article class="article-body about-content">{about["content"]}</article>',
        "",
        None,
        False,
    )
    ABOUT_OUT.write_text(about_page, encoding="utf-8")
    not_found_page = render_shell(
        "Page not found",
        "home",
        '<article class="post"><h1>Page not found</h1><p>The page you are looking for does not exist.</p><p><a href="/">Back to home</a></p></article>',
        "",
        None,
        False,
    )
    NOT_FOUND_OUT.write_text(not_found_page, encoding="utf-8")
    HIGHLIGHT_OUT.write_text(highlight_css(), encoding="utf-8")
    MATH_OUT.write_text(MATH_JS, encoding="utf-8")
    FEED_OUT.write_text(
        feed_xml(
            all_posts,
            SITE["name"],
            absolute_url("/feed.xml"),
            absolute_url("/"),
        ),
        encoding="utf-8",
    )
    print(f"文章数量：{len(all_posts)}")


if __name__ == "__main__":
    build()
