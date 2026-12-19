import argparse
import datetime
import difflib
import json
import re
import shutil
from pathlib import Path

from blogkit import content

ROOT = Path(__file__).parent
SECTIONS = ("blog", "notes")
IMAGE_RE = re.compile(r"(?:\.\./)*static/images/[^\s\"'<>)]+|/images/[^\s\"'<>)]+")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")
INLINE_CODE_RE = re.compile(r"`+[^`\n]*`+")


def read_text(path):
    return path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")


def strip_code(text):
    lines = []
    fence_char = None
    fence_length = 0
    for line in text.split("\n"):
        match = FENCE_RE.match(line)
        if match:
            token = match.group(1)
            if fence_char is None:
                fence_char = token[0]
                fence_length = len(token)
                continue
            if token[0] == fence_char and len(token) >= fence_length:
                fence_char = None
                fence_length = 0
                continue
        if fence_char is None:
            lines.append(line)
    return INLINE_CODE_RE.sub("", "\n".join(lines))


def resolve_image(raw, path, root):
    raw = raw.strip()
    if raw.startswith("/images/"):
        target = root / "static" / raw.lstrip("/")
    elif "static/images/" in raw:
        index = raw.index("static/images/")
        target = root / "static" / raw[index + len("static/"):]
    else:
        target = (path.parent / raw).resolve()
    try:
        target = target.resolve()
        target.relative_to(root / "static" / "images")
    except ValueError:
        return None
    return target


def image_refs(path, root):
    text = strip_code(read_text(path))
    result = set()
    for match in IMAGE_RE.finditer(text):
        target = resolve_image(match.group(0), path, root)
        if target is not None and target.is_file():
            result.add(target.relative_to(root).as_posix())
    return result


def protected_images(root):
    protected = {}

    def add(rel, reason):
        target = root / rel
        if target.is_file() and rel not in protected:
            protected[rel] = reason

    def scan(path, reason):
        if path.is_file():
            for rel in image_refs(path, root):
                if rel not in protected:
                    protected[rel] = reason

    scan(root / "src" / "about.md", "被 about.md 引用")
    for path in sorted((root / "templates").rglob("*.html")):
        scan(path, f"被模板 {path.relative_to(root).as_posix()} 引用")
    for path in sorted((root / "drafts").rglob("*.md")):
        scan(path, f"被草稿 {path.relative_to(root).as_posix()} 引用")
    for path in sorted((root / "static").glob("*.js")) + sorted((root / "static").glob("*.css")):
        scan(path, f"被静态文件 {path.relative_to(root).as_posix()} 引用")
    site_path = root / "site.json"
    if site_path.is_file():
        data = json.loads(read_text(site_path))
        if data.get("avatar"):
            rel = f"static/{data['avatar'].lstrip('/')}"
            add(rel, "站点头像")
        for link in data.get("links", []):
            icon = link.get("icon")
            if icon:
                add(f"static/images/icons/{icon}.svg", "站点图标")
    add("static/images/avatar.jpg", "站点头像")
    add("static/images/avatar.svg", "站点头像")
    add("static/images/bjtu-logo.png", "about 页面图片")
    add("static/images/favicon-source.png", "favicon 源图")
    for path in sorted((root / "static" / "images" / "icons").glob("*")):
        if path.is_file():
            add(path.relative_to(root).as_posix(), "站点图标")
    return protected


def list_articles(root):
    articles = []
    for section in SECTIONS:
        directory = root / "src" / section
        for path in sorted(directory.glob("*.md")):
            document = content.read_document(path, root, auto_toc=False)
            articles.append(
                {
                    "section": section,
                    "slug": path.stem,
                    "key": f"{section}/{path.stem}",
                    "path": path,
                    "rel": path.relative_to(root).as_posix(),
                    "title": document["title"],
                    "date": document["date"],
                }
            )
    return articles


def print_articles(articles):
    if not articles:
        print("没有文章。")
        return
    for index, article in enumerate(articles, 1):
        print(f"{index:>2}. {article['key']} | {article['date']} | {article['title']}")


def select_targets(articles, targets):
    by_key = {article["key"]: article for article in articles}
    selected = []
    seen = set()
    for raw in targets:
        target = raw.replace("\\", "/").removesuffix(".md")
        if "/" not in target:
            raise SystemExit(f"错误：目标必须写成 section/slug，例如 blog/my-post，收到：{raw}")
        section, slug = target.split("/", 1)
        if section not in SECTIONS:
            raise SystemExit(f"错误：未知 section：{section}，只能是 blog 或 notes")
        key = f"{section}/{slug}"
        if key not in by_key:
            slugs = [article["slug"] for article in articles if article["section"] == section]
            close = difflib.get_close_matches(slug, slugs, n=5, cutoff=0.3)
            message = f"错误：找不到文章：{key}"
            if close:
                message += "\n相近的 slug：" + "、".join(close)
            raise SystemExit(message)
        if key not in seen:
            selected.append(by_key[key])
            seen.add(key)
    return selected


def interactive_select(articles):
    print_articles(articles)
    if not articles:
        return []
    raw = input("输入编号（多个用空格分隔）: ").strip()
    if not raw:
        return []
    selected = []
    seen = set()
    for token in raw.split():
        try:
            index = int(token)
        except ValueError:
            raise SystemExit(f"错误：编号不是整数：{token}")
        if index < 1 or index > len(articles):
            raise SystemExit(f"错误：编号超出范围：{token}")
        article = articles[index - 1]
        if article["key"] not in seen:
            selected.append(article)
            seen.add(article["key"])
    return selected


def build_plans(root, articles, selected):
    all_refs = {article["rel"]: image_refs(article["path"], root) for article in articles}
    protected = protected_images(root)
    plans = []
    for article in selected:
        remove = [article["path"]]
        keep = []
        for rel in sorted(all_refs[article["rel"]]):
            if rel in protected:
                keep.append((root / rel, protected[rel]))
                continue
            others = [
                other["rel"]
                for other in articles
                if other["rel"] != article["rel"] and rel in all_refs[other["rel"]]
            ]
            if others:
                keep.append((root / rel, "被其他文章引用：" + "、".join(others)))
                continue
            remove.append(root / rel)
        plans.append({"article": article, "remove": remove, "keep": keep})
    return plans


def print_plans(root, plans, purge, dry_run):
    if dry_run:
        print("DRY RUN：只显示将要执行的操作，不会修改文件。")
    if purge:
        print("模式：永久删除。")
    for plan in plans:
        article = plan["article"]
        print(f"\n{article['key']} | {article['date']} | {article['title']}")
        print("  将要移除：")
        for path in plan["remove"]:
            print(f"    {path.relative_to(root).as_posix()}")
        if plan["keep"]:
            print("  保留的图片：")
            for path, reason in plan["keep"]:
                print(f"    {path.relative_to(root).as_posix()} — {reason}")


def confirm(prompt):
    return input(prompt).strip() == "yes"


def trash_directory(root):
    base = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    directory = root / ".trash" / base
    suffix = 2
    while directory.exists():
        directory = root / ".trash" / f"{base}-{suffix}"
        suffix += 1
    return directory


def move_to_trash(root, plans):
    directory = trash_directory(root)
    directory.mkdir(parents=True)
    paths = []
    for plan in plans:
        for path in plan["remove"]:
            rel = path.relative_to(root).as_posix()
            target = directory / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(target))
            paths.append(rel)
    (directory / "manifest.txt").write_text("\n".join(paths) + "\n", encoding="utf-8")
    print(f"\n已移动到：{directory.relative_to(root).as_posix()}")
    print("恢复时把文件按 manifest.txt 中的原路径移回即可。")


def purge_files(root, plans):
    for plan in plans:
        for path in plan["remove"]:
            path.unlink()


def remove_empty_image_dirs(root):
    images = root / "static" / "images"
    if not images.exists():
        return
    for path in sorted(images.rglob("*"), reverse=True):
        if path.is_dir() and path != images and not any(path.iterdir()):
            path.rmdir()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Delete posts and article-only images.")
    parser.add_argument("targets", nargs="*", help="section/slug")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--purge", action="store_true")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args(argv)
    root = ROOT
    try:
        articles = list_articles(root)
    except content.ContentError as error:
        raise SystemExit(str(error))
    if args.list:
        print_articles(articles)
        return
    if args.targets:
        selected = select_targets(articles, args.targets)
    else:
        selected = interactive_select(articles)
    if not selected:
        print("没有选择文章。")
        return
    plans = build_plans(root, articles, selected)
    print_plans(root, plans, args.purge, args.dry_run)
    if args.dry_run:
        return
    if not args.yes:
        if not confirm("输入 yes 继续： "):
            print("已取消。")
            return
        if args.purge and not confirm("永久删除不可恢复。再次输入 yes 确认： "):
            print("已取消。")
            return
    if args.purge:
        purge_files(root, plans)
        remove_empty_image_dirs(root)
        print("\n已永久删除。")
    else:
        move_to_trash(root, plans)
    print("下一步运行 publish.bat 提交这些删除。")


if __name__ == "__main__":
    main()
