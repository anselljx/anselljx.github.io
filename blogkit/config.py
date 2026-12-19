import json
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SECTION_LABELS = {"blog": "Blog", "notes": "Notes"}
REQUIRED_FIELDS = ("name", "display_name", "intro", "avatar", "site_url", "page_size", "home_limit", "summary_length", "links")


class SiteConfigError(Exception):
    pass


def _require_string(site, field):
    value = site.get(field)
    if not isinstance(value, str):
        raise SiteConfigError(f"site.json：{field} 必须是字符串")
    if field in ("name", "display_name") and not value.strip():
        raise SiteConfigError(f"site.json：{field} 不能为空")
    return value


def _require_positive_int(site, field):
    value = site.get(field)
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise SiteConfigError(f"site.json：{field} 必须是正整数")
    return value


def _validate_links(site, root):
    links = site.get("links")
    if not isinstance(links, list):
        raise SiteConfigError("site.json：links 必须是列表")
    icons_dir = root / "static" / "images" / "icons"
    for index, link in enumerate(links):
        prefix = f"site.json：links[{index}]"
        if not isinstance(link, dict):
            raise SiteConfigError(f"{prefix} 必须是对象")
        for field in ("name", "url", "icon"):
            if field not in link:
                raise SiteConfigError(f"{prefix} 缺少必填字段 {field}")
        name = link.get("name")
        url = link.get("url")
        icon = link.get("icon")
        if not isinstance(name, str) or not name.strip():
            raise SiteConfigError(f"{prefix}.name 必须是非空字符串")
        if not isinstance(url, str):
            raise SiteConfigError(f"{prefix}.url 必须是字符串")
        if not isinstance(icon, str) or not icon.strip():
            raise SiteConfigError(f"{prefix}.icon 必须是非空字符串")
        if not re.fullmatch(r"[a-z0-9-]+", icon):
            raise SiteConfigError(f"{prefix}.icon 只能包含小写字母、数字和短横线")
        value = url.strip()
        if value and not (value.startswith("https://") or value.startswith("mailto:")):
            raise SiteConfigError(f"{prefix}.url 必须以 https:// 或 mailto: 开头，当前为：{value}")
        if value:
            icon_path = icons_dir / f"{icon}.svg"
            if not icon_path.exists():
                raise SiteConfigError(f"{prefix} 的图标文件不存在：{icon_path.relative_to(root).as_posix()}")
        color = link.get("color")
        if color is not None and not isinstance(color, str):
            raise SiteConfigError(f"{prefix}.color 必须是字符串")


def validate_site(site, root):
    if not isinstance(site, dict):
        raise SiteConfigError("site.json：顶层必须是 JSON 对象")
    for field in REQUIRED_FIELDS:
        if field not in site:
            raise SiteConfigError(f"site.json：缺少必填字段 {field}")
    _require_string(site, "name")
    _require_string(site, "display_name")
    _require_string(site, "intro")
    _require_string(site, "avatar")
    site_url = _require_string(site, "site_url")
    if not site_url.startswith("https://"):
        raise SiteConfigError(f"site.json：site_url 必须以 https:// 开头，当前为：{site_url}")
    _require_positive_int(site, "page_size")
    _require_positive_int(site, "home_limit")
    _require_positive_int(site, "summary_length")
    for field in ("quote", "quote_source"):
        if field in site and not isinstance(site[field], str):
            raise SiteConfigError(f"site.json：{field} 必须是字符串")
    site.setdefault("quote", "")
    site.setdefault("quote_source", "")
    _validate_links(site, root)
    return site


def load_site(root):
    path = root / "site.json"
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise SiteConfigError("site.json：文件不存在")
    try:
        site = json.loads(text)
    except json.JSONDecodeError as error:
        raise SiteConfigError(f"site.json：JSON 格式错误（第 {error.lineno} 行第 {error.colno} 列）：{error.msg}")
    return validate_site(site, root)


def hidden_link_names(site):
    names = []
    for link in site.get("links", []):
        if not str(link.get("url", "")).strip():
            names.append(str(link.get("name", "")))
    return names
