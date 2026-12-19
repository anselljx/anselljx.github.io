import html
import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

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

CONFIG = {
    "name": "anselljx",
    "tagline": "写代码，也写点别的。",
    "home_limit": 8,
    "avatar": "/images/avatar.svg",
    "social": {
        "GitHub": "",
        "X": "",
        "LinkedIn": "",
    },
}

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


def esc(value):
    return html.escape(str(value), quote=True)


def read_document(path):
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
    if not date_value:
        missing.append("date")
    if missing:
        raise SystemExit(f"{rel}：文件头缺少字段：{'、'.join(missing)}")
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
    if len(text) > 90:
        return text[:90] + "…"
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


def load_post(path, section):
    document = read_document(path)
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
            f'{mark}'
            f'<time class="post-date" datetime="{esc(post["date"])}">{esc(post["date"])}</time>'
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
    if posts:
        list_html = f'<ul class="post-list" data-post-list>{post_items(posts, False)}</ul>'
        empty_text = "没有符合条件的文章。"
        empty_attr = " hidden"
    else:
        list_html = '<ul class="post-list" data-post-list hidden></ul>'
        empty_text = "这里还没有文章。"
        empty_attr = ""
    return (
        f'<div class="list-page" data-list-page data-section="{section}" data-posts-url="{esc(f"/{section}/posts.json")}">'
        f'<h1 class="page-title">{esc(label)}</h1>'
        '<div class="filter-status" data-filter-status hidden>当前筛选：<span data-filter-summary></span><button type="button" class="clear-filters" data-clear-filters>清除全部</button></div>'
        f'{list_html}'
        f'<p class="empty" data-empty{empty_attr}>{esc(empty_text)}</p>'
        '</div>'
    )


def home_content(posts):
    if posts:
        return f'<ul class="post-list">{post_items(posts, True)}</ul>'
    return '<p class="empty">这里还没有文章。</p>'


def render_shell(title, active, content, sidebar_extra="", search_action=None, list_js=False):
    site_name = CONFIG["name"]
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
    social_links = "".join(
        f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'
        for label, url in CONFIG["social"].items()
        if url
    )
    social_html = f'<nav class="social" aria-label="社交链接">{social_links}</nav>' if social_links else ""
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
<title>{esc(full_title)}</title>
{THEME_SCRIPT}
<link rel="stylesheet" href="/highlight.css">
<link rel="stylesheet" href="/style.css">
{math_head}</head>
<body>
<div class="layout">
<aside class="sidebar">
<a class="avatar" href="/about.html" aria-label="关于 {esc(site_name)}"><img src="{esc(CONFIG["avatar"])}" alt="{esc(site_name)}"></a>
{social_html}
{sidebar_extra}
</aside>
<div class="main">
<header class="intro-card">
<a class="site-name" href="/">{esc(site_name)}</a>
<p class="tagline">{esc(CONFIG["tagline"])}</p>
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
        home_content(all_posts[:CONFIG["home_limit"]]),
        "",
        None,
        False,
    )
    INDEX_OUT.write_text(home_page, encoding="utf-8")
    if not ABOUT_SRC.exists():
        raise SystemExit("src/about.md：文件不存在")
    about = read_document(ABOUT_SRC)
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
    print(f"文章数量：{len(all_posts)}")


if __name__ == "__main__":
    build()
