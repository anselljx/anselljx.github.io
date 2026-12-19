import json
import xml.etree.ElementTree as ET

from blogkit import site


def test_posts_json_structure(project):
    site.build_site(project)
    posts = json.loads((project / "dist" / "blog" / "posts.json").read_text(encoding="utf-8"))
    assert posts == [
        {
            "title": "Hello",
            "url": "/blog/hello.html",
            "date": "2026-01-02",
            "tags": ["alpha"],
            "summary": "Hello body.",
            "text": "Hello body.",
        }
    ]


def test_feed_is_valid_and_contains_latest(project):
    site.build_site(project)
    tree = ET.parse(project / "dist" / "feed.xml")
    root = tree.getroot()
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    entries = root.findall("atom:entry", ns)
    assert root.find("atom:title", ns).text == "Test Site"
    assert entries[0].find("atom:title", ns).text == "Note"
    assert entries[1].find("atom:title", ns).text == "Hello"
    assert root.find("atom:author/atom:name", ns).text == "Test User"


def test_tags_and_archive_counts():
    posts = [
        {"tags": ["a"], "date": "2026-01-01"},
        {"tags": ["a", "b"], "date": "2026-02-01"},
    ]
    assert site.tag_counts(posts) == [("a", 2), ("b", 1)]
    assert site.archive_counts(posts) == [("2026", 2, [("02", 1), ("01", 1)])]


def test_sidebar_data_contains_tag_and_year_links(project):
    site.build_site(project)
    sidebar = site.sidebar_data("blog", site.load_posts(project, "blog", site.config.load_site(project), False))
    assert sidebar["tags"][0]["href"] == "/blog/?tag=alpha"
    assert sidebar["archive"][0]["href"] == "/blog/?year=2026"
    html = (project / "dist" / "blog" / "index.html").read_text(encoding="utf-8")
    assert "?tag=alpha" in html
    assert "?year=2026" in html


def test_draft_filtering_and_preview(project_factory, tmp_path):
    posts = [
        ("blog", "published.md", "---\ntitle: Published\ndate: 2026-01-02\ntags: [pub]\n---\n\nPublished.\n"),
        ("blog", "secret.md", "---\ntitle: Secret\ndate: 2026-01-03\ntags: [secret]\ndraft: true\n---\n\nSecret.\n"),
    ]
    drafts = [("blog", "local.md", "---\ntitle: Local\ndate: 2026-01-04\ntags: [local]\n---\n\nLocal.\n")]
    root = project_factory(tmp_path, posts=posts, drafts=drafts)
    site.build_site(root)
    dist = root / "dist"
    assert not (dist / "blog" / "secret.html").exists()
    assert not (dist / "blog" / "local.html").exists()
    titles = [post["title"] for post in json.loads((dist / "blog" / "posts.json").read_text(encoding="utf-8"))]
    assert titles == ["Published"]
    feed = (dist / "feed.xml").read_text(encoding="utf-8")
    assert "Secret" not in feed
    assert "Local" not in feed
    index = (dist / "blog" / "index.html").read_text(encoding="utf-8")
    assert "?tag=secret" not in index
    assert "?tag=local" not in index
    site.build_site(root, include_drafts=True)
    assert (dist / "blog" / "secret.html").exists()
    assert (dist / "blog" / "local.html").exists()
    titles = [post["title"] for post in json.loads((dist / "blog" / "posts.json").read_text(encoding="utf-8"))]
    assert set(titles) == {"Published", "Secret", "Local"}


def test_html_escaping(project_factory, tmp_path):
    posts = [
        (
            "blog",
            "escape.md",
            "---\ntitle: \"<tag> & 'quote'\"\ndate: 2026-01-02\nsummary: \"I'd <x>\"\ntags: [escape]\n---\n\nBody.\n",
        )
    ]
    root = project_factory(tmp_path, posts=posts)
    site.build_site(root)
    article = (root / "dist" / "blog" / "escape.html").read_text(encoding="utf-8")
    listing = (root / "dist" / "blog" / "index.html").read_text(encoding="utf-8")
    assert "&lt;tag&gt; &amp; &#x27;quote&#x27;" in article
    assert "I&#x27;d &lt;x&gt;" in listing


def test_build_writes_dist_and_clears_stale(project):
    (project / "static" / "style.css").write_text("body {}\n", encoding="utf-8")
    site.build_site(project)
    dist = project / "dist"
    assert (dist / "index.html").exists()
    assert (dist / "style.css").read_text(encoding="utf-8") == "body {}\n"
    assert (dist / ".nojekyll").exists()
    assert not (project / "index.html").exists()
    (dist / "stale.txt").write_text("old", encoding="utf-8")
    site.build_site(project)
    assert not (dist / "stale.txt").exists()
