import datetime
import html
import json
import re
from pathlib import Path
from urllib.parse import quote

from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

from . import assets, config, content, feeds, render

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
DEFAULT_ICON_COLORS = {
    "github": "#181717",
    "linkedin": "#0A66C2",
    "youtube": "#FF0000",
    "substack": "#FF6719",
    "rss": "#FFA500",
    "gmail": "#EA4335",
}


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


def icon_svg(icon, root):
    path = root / "static" / "images" / "icons" / f"{icon}.svg"
    raw = path.read_text(encoding="utf-8-sig")
    raw = re.sub(r"<\?xml[^>]*\?>", "", raw, flags=re.S)
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = clean_svg_colors(raw)
    return re.sub(r"<svg\b([^>]*)>", clean_svg_root, raw, count=1, flags=re.S).strip()


def social_data(site, root):
    items = []
    for link in site.get("links", []):
        url = str(link.get("url", "")).strip()
        if not url:
            continue
        name = str(link.get("name", ""))
        icon = str(link.get("icon", ""))
        color = str(link.get("color") or DEFAULT_ICON_COLORS.get(icon, "")).strip()
        external = url.startswith("https://")
        href = Markup(render.encode_mailto_url(url)) if url.startswith("mailto:") else url
        items.append(
            {
                "name": name,
                "href": href,
                "svg": icon_svg(icon, root),
                "color": color,
                "target": external,
                "rel": "noopener noreferrer" if external else "",
                "dark": bool(color) and is_dark_on_dark(color),
            }
        )
    return items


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


def sidebar_data(section, posts):
    base = f"/{section}/"
    tags = [
        {"name": tag, "href": base + "?tag=" + quote(tag, safe=""), "count": count}
        for tag, count in tag_counts(posts)
    ]
    archive = []
    for index, (year, count, months) in enumerate(archive_counts(posts)):
        archive.append(
            {
                "name": year,
                "href": base + f"?year={year}",
                "count": count,
                "open": index == 0,
                "months": [
                    {
                        "name": month,
                        "label": MONTH_NAMES[int(month)],
                        "href": base + f"?year={year}&month={month}",
                        "count": month_count,
                    }
                    for month, month_count in months
                ],
            }
        )
    return {"base": base, "tags": tags, "archive": archive}


def tag_links(post):
    base = f"/{post['section']}/"
    return [{"name": tag, "href": base + "?tag=" + quote(tag, safe="")} for tag in post["tags"]]


def finalize(value):
    if isinstance(value, Markup):
        return value
    if isinstance(value, str):
        return Markup(html.escape(value, quote=True))
    return value


def render_page(root, template_name, title, active, extra=None, sidebar=None, search_action=None, list_js=False, article_page=False, has_math=False):
    environment = Environment(
        loader=FileSystemLoader(str(root / "templates")),
        autoescape=True,
        keep_trailing_newline=True,
        finalize=finalize,
    )
    site = extra["site"]
    feed_href = "/feed.xml"
    if active == "blog":
        feed_href = "/blog/feed.xml"
    elif active == "notes":
        feed_href = "/notes/feed.xml"
    search_placeholder = "Search Blog" if search_action == "/blog/" else "Search Notes"
    context = {
        "site": site,
        "site_name": site["name"],
        "display_name": site["display_name"],
        "full_title": f"{title} - {site['name']}" if title else site["name"],
        "active": active,
        "feed_href": feed_href,
        "search_action": search_action,
        "search_placeholder": search_placeholder,
        "sidebar": sidebar,
        "article_page": article_page,
        "list_js": list_js,
        "has_math": has_math,
        "favicon_svg": (root / "static" / "favicon.svg").exists(),
        "social": extra.get("social", []),
        "year": datetime.datetime.now().year,
    }
    if extra:
        context.update(extra)
    return environment.get_template(template_name).render(**context)


def load_posts(root, section, site, include_drafts):
    posts = []
    index_by_slug = {}
    src_dir = root / "src" / section
    if src_dir.exists():
        for path in sorted(src_dir.glob("*.md")):
            post = content.load_post(path, section, root, include_drafts=include_drafts, summary_length=site["summary_length"])
            if post is None:
                continue
            posts.append(post)
            index_by_slug[post["slug"]] = len(posts) - 1
    if include_drafts:
        drafts_dir = root / "drafts" / section
        if drafts_dir.exists():
            for path in sorted(drafts_dir.glob("*.md")):
                post = content.load_post(path, section, root, include_drafts=True, draft_source=True, summary_length=site["summary_length"])
                if post is None:
                    continue
                if post["slug"] in index_by_slug:
                    posts[index_by_slug[post["slug"]]] = post
                else:
                    index_by_slug[post["slug"]] = len(posts)
                    posts.append(post)
    for post in posts:
        post["section_label"] = config.SECTION_LABELS[post["section"]]
    posts.sort(key=lambda post: (post["date"], post["title"]), reverse=True)
    return posts


def build_site(root=None, include_drafts=False):
    root = Path(root) if root is not None else config.PROJECT_ROOT
    site = config.load_site(root)
    hidden = config.hidden_link_names(site)
    if hidden:
        print("已隐藏（url 为空）：" + "、".join(hidden))
    else:
        print("已隐藏（url 为空）：无")
    dist = root / "dist"
    assets.clean_dist(dist)
    assets.copy_static(root / "static", dist)
    assets.write_nojekyll(dist)
    social = social_data(site, root)
    section_posts = {}
    for section in config.SECTION_LABELS:
        posts = load_posts(root, section, site, include_drafts)
        section_posts[section] = posts
        sidebar = sidebar_data(section, posts)
        target_dir = dist / section
        target_dir.mkdir(parents=True, exist_ok=True)
        for post in posts:
            post["tag_links"] = tag_links(post)
            page = render_page(
                root,
                "article.html",
                post["title"],
                section,
                extra={"site": site, "social": social, "post": post},
                sidebar=sidebar,
                search_action=f"/{section}/",
                article_page=True,
                has_math=post["has_math"],
            )
            (target_dir / f"{post['slug']}.html").write_text(page, encoding="utf-8")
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
        (target_dir / "posts.json").write_text(
            json.dumps(json_posts, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        section_feed = feeds.feed_xml(
            site,
            posts,
            f"{site['name']} - {config.SECTION_LABELS[section]}",
            feeds.absolute_url(site, f"/{section}/feed.xml"),
            feeds.absolute_url(site, f"/{section}/"),
        )
        (target_dir / "feed.xml").write_text(section_feed, encoding="utf-8")
        index_page = render_page(
            root,
            "list.html",
            config.SECTION_LABELS[section],
            section,
            extra={
                "site": site,
                "social": social,
                "posts": posts,
                "section": section,
                "label": config.SECTION_LABELS[section],
                "page_size": site["page_size"],
                "show_section": False,
            },
            sidebar=sidebar,
            search_action=f"/{section}/",
            list_js=True,
        )
        (target_dir / "index.html").write_text(index_page, encoding="utf-8")
    all_posts = [post for section in config.SECTION_LABELS for post in section_posts[section]]
    all_posts.sort(key=lambda post: (post["date"], post["title"]), reverse=True)
    home_posts = all_posts[:site["home_limit"]]
    home_page = render_page(
        root,
        "home.html",
        "",
        "home",
        extra={"site": site, "social": social, "posts": home_posts, "show_section": True},
    )
    (dist / "index.html").write_text(home_page, encoding="utf-8")
    about_path = root / "src" / "about.md"
    if not about_path.exists():
        raise content.ContentError("src/about.md：文件不存在")
    about = content.read_document(about_path, root, auto_toc=False, summary_length=site["summary_length"])
    about_page = render_page(
        root,
        "about.html",
        about["title"],
        "about",
        extra={"site": site, "social": social, "about": about},
        has_math=about["has_math"],
    )
    (dist / "about.html").write_text(about_page, encoding="utf-8")
    not_found_page = render_page(
        root,
        "404.html",
        "Page not found",
        "home",
        extra={"site": site, "social": social},
    )
    (dist / "404.html").write_text(not_found_page, encoding="utf-8")
    (dist / "highlight.css").write_text(render.highlight_css(), encoding="utf-8")
    (dist / "math.js").write_text(render.MATH_JS, encoding="utf-8")
    root_feed = feeds.feed_xml(
        site,
        all_posts,
        site["name"],
        feeds.absolute_url(site, "/feed.xml"),
        feeds.absolute_url(site, "/"),
    )
    (dist / "feed.xml").write_text(root_feed, encoding="utf-8")
    print(f"文章数量：{len(all_posts)}")
