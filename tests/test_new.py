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
    assert path.read_text(encoding="utf-8") == "# 中文标题\n\n"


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
