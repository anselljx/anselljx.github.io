import html
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "posts"

PAGE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{title}} - anselljx</title>
<link rel="stylesheet" href="../style.css">
</head>
<body>
<main>
<header>
<a class="brand" href="/">anselljx</a>
</header>
<article>
<h1>{{title}}</h1>
<p class="meta">{{date}}</p>
{{body}}
</article>
<footer>© 2026 anselljx</footer>
</main>
</body>
</html>
"""


def parse(text):
    text = text.replace("\r\n", "\n")
    m = re.match(r"---\s*\n(.*?)\n---\s*\n(.*)", text, re.S)
    if not m:
        raise ValueError("缺少文件头：文章开头需要用 --- 包住 title 和 date")
    meta = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    return meta, m.group(2)


def build():
    OUT.mkdir(exist_ok=True)
    entries = []
    for f in sorted(SRC.glob("*.md")):
        meta, body = parse(f.read_text(encoding="utf-8-sig"))
        title = html.escape(meta["title"])
        date = meta["date"]
        content = markdown.markdown(body, extensions=["fenced_code", "tables", "codehilite"], extension_configs={"codehilite": {"pygments_style": "github-dark"}})
        page = (
            PAGE.replace("{{title}}", title)
            .replace("{{date}}", date)
            .replace("{{body}}", content)
        )
        (OUT / f"{f.stem}.html").write_text(page, encoding="utf-8")
        entries.append((date, title, f.stem))
        print(f"生成 posts/{f.stem}.html")

    entries.sort(reverse=True)
    items = "\n".join(
        f'<li><a href="posts/{slug}.html">{title}</a><time>{date}</time></li>'
        for date, title, slug in entries
    )
    index_path = ROOT / "index.html"
    index = index_path.read_text(encoding="utf-8")
    index, count = re.subn(
        r'(<ul class="posts">).*?(</ul>)',
        lambda m: m.group(1) + "\n" + items + "\n" + m.group(2),
        index,
        flags=re.S,
    )
    if count == 0:
        raise SystemExit('index.html 里没有找到 <ul class="posts">，请检查首页模板')
    index_path.write_text(index, encoding="utf-8")
    print("更新 index.html")

if __name__ == "__main__":
    build()