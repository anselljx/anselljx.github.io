import json

import pytest

from blogkit import config


def read_site(root):
    return json.loads((root / "site.json").read_text(encoding="utf-8"))


def write_site(root, site):
    (root / "site.json").write_text(json.dumps(site, ensure_ascii=False, indent=2), encoding="utf-8")


def test_missing_required_field(project):
    site = read_site(project)
    del site["name"]
    write_site(project, site)
    with pytest.raises(config.SiteConfigError, match="缺少必填字段 name"):
        config.load_site(project)


def test_link_url_must_be_https_or_mailto(project):
    site = read_site(project)
    site["links"] = [{"name": "Bad", "url": "http://example.com", "icon": "github"}]
    write_site(project, site)
    with pytest.raises(config.SiteConfigError, match="必须以 https:// 或 mailto: 开头"):
        config.load_site(project)


def test_missing_icon_file(project):
    site = read_site(project)
    site["links"] = [{"name": "Missing", "url": "https://example.com", "icon": "missing"}]
    write_site(project, site)
    with pytest.raises(config.SiteConfigError, match="图标文件不存在"):
        config.load_site(project)


def test_hidden_link_may_have_missing_icon(project):
    site = read_site(project)
    site["links"] = [{"name": "Hidden", "url": "", "icon": "missing"}]
    write_site(project, site)
    assert config.load_site(project)["links"][0]["url"] == ""


def test_links_must_be_list(project):
    site = read_site(project)
    site["links"] = {}
    write_site(project, site)
    with pytest.raises(config.SiteConfigError, match="links 必须是列表"):
        config.load_site(project)


def test_site_url_must_be_https(project):
    site = read_site(project)
    site["site_url"] = "http://example.com"
    write_site(project, site)
    with pytest.raises(config.SiteConfigError, match="site_url 必须以 https:// 开头"):
        config.load_site(project)


def test_page_size_must_be_positive(project):
    site = read_site(project)
    site["page_size"] = 0
    write_site(project, site)
    with pytest.raises(config.SiteConfigError, match="page_size 必须是正整数"):
        config.load_site(project)
