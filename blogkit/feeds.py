import re
import xml.etree.ElementTree as ET
from datetime import datetime

from .render import strip_navigation


def absolute_url(site, path):
    return site["site_url"].rstrip("/") + path


def absolutize_html(content, site):
    base = site["site_url"].rstrip("/")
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


def feed_xml(site, posts, title, feed_url, alternate_url):
    feed = ET.Element("feed", {"xmlns": "http://www.w3.org/2005/Atom", "xml:lang": "en"})
    ET.SubElement(feed, "title").text = title
    ET.SubElement(feed, "subtitle").text = site["intro"]
    ET.SubElement(feed, "id").text = feed_url
    ET.SubElement(feed, "link", {"href": alternate_url, "rel": "alternate", "type": "text/html"})
    ET.SubElement(feed, "link", {"href": feed_url, "rel": "self", "type": "application/atom+xml"})
    author = ET.SubElement(feed, "author")
    ET.SubElement(author, "name").text = site.get("display_name", site["name"])
    ET.SubElement(feed, "generator").text = site["name"]
    if posts:
        updated = max(post.get("updated") or post["date"] for post in posts[:20])
        updated = f"{updated}T00:00:00+08:00"
    else:
        updated = f"{datetime.now().date().isoformat()}T00:00:00+08:00"
    ET.SubElement(feed, "updated").text = updated
    for post in posts[:20]:
        entry = ET.SubElement(feed, "entry")
        ET.SubElement(entry, "title").text = post["title"]
        ET.SubElement(entry, "id").text = absolute_url(site, post["url"])
        ET.SubElement(entry, "link", {"href": absolute_url(site, post["url"]), "rel": "alternate", "type": "text/html"})
        ET.SubElement(entry, "published").text = f"{post['date']}T00:00:00+08:00"
        entry_updated = post.get("updated") or post["date"]
        ET.SubElement(entry, "updated").text = f"{entry_updated}T00:00:00+08:00"
        ET.SubElement(entry, "summary").text = post["summary"]
        for tag in post["tags"]:
            ET.SubElement(entry, "category", {"term": tag})
        content = ET.SubElement(entry, "content", {"type": "html"})
        content.text = absolutize_html(strip_navigation(post.get("feed_content", post["content"])), site)
    ET.indent(feed, space="  ")
    xml = '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(feed, encoding="unicode") + "\n"
    ET.fromstring(xml.encode("utf-8"))
    return xml
