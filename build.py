import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from urllib.parse import quote, unquote

import markdown
from pygments.formatters import HtmlFormatter

ROOT = Path(__file__).parent
SRC = ROOT / "src"
SECTIONS = {
    "blog": {"label": "Blog", "src": SRC / "blog", "out": ROOT / "blog"},
    "notes": {"label": "Notes", "src": SRC / "notes", "out": ROOT / "notes"},
}
ABOUT_SRC = SRC / "about.md"
ABOUT_OUT = ROOT / "about.html"
INDEX_OUT = ROOT / "index.html"
HIGHLIGHT_OUT = ROOT / "highlight.css"
MATH_OUT = ROOT / "math.js"
FEED_OUT = ROOT / "feed.xml"
SITE_FILE = ROOT / "site.json"

MARKDOWN_EXTENSIONS = ["fenced_code", "codehilite", "tables", "pymdownx.arithmatex"]
MARKDOWN_CONFIG = {
    "codehilite": {
        "guess_lang": False,
        "pygments_style": "monokai",
    },
    "pymdownx.arithmatex": {
        "generic": True,
    },
}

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

ICONS = {
    "github": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/></svg>',
    "substack": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M22.539 8.242H1.46V5.406h21.08v2.836zM1.46 10.812V24L12 18.11 22.54 24V10.812H1.46zM22.54 0H1.46v2.836h21.08V0z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><path fill="currentColor" d="M5.2 8.6H2.1V20h3.1V8.6zM3.65 3.5a1.8 1.8 0 1 0 0 3.6 1.8 1.8 0 0 0 0-3.6zM20.9 13.2c0-3.1-1.7-5-4.3-5-1.6 0-2.8.9-3.4 2v-1.6H10.1V20h3.1v-5.9c0-1.4.6-2.4 1.9-2.4 1.2 0 1.8.9 1.8 2.4V20h3.1v-6.8z"/></svg>',
    "rss": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M4.5 10.5a9 9 0 0 1 9 9"/><path d="M4.5 4.5a15 15 0 0 1 15 15"/><circle cx="6" cy="18" r="2" fill="currentColor" stroke="none"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5 12 13l8.5-6.5"/></svg>',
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
    site.setdefault("avatar", "/images/avatar.svg")
    site.setdefault("page_size", 10)
    site.setdefault("summary_length", 60)
    site.setdefault("home_limit", 8)
    site.setdefault("links", [])
    return site


SITE = load_site()


def icon_svg(icon, name):
    svg = ICONS.get(icon)
    if svg:
        return svg
    letter = esc((name or "?").strip()[:1].upper() or "?")
    return f'<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false"><text x="12" y="17" text-anchor="middle" font-family="Verdana, sans-serif" font-size="14" font-weight="700" fill="currentColor">{letter}</text></svg>'


def social_links():
    items = []
    for link in SITE.get("links", []):
        url = str(link.get("url", "")).strip()
        if not url:
            continue
        name = str(link.get("name", ""))
        icon = str(link.get("icon", ""))
        external = not url.startswith("/")
        attrs = f' href="{esc(url)}" aria-label="{esc(name)}" title="{esc(name)}"'
        if external:
            attrs += ' target="_blank" rel="noopener noreferrer"'
        items.append(f"<a{attrs}>{icon_svg(icon, name)}</a>")
    if not items:
        return ""
    return f'<nav class="social" aria-label="社交链接">{"".join(items)}</nav>'


def read_document(path, require_date=True):
    rel = path.relative_to(ROOT).as_posix()
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        raise SystemExit(f"{rel}：缺少文件头，文章开头需要用 --- 包住 title 和 date")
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
    body = "\n".join(lines[end + 1:])
    title = meta.get("title", "").strip()
    date_value = meta.get("date", "").strip()
    missing = []
    if not title:
        missing.append("title")
    if require_date and not date_value:
        missing.append("date")
    if missing:
        raise SystemExit(f"{rel}：文件头缺少字段：{'、'.join(missing)}")
    if date_value:
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date_value):
            raise SystemExit(f"{rel}：date 字段格式错误，应为 YYYY-MM-DD，当前为：{date_value}")
        try:
            datetime.strptime(date_value, "%Y-%m-%d")
        except ValueError:
            raise SystemExit(f"{rel}：date 字段不是有效日期：{date_value}")
    tags = parse_tags(meta.get("tags", ""))
    content = markdown.markdown(
        body,
        extensions=MARKDOWN_EXTENSIONS,
        extension_configs=MARKDOWN_CONFIG,
    )
    summary = meta.get("summary", "").strip()
    if not summary:
        summary = make_auto_summary(content)
    return {
        "title": title,
        "date": date_value,
        "tags": tags,
        "summary": summary,
        "text": plain_text(content),
        "content": content,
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
    text = first_paragraph_text(content)
    length = int(SITE.get("summary_length", 60))
    if len(text) > length:
        return text[:length] + "…"
    return text


def plain_text(content):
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


def warn_missing_images(path, content):
    rel = path.relative_to(ROOT).as_posix()
    pattern = re.compile(r"""src=["'](/images/[^"']+)["']""")
    for match in pattern.finditer(content):
        image = match.group(1)
        clean = unquote(image.split("#", 1)[0].split("?", 1)[0])
        target = ROOT / clean.lstrip("/")
        if not target.exists():
            print(f"警告：{rel} 引用的图片 {image} 不存在")


def load_post(path, section):
    document = read_document(path)
    slug = path.stem
    document["slug"] = slug
    document["section"] = section
    document["url"] = f"/{section}/{quote(slug, safe='')}.html"
    warn_missing_images(path, document["content"])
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
            f'<li><a href="{esc(base + f"?year={year}&month={month}")}" data-filter data-year="{esc(year)}" data-month="{esc(month)}"><span>{int(month)} 月</span><span class="tag-count">{month_count}</span></a></li>'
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
    return (
        '<article class="post">'
        f'<h1>{esc(post["title"])}</h1>'
        f'<p class="post-meta"><time datetime="{esc(post["date"])}">{esc(post["date"])}</time>{tags}</p>'
        f'<div class="article-body">{post["content"]}</div>'
        '</article>'
    )


def list_content(section, posts):
    label = SECTIONS[section]["label"]
    page_size = int(SITE.get("page_size", 10))
    if posts:
        list_html = f'<ul class="post-list" data-post-list>{post_items(posts, False)}</ul>'
        empty_text = "没有符合条件的文章。"
        empty_attr = " hidden"
    else:
        list_html = '<ul class="post-list" data-post-list hidden></ul>'
        empty_text = "这里还没有文章。"
        empty_attr = ""
    return (
        f'<div class="list-page" data-list-page data-section="{section}" data-posts-url="{esc(f"/{section}/posts.json")}" data-page-size="{page_size}">'
        f'<h1 class="page-title">{esc(label)}</h1>'
        '<div class="filter-status" data-filter-status hidden>当前筛选：<span data-filter-summary></span><button type="button" class="clear-filters" data-clear-filters>清除全部</button></div>'
        f'{list_html}'
        f'<p class="empty" data-empty{empty_attr}>{esc(empty_text)}</p>'
        '<nav class="pagination" data-pagination aria-label="分页" hidden></nav>'
        '</div>'
    )


def home_content(posts):
    if posts:
        return f'<ul class="post-list">{post_items(posts, True)}</ul>'
    return '<p class="empty">这里还没有文章。</p>'


def absolute_url(path):
    return SITE["site_url"].rstrip("/") + path


def absolutize_html(content):
    base = SITE["site_url"].rstrip("/")
    pattern = re.compile(r"""(\b(?:href|src)=["'])(/(?!/))""", re.I)
    return pattern.sub(lambda match: match.group(1) + base + match.group(2), content)


def feed_xml(posts):
    site_url = SITE["site_url"].rstrip("/")
    feed = ET.Element("feed", {"xmlns": "http://www.w3.org/2005/Atom", "xml:lang": "zh-CN"})
    ET.SubElement(feed, "title").text = SITE["name"]
    ET.SubElement(feed, "subtitle").text = SITE["intro"]
    ET.SubElement(feed, "id").text = site_url + "/"
    ET.SubElement(feed, "link", {"href": site_url + "/", "rel": "alternate", "type": "text/html"})
    ET.SubElement(feed, "link", {"href": site_url + "/feed.xml", "rel": "self", "type": "application/atom+xml"})
    author = ET.SubElement(feed, "author")
    ET.SubElement(author, "name").text = SITE["name"]
    if posts:
        updated = f"{posts[0]['date']}T00:00:00+08:00"
    else:
        updated = f"{datetime.now().date().isoformat()}T00:00:00+08:00"
    ET.SubElement(feed, "updated").text = updated
    for post in posts[:20]:
        entry = ET.SubElement(feed, "entry")
        ET.SubElement(entry, "title").text = post["title"]
        ET.SubElement(entry, "link", {"href": absolute_url(post["url"]), "rel": "alternate", "type": "text/html"})
        ET.SubElement(entry, "id").text = absolute_url(post["url"])
        ET.SubElement(entry, "updated").text = f"{post['date']}T00:00:00+08:00"
        ET.SubElement(entry, "summary").text = post["summary"]
        content = ET.SubElement(entry, "content", {"type": "html"})
        content.text = absolutize_html(post["content"])
    ET.indent(feed, space="  ")
    xml = '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(feed, encoding="unicode") + "\n"
    ET.fromstring(xml.encode("utf-8"))
    return xml


def render_shell(title, active, content, sidebar_extra="", search_action=None, list_js=False):
    site_name = SITE["name"]
    full_title = f"{title} - {site_name}" if title else site_name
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
        source = SITE.get("quote_source", "")
        source_html = f'<span class="quote-source"> — {esc(source)}</span>' if source else ""
        quote_html = f'<p class="site-quote">{esc(SITE["quote"])}{source_html}</p>'
    search_html = ""
    if search_action:
        search_html = (
            f'<form class="search-form" action="{esc(search_action)}" method="get">'
            '<input type="search" name="q" placeholder="搜索" aria-label="搜索">'
            '</form>'
        )
    scripts = '<script src="/site.js"></script>'
    if list_js:
        scripts += '<script src="/list.js"></script>'
    has_math = 'class="arithmatex"' in content
    math_head = f"{MATH_CSS}\n" if has_math else ""
    if has_math:
        scripts += MATH_SCRIPTS
    return f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:,">
<link rel="alternate" type="application/atom+xml" title="{esc(site_name)}" href="/feed.xml">
<title>{esc(full_title)}</title>
{THEME_SCRIPT}
<link rel="stylesheet" href="/highlight.css">
<link rel="stylesheet" href="/style.css">
{math_head}</head>
<body>
<div class="layout">
<aside class="sidebar">
<a class="avatar" href="/about.html" aria-label="关于 {esc(site_name)}"><img src="{esc(SITE["avatar"])}" alt="{esc(site_name)}"></a>
{social_html}
{sidebar_extra}
</aside>
<div class="main">
<header class="intro-card">
<a class="site-name" href="/">{esc(site_name)}</a>
<p class="tagline">{esc(SITE["intro"])}</p>
{quote_html}
</header>
<nav class="top-nav" aria-label="主导航">
<ul class="nav-links">{nav_html}</ul>
<div class="nav-tools">{search_html}<button type="button" class="theme-toggle" aria-label="切换深浅色" title="切换深浅色"></button></div>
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


def build():
    for section in SECTIONS:
        clean_section(SECTIONS[section]["out"])
    section_posts = {}
    for section, info in SECTIONS.items():
        posts = [load_post(path, section) for path in sorted(info["src"].glob("*.md"))]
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
    about = read_document(ABOUT_SRC, require_date=False)
    warn_missing_images(ABOUT_SRC, about["content"])
    about_page = render_shell(
        about["title"],
        "about",
        f'<article class="article-body about-content">{about["content"]}</article>',
        "",
        None,
        False,
    )
    ABOUT_OUT.write_text(about_page, encoding="utf-8")
    HIGHLIGHT_OUT.write_text(highlight_css(), encoding="utf-8")
    MATH_OUT.write_text(MATH_JS, encoding="utf-8")
    FEED_OUT.write_text(feed_xml(all_posts), encoding="utf-8")
    print(f"文章数量：{len(all_posts)}")


if __name__ == "__main__":
    build()
