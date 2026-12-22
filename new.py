from pathlib import Path
from datetime import date
import argparse
import re
import json
import shutil
import subprocess

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DRAFTS = ROOT / "drafts"
ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
PREFIX = {"blog": "B", "notes": "N"}
SLUG_RE = re.compile(r"^[a-z0-9-]+$")
ID_RE = re.compile(r'''(?m)^id:\s*["']?([BN][0-9]{2}[0-9A-Z]{2})["']?\s*$''')


def make_slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def next_id(section, today):
    prefix = PREFIX[section] + today.strftime("%y")
    highest = 0
    for base in (SRC, DRAFTS):
        directory = base / section
        if directory.exists():
            for path in directory.rglob("*.md"):
                content = path.read_text(encoding="utf-8-sig")
                header = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, re.S)
                match = ID_RE.search(header.group(1)) if header else None
                if match and match.group(1).startswith(prefix):
                    highest = max(highest, int(match.group(1)[3:], 36))
    if highest >= 1295:
        raise ValueError("本栏目本年度编号已用完（ZZ）。")
    number = highest + 1
    return prefix + ALPHABET[number // 36] + ALPHABET[number % 36]


def main():
    parser = argparse.ArgumentParser(description="Create a new Markdown post.")
    parser.add_argument("section", nargs="?", choices=["blog", "notes", "note"])
    parser.add_argument("title", nargs="?")
    parser.add_argument("--slug")
    parser.add_argument("--draft", action="store_true")
    args = parser.parse_args()
    interactive = args.section is None
    if interactive:
        while True:
            choice = input("选择栏目 [blog / note]: ").strip().lower()
            if choice in ("blog", "note", "notes"):
                break
            print("请输入 blog 或 note。")
        section = "notes" if choice in ("note", "notes") else "blog"
        title = input("标题（可留空，稍后填写）: ").strip()
    else:
        section = "notes" if args.section == "note" else args.section
        title = (args.title or "").strip()
        if not title:
            parser.error("请提供标题。")
    today = date.today()
    try:
        post_id = next_id(section, today)
    except ValueError as error:
        raise SystemExit(str(error))
    if args.slug:
        slug = args.slug.strip()
        if not SLUG_RE.fullmatch(slug):
            raise SystemExit("错误：slug 只能包含小写英文字母、数字和短横线。")
    else:
        if not interactive and any(ord(character) > 127 for character in title):
            raise SystemExit("错误：请使用 --slug 指定英文文件名。")
        slug = make_slug(title) or post_id.lower()
    directory = (DRAFTS if args.draft else SRC) / section
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"{slug}.md"
    if path.exists() and interactive and not args.slug:
        path = directory / f"{slug}-{post_id.lower()}.md"
    header = (
        "---\n"
        f"title: {json.dumps(title, ensure_ascii=False)}\n"
        f"date: {today.isoformat()}\n"
        "tags: []\n"
        f'id: "{post_id}"\n'
        "---\n\n"
    )
    try:
        with path.open("x", encoding="utf-8", newline="\n") as file:
            file.write(header)
    except FileExistsError:
        raise SystemExit(f"错误：文件已存在，不会覆盖：{path.relative_to(ROOT)}")
    print(path.relative_to(ROOT).as_posix())
    code = shutil.which("code")
    if code:
        subprocess.Popen([code, str(path)])


if __name__ == "__main__":
    main()
