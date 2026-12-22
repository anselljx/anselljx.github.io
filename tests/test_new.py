import sys

import pytest

import new


def configure_new(monkeypatch, root):
    monkeypatch.setattr(new, "ROOT", root)
    monkeypatch.setattr(new, "SRC", root / "src")
    monkeypatch.setattr(new, "DRAFTS", root / "drafts")
    monkeypatch.setattr(new.shutil, "which", lambda name: None)


def test_make_slug():
    assert new.make_slug("Hello World") == "hello-world"


def test_chinese_title_requires_slug(monkeypatch, tmp_path):
    configure_new(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["new.py", "blog", "中文标题"])
    with pytest.raises(SystemExit, match="--slug"):
        new.main()


def test_chinese_title_with_slug(monkeypatch, tmp_path):
    configure_new(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["new.py", "blog", "中文标题", "--slug", "zh-post"])
    new.main()
    path = tmp_path / "src" / "blog" / "zh-post.md"
    content = path.read_text(encoding="utf-8")
    assert 'title: "中文标题"' in content
    assert "tags: []" in content
    assert 'id: "B' in content


def test_draft_is_created_under_drafts(monkeypatch, tmp_path):
    configure_new(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["new.py", "notes", "Draft Title", "--draft"])
    new.main()
    assert (tmp_path / "drafts" / "notes" / "draft-title.md").exists()
    assert not (tmp_path / "src" / "notes" / "draft-title.md").exists()


def test_existing_file_is_not_overwritten(monkeypatch, tmp_path):
    configure_new(monkeypatch, tmp_path)
    monkeypatch.setattr(sys, "argv", ["new.py", "blog", "Existing Post"])
    new.main()
    monkeypatch.setattr(sys, "argv", ["new.py", "blog", "Existing Post"])
    with pytest.raises(SystemExit, match="文件已存在"):
        new.main()


def test_id_sequence(monkeypatch, tmp_path):
    from datetime import date
    configure_new(monkeypatch, tmp_path)
    directory = new.SRC / "notes"
    directory.mkdir(parents=True)
    (directory / "guide.md").write_text('---\nid: "N2600"\n---\n', encoding="utf-8")
    assert new.next_id("notes", date(2026, 1, 1)) == "N2601"
    (directory / "post.md").write_text('---\nid: "N262R"\n---\n', encoding="utf-8")
    assert new.next_id("notes", date(2026, 1, 1)) == "N262S"
    assert new.next_id("notes", date(2027, 1, 1)) == "N2701"
    assert new.next_id("blog", date(2026, 1, 1)) == "B2601"
