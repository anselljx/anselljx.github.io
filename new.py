import argparse
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DRAFTS = ROOT / "drafts"
SLUG_RE = re.compile(r"^[a-z0-9-]+$")


def make_slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def main():
    parser = argparse.ArgumentParser(description="Create a new Markdown post.")
    parser.add_argument("section", choices=["blog", "notes"])
    parser.add_argument("title")
    parser.add_argument("--slug")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    title = args.title.strip()
    if not title:
        raise SystemExit("错误：标题不能为空。")
    if args.slug:
        slug = args.slug.strip()
        if not SLUG_RE.fullmatch(slug):
            raise SystemExit("错误：--slug 只能包含小写英文字母、数字和短横线。")
    else:
        if any(ord(character) > 127 for character in title):
            raise SystemExit("错误：标题包含非英文字符，无法自动生成文件名，请使用 --slug 参数手动指定。")
        slug = make_slug(title)
        if not slug:
            raise SystemExit("错误：无法从标题生成文件名，请使用 --slug 参数手动指定。")
    base = DRAFTS if args.draft else SRC
    directory = base / args.section
    path = directory / f"{slug}.md"
    if path.exists():
        raise SystemExit(f"错误：文件已存在，不会覆盖：{path.relative_to(ROOT).as_posix()}")
    directory.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# {title}\n\n", encoding="utf-8")
    print(path.relative_to(ROOT).as_posix())
    code = shutil.which("code")
    if code:
        subprocess.Popen([code, str(path)])


if __name__ == "__main__":
    main()
