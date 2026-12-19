import copy
import json
import shutil
import sys
from pathlib import Path

import pytest
from PIL import Image

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

BASE_SITE = {
    "name": "Test Site",
    "display_name": "Test User",
    "intro": "Test intro",
    "quote": "Test quote",
    "quote_source": "Test source",
    "avatar": "/images/avatar.jpg",
    "site_url": "https://example.com",
    "page_size": 2,
    "home_limit": 2,
    "summary_length": 60,
    "links": [],
}

DEFAULT_POSTS = [
    (
        "blog",
        "hello.md",
        "---\ntitle: Hello\ndate: 2026-01-02\ntags: [alpha]\n---\n\nHello body.\n",
    ),
    (
        "notes",
        "note.md",
        "---\ntitle: Note\ndate: 2026-01-03\ntags: [beta]\n---\n\nNote body.\n",
    ),
]


def write_site(root, site):
    (root / "site.json").write_text(json.dumps(site, ensure_ascii=False, indent=2), encoding="utf-8")


def make_project(tmp_path, posts=None, drafts=None, links=None, site_overrides=None):
    root = tmp_path
    shutil.copytree(PROJECT_ROOT / "templates", root / "templates")
    (root / "static").mkdir()
    (root / "src" / "blog").mkdir(parents=True)
    (root / "src" / "notes").mkdir(parents=True)
    (root / "src" / "about.md").write_text("# About\n\nAbout text.\n", encoding="utf-8")
    site = copy.deepcopy(BASE_SITE)
    if links is not None:
        site["links"] = links
    if site_overrides:
        site.update(site_overrides)
    write_site(root, site)
    for section, filename, text in DEFAULT_POSTS if posts is None else posts:
        directory = root / "src" / section
        directory.mkdir(parents=True, exist_ok=True)
        (directory / filename).write_text(text, encoding="utf-8")
    for section, filename, text in drafts or []:
        directory = root / "drafts" / section
        directory.mkdir(parents=True, exist_ok=True)
        (directory / filename).write_text(text, encoding="utf-8")
    return root


def make_favicon(path, size):
    image = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if path.suffix.lower() == ".ico":
        image.save(path, format="ICO", sizes=[(16, 16)])
    else:
        image.save(path, format="PNG")


def make_dist_root(tmp_path):
    root = tmp_path
    dist = root / "dist"
    dist.mkdir()
    index = '<!doctype html><html><head><link rel="icon" href="/favicon.ico"></head><body></body></html>'
    for name in ("index.html", "about.html", "404.html"):
        (dist / name).write_text(index, encoding="utf-8")
    for section in ("blog", "notes"):
        directory = dist / section
        directory.mkdir()
        (directory / "posts.json").write_text("[]", encoding="utf-8")
        (directory / "feed.xml").write_text('<feed xmlns="http://www.w3.org/2005/Atom"></feed>', encoding="utf-8")
    (dist / "feed.xml").write_text('<feed xmlns="http://www.w3.org/2005/Atom"></feed>', encoding="utf-8")
    make_favicon(dist / "favicon.ico", 16)
    make_favicon(dist / "favicon-32.png", 32)
    make_favicon(dist / "apple-touch-icon.png", 180)
    return root


@pytest.fixture
def project(tmp_path):
    return make_project(tmp_path)


@pytest.fixture
def project_factory():
    return make_project


@pytest.fixture
def dist_factory():
    return make_dist_root
