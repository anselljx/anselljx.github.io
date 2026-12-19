import datetime
import os

import pytest

from blogkit import content


def test_front_matter_parses_tags_and_warns_unknown(project):
    text = "---\ntitle: T\ndate: 2026-01-02\ntags:\n  - a\n  - b\nunknown: x\n---\n\nBody"
    meta, body, warnings = content.split_front_matter(text, "post.md")
    assert meta["title"] == "T"
    assert meta["tags"] == ["a", "b"]
    assert warnings == ["警告：post.md：未知文件头字段 unknown"]
    assert body == "\nBody"


def test_missing_date_falls_back_to_mtime(project):
    path = project / "src" / "blog" / "fallback.md"
    path.write_text("# Fallback\n\nBody.\n", encoding="utf-8")
    timestamp = 1704067200
    os.utime(path, (timestamp, timestamp))
    document = content.read_document(path, project)
    expected = datetime.datetime.fromtimestamp(timestamp).date().isoformat()
    assert document["title"] == "Fallback"
    assert document["date"] == expected


def test_invalid_date_fails(project):
    path = project / "src" / "blog" / "bad-date.md"
    path.write_text("---\ndate: 2026/01/01\n---\n\nBody.\n", encoding="utf-8")
    with pytest.raises(content.ContentError, match="date 字段格式错误"):
        content.read_document(path, project)


def test_tags_must_be_list(project):
    path = project / "src" / "blog" / "bad-tags.md"
    path.write_text("---\ntags: alpha, beta\n---\n\nBody.\n", encoding="utf-8")
    with pytest.raises(content.ContentError, match="tags 必须是列表"):
        content.read_document(path, project)


def test_unknown_field_warning_is_printed(project, capsys):
    path = project / "src" / "blog" / "warning.md"
    path.write_text("---\nweird: value\n---\n\nBody.\n", encoding="utf-8")
    content.read_document(path, project)
    assert "未知文件头字段 weird" in capsys.readouterr().out


def test_title_falls_back_to_h1(project):
    path = project / "src" / "blog" / "h1.md"
    path.write_text("# First Heading\n\nBody.\n", encoding="utf-8")
    document = content.read_document(path, project)
    assert document["title"] == "First Heading"
    assert "First Heading" not in document["content"]


def test_validate_slug_rejects_bad_name(project):
    path = project / "src" / "blog" / "Bad Name.md"
    path.write_text("Body.\n", encoding="utf-8")
    with pytest.raises(content.ContentError, match="文件名不符合规则"):
        content.validate_slug(path, project)


def test_draft_flag_is_read(project):
    path = project / "src" / "blog" / "draft.md"
    path.write_text("---\ndraft: true\n---\n\nBody.\n", encoding="utf-8")
    assert content.read_document(path, project)["draft"] is True
