import datetime
import re
import subprocess
from pathlib import Path

import yaml

from . import render

SLUG_RE = re.compile(r"^[a-z0-9-]+$")
KNOWN_FIELDS = {"title", "date", "tags", "summary", "draft", "updated", "toc", "fold", "zoom"}


class ContentError(Exception):
    pass


def validate_date(value, rel, field):
    if isinstance(value, datetime.datetime):
        return value.date().isoformat()
    if isinstance(value, datetime.date):
        return value.isoformat()
    if not isinstance(value, str):
        raise ContentError(f"{rel}：{field} 字段格式错误，应为 YYYY-MM-DD，当前为：{value}")
    value = value.strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ContentError(f"{rel}：{field} 字段格式错误，应为 YYYY-MM-DD，当前为：{value}")
    try:
        datetime.datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        raise ContentError(f"{rel}：{field} 字段不是有效日期：{value}")
    return value


def parse_bool(value, rel, field, default):
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered == "true":
            return True
        if lowered == "false":
            return False
    raise ContentError(f"{rel}：{field} 字段必须是 true 或 false，当前为：{value}")


def split_front_matter(text, rel):
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, text, []
    end = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            end = index
            break
    if end is None:
        raise ContentError(f"{rel}：文件头没有结束标记 ---")
    raw = "\n".join(lines[1:end])
    try:
        meta = yaml.safe_load(raw) if raw.strip() else {}
    except yaml.YAMLError as error:
        raise ContentError(f"{rel}：文件头 YAML 格式错误：{error}")
    if meta is None:
        meta = {}
    if not isinstance(meta, dict):
        raise ContentError(f"{rel}：文件头必须是 YAML 对象")
    warnings = []
    for key in meta:
        if key not in KNOWN_FIELDS:
            warnings.append(f"警告：{rel}：未知文件头字段 {key}")
    return meta, "\n".join(lines[end + 1:]), warnings


def strip_first_h1(body):
    lines = body.split("\n")
    in_fence = False
    for index, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if not in_fence and line.startswith("# "):
            title = line[2:].strip()
            if title:
                del lines[index]
                return title, "\n".join(lines)
    return None, body


def validate_slug(path, root):
    stem = path.stem
    if SLUG_RE.fullmatch(stem):
        return
    rel = path.relative_to(root).as_posix()
    suggested = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-") or "post"
    raise ContentError(f"{rel}：文件名不符合规则，只能包含小写英文字母、数字和短横线；建议改为 {suggested}.md")


def git_first_commit_date(path, root):
    rel = path.relative_to(root).as_posix()
    try:
        result = subprocess.run(
            ["git", "log", "--follow", "--diff-filter=A", "--format=%ad", "--date=short", "--", rel],
            cwd=root,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
    except (FileNotFoundError, OSError):
        return None
    if result.returncode != 0:
        return None
    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if not lines:
        return None
    return lines[-1]


def file_modified_date(path):
    return datetime.datetime.fromtimestamp(path.stat().st_mtime).date().isoformat()


def parse_tags(meta, rel):
    if "tags" not in meta or meta.get("tags") is None:
        return []
    value = meta["tags"]
    if not isinstance(value, list):
        raise ContentError(f"{rel}：tags 必须是列表")
    tags = []
    for item in value:
        if not isinstance(item, str):
            raise ContentError(f"{rel}：tags 列表中的每一项必须是字符串")
        tag = item.strip()
        if tag and tag not in tags:
            tags.append(tag)
    return tags


def read_document(path, root, auto_toc=True, draft_source=False, summary_length=60):
    rel = path.relative_to(root).as_posix()
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    meta, body, warnings = split_front_matter(text, rel)
    for warning in warnings:
        print(warning)
    title = meta.get("title")
    if title is None or (isinstance(title, str) and not title.strip()):
        h1_title, body = strip_first_h1(body)
        title = h1_title or path.stem.replace("-", " ").capitalize()
    elif not isinstance(title, str):
        raise ContentError(f"{rel}：title 必须是字符串")
    else:
        title = title.strip()
    if "date" in meta and meta.get("date") not in (None, ""):
        date_value = validate_date(meta["date"], rel, "date")
    else:
        date_value = git_first_commit_date(path, root) or file_modified_date(path)
    if "updated" in meta and meta.get("updated") not in (None, ""):
        updated_value = validate_date(meta["updated"], rel, "updated")
    else:
        updated_value = ""
    draft = parse_bool(meta.get("draft"), rel, "draft", False) or draft_source
    toc_setting = None
    if "toc" in meta:
        toc_setting = parse_bool(meta["toc"], rel, "toc", False)
    fold = parse_bool(meta.get("fold"), rel, "fold", True)
    zoom = parse_bool(meta.get("zoom"), rel, "zoom", True)
    tags = parse_tags(meta, rel)
    rendered = render.render_markdown(
        body,
        path,
        root,
        auto_toc=auto_toc,
        toc_setting=toc_setting,
        summary_length=summary_length,
    )
    summary = meta.get("summary")
    if summary is not None and not isinstance(summary, str):
        raise ContentError(f"{rel}：summary 必须是字符串")
    summary = summary.strip() if isinstance(summary, str) else ""
    if not summary:
        summary = rendered["summary"]
    return {
        "title": title,
        "date": date_value,
        "updated": updated_value,
        "tags": tags,
        "summary": summary,
        "text": rendered["text"],
        "content": rendered["content"],
        "feed_content": rendered["feed_content"],
        "draft": draft,
        "toc": toc_setting,
        "show_toc": rendered["show_toc"],
        "toc_html": rendered["toc_html"],
        "fold": fold,
        "zoom": zoom,
        "has_math": rendered["has_math"],
    }


def load_post(path, section, root, include_drafts=False, draft_source=False, summary_length=60):
    validate_slug(path, root)
    document = read_document(path, root, draft_source=draft_source, summary_length=summary_length)
    if document["draft"] and not include_drafts:
        print(f"已跳过草稿：{path.relative_to(root).as_posix()}")
        return None
    if draft_source and not include_drafts:
        return None
    document["slug"] = path.stem
    document["section"] = section
    document["url"] = f"/{section}/{path.stem}.html"
    return document
