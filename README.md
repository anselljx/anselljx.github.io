# anselljx 博客

## 快速开始

克隆项目后先运行一次：

```powershell
setup.bat
```

`setup.bat` 会执行 `git config core.hooksPath .githooks`，并安装 `requirements.txt` 和 `requirements-dev.txt`。它只修改当前仓库的 Git 配置，不修改全局配置。

本地预览：

```powershell
preview.bat
```

`preview.bat` 会清理 `static/images`、生成 favicon、执行 `python build.py --drafts`，然后在 `dist/` 目录启动 `http://localhost:8000`。

## 目录结构

- `build.py`：命令行入口，支持 `python build.py --drafts`。
- `delete.py`：删除文章和文章独占图片的工具。
- `blogkit/`：构建包，包含 `config.py`、`content.py`、`render.py`、`feeds.py`、`assets.py`、`site.py`。
- `templates/`：Jinja2 模板和局部模板。
- `static/`：手写静态资源，构建时原样复制到 `dist/` 根目录，包括 `style.css`、`article.js`、`site.js`、`list.js`、favicon、`CNAME`、`images/` 和 `vendor/`。
- `src/blog/`、`src/notes/`、`src/about.md`：文章和页面源文件。
- `drafts/`：真正私密的草稿目录，被 `.gitignore` 忽略。
- `tests/`：pytest 测试。
- `dist/`：构建结果，被 `.gitignore` 忽略，不提交。
- `fonts/`：本地字体目录，被 `.gitignore` 忽略，不会复制到 `dist/`，也不会发布。
- `setup.bat`：本地安装脚本。
- `.githooks/pre-commit`：提交前隐私检查钩子。
- `.github/`：GitHub Actions 和 Dependabot 配置。

## 写文章的三种方式

### 1. VS Code 任务

- `Terminal → Run Task → Preview` 或 `preview.bat`：清理图片、生成 favicon、执行 `python build.py --drafts` 并在 `dist/` 启动预览服务器。
- `Terminal → Run Task → New Post`：选择 `blog` 或 `notes`，输入标题，在 `src/` 下创建文章。
- `Terminal → Run Task → New Draft`：选择 `blog` 或 `notes`，输入标题，在 `drafts/` 下创建草稿。
- `Ctrl+Shift+B` 或 `Terminal → Run Task → Publish`：执行发布脚本。发布脚本会依次执行图片清理、favicon 生成、pytest、构建、普通检查、隐私检查、提交、变基和推送。

在 VS Code 中向文章粘贴或拖入图片时，图片会复制到 `static/images/<文章文件名>/`，并插入相对路径链接；`src/` 和 `drafts/` 下的文章都适用。

### 2. 命令行

```powershell
python new.py blog "Post Title"
python new.py notes "Post Title"
```

标题包含中文等非英文字符时，用 `--slug` 手动指定文件名：

```powershell
python new.py blog "中文标题" --slug my-post
```

创建草稿：

```powershell
python new.py blog "Draft Title" --draft
```

编辑文章后运行 `preview.bat` 预览。发布时运行：

```powershell
publish.bat
publish.bat "my message"
```

也可以手动执行：

```powershell
python clean_images.py
python make_favicon.py
python -m pytest
python build.py
python check.py
python check.py --privacy
```

### 3. GitHub 网页

直接在 GitHub 仓库的 `src/blog` 或 `src/notes` 里新建 `.md` 文件，提交后由 GitHub Actions 自动构建上线。构建失败时网站保持旧版本，到仓库的 Actions 页面查看原因。在网页上新建文章后，本地要先 `git pull` 再继续写。

网页上无法直接粘贴图片时，可以在仓库的 `static/images/<文章文件名>/` 上传图片，然后在 Markdown 中使用 `../../static/images/<文章文件名>/图片.png`。

## 文件头

文件头整体可选，用 `---` 包住。栏目由所在文件夹决定，不需要写 `section`。

| 字段 | 是否必填 | 说明 |
| --- | --- | --- |
| `title` | 可选 | 不写则取正文第一个 `# ` 标题并移除该标题；都没有则用文件名 |
| `date` | 可选 | 格式 `2026-12-18`；不写则取文件首次 git 提交日期，未提交时取修改日期 |
| `tags` | 可选 | YAML 列表，例如 `tags: [Python, Web]` |
| `summary` | 可选 | 不写则取正文第一段前 60 个字符；摘要不含公式和目录文本 |
| `draft` | 可选 | `true` 时跳过发布，但文件仍在公开仓库中 |
| `updated` | 可选 | 格式 `2026-12-18`；显示在文章日期后并用于订阅的更新时间 |
| `toc` | 可选 | `true` 强制显示目录，`false` 关闭自动目录 |
| `fold` | 可选 | `false` 关闭标题折叠按钮，默认开启 |
| `zoom` | 可选 | `false` 关闭图片点击放大，默认开启 |

`date`、`updated` 格式错误或 `tags` 不是列表时，构建会失败并指出具体文件。未知字段会给出警告。

## Markdown 写法

````markdown
# 文章标题

## 二级标题

正文支持行内公式 $E = mc^2$ 和块公式：

$$
\int_{-\infty}^{\infty} e^{-x^2}\,dx = \sqrt{\pi}
$$

[^1]: 这是一个脚注。

带脚注的文字[^1]。

!!! warning "注意"
    这是一个 warning 提示框。

![图片说明](../../static/images/my-post/photo.jpg "图注")

![半宽图片](../../static/images/my-post/photo.jpg){: width="50%" }

![小图片](../../static/images/my-post/photo.jpg){: .small }

```python
print("hello")
```
````

- 标题会自动生成锚点，悬停标题时显示 `#`。
- 二、三级标题合计不少于 3 个时自动生成目录；宽屏目录在右侧并高亮当前阅读位置，窄屏在正文开头显示折叠目录。
- 文章中的二级和三级标题可以折叠，默认全部展开；日期右侧有 `Collapse all` 和 `Expand all`。地址中的锚点、目录项、脚注链接和页内链接会展开被折叠的目标区域，浏览器页内查找命中折叠内容时也会自动展开。
- 提示框支持 `note`、`tip`、`warning`、`danger`。
- 图片写相对路径即可，构建时会解析到项目的 `static/images/` 目录。
- 图片可以点击放大，按 `Esc` 或点击遮罩关闭。
- 图片大小可用 `{: width="50%" }`，或用预设类 `{: .small }`、`{: .medium }`、`{: .full }`，分别为正文宽度的 40%、70%、100%。
- 代码块使用围栏语法并标注语言即可获得高亮。

## 文章网址

文件名就是网址，只能包含小写英文字母、数字和短横线，例如 `my-first-post.md`。不符合规则时构建会失败并给出建议名称，不会自动改名。文章发布后不要重命名文件名，否则旧链接会失效。

## 草稿与私密内容

- `draft: true` 只是不发布到网站，文件仍然在公开仓库里可见，不要用它保存真正私密的内容。
- `drafts/` 是被 Git 忽略的目录，真正私密的内容放在这里，例如 `drafts/blog/my-draft.md`。
- `python new.py blog "标题" --draft` 会在 `drafts/blog` 或 `drafts/notes` 下创建草稿。
- `python build.py --drafts` 会把 `src/` 中 `draft: true` 的文章和 `drafts/` 中的文章一起纳入本地预览。
- 正式构建、`publish.bat` 和 GitHub Actions 绝不包含 `drafts/` 或 `draft: true` 的文章。
- 要把草稿正式发布，把文件从 `drafts/<栏目>/` 移到 `src/<栏目>/`，并确认文件头没有保留 `draft: true`。

## 删除文章

```powershell
python delete.py
python delete.py --list
python delete.py --purge
```

- 删除后原文章 URL 会失效，网站上会返回 404。
- 文章内容仍然留在 Git 历史和公开仓库中，删除文件不等于从互联网上抹掉。
- 只想暂时下架但保留文件，可以使用 `draft: true`；文件仍然在公开仓库中。
- 默认移动到 `.trash/<时间戳>/`，从 `.trash/` 按 `manifest.txt` 记录的路径手动移回即可恢复。

## 隐私与安全措施

- 所有页面加入 CSP meta：`default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'`。KaTeX 会生成行内样式，因此 `style-src` 保留 `'unsafe-inline'`；脚本全部使用本站文件，不使用行内脚本。
- 加入 `referrer` meta：`strict-origin-when-cross-origin`。
- 站外链接自动添加 `rel="noopener noreferrer"`；`mailto:` 链接不加。
- 页面中的 `mailto:` 地址用 HTML 实体编码输出；feed 作者只写 `display_name`，不写邮箱。
- 禁止第三方资源：`check.py` 扫描 `dist/` 下所有 HTML 和 CSS，发现外部图片、脚本、样式表、iframe、source 或 CSS 外链就失败。
- `check.py --privacy` 扫描 Git 跟踪的文本文件（排除 `vendor/`）和 `dist/`，检查常见密钥前缀、本机路径、非白名单邮箱、被跟踪的 `fonts/` 或 `.env`、图片 EXIF，以及 `src/` 中的 `<script` 标签；`site.json` 中配置的 `mailto:` 邮箱是唯一白名单。
- `check.py --privacy --staged` 只扫描暂存区内容，`.githooks/pre-commit` 在每次提交前调用它。
- `clean_images.py` 会移除图片 EXIF、GPS 并压缩过宽图片；`check.py --privacy` 对 `static/images` 做兜底校验。
- `requirements.txt` 固定所有运行依赖版本；`requirements-dev.txt` 固定 pytest。
- GitHub Actions 只授予 `contents: read`，deploy 作业单独授予 `pages: write` 和 `id-token: write`；`pages` 并发组不取消进行中的部署；每次部署前运行 pytest、构建、普通检查和隐私检查。
- Dependabot 每月检查 GitHub Actions 和 pip 依赖。
- `.vscode/` 的共享配置继续跟踪，`dist/`、`drafts/`、`fonts/`、`.env` 不跟踪。

**CSP 的局限：** CSP 通过页面里的 `<meta>` 传递，GitHub Pages 不能为站点设置自定义响应头，因此无法用响应头设置 `frame-ancestors` 等仅响应头有效的指令，也不能依赖 `report-uri` 等服务端能力。meta CSP 不能替代服务端安全策略。

## 发布一篇文章的完整流程

### Blog：VS Code 本地写作

1. 克隆后运行一次 `setup.bat`。
2. 运行 `Terminal → Run Task → New Post`，栏目选 `blog`，输入标题；或者运行 `python new.py blog "Post Title"`。
3. 编辑 `src/blog/post-title.md`。需要多段、图片、公式、代码块时按上面的 Markdown 写法。
4. 运行 `preview.bat`，在 `http://localhost:8000/blog/post-title.html` 检查。
5. 运行 `publish.bat "publish post"`，或按 `Ctrl+Shift+B` 执行默认的 Publish 任务；脚本会清理图片、生成 favicon、运行 pytest、构建、检查、提交、变基并推送。提交前钩子会自动执行隐私检查。
6. 等 GitHub Actions 完成后访问 `https://anselljx.com/blog/post-title.html`。

### Blog：GitHub 网页写作

1. 打开仓库的 `src/blog/`，选择 `Add file → Create new file`。
2. 文件名写 `my-post.md`，正文写入 Markdown；需要图片时先上传到 `static/images/my-post/`。
3. 提交到 `main`。
4. GitHub Actions 运行 pytest、构建、普通检查和隐私检查，成功后部署到 `https://anselljx.com/blog/my-post.html`。
5. 本地继续写之前先运行 `git pull`。

### Notes：VS Code 本地写作

1. 克隆后运行一次 `setup.bat`。
2. 运行 `Terminal → Run Task → New Post`，栏目选 `notes`，输入标题；或者运行 `python new.py notes "Note Title"`。
3. 编辑 `src/notes/note-title.md`。
4. 运行 `preview.bat`，在 `http://localhost:8000/notes/note-title.html` 检查。
5. 运行 `publish.bat "publish note"`，或按 `Ctrl+Shift+B` 执行默认的 Publish 任务。
6. 等 GitHub Actions 完成后访问 `https://anselljx.com/notes/note-title.html`。

### Notes：GitHub 网页写作

1. 打开仓库的 `src/notes/`，选择 `Add file → Create new file`。
2. 文件名写 `my-note.md`，正文写入 Markdown；需要图片时先上传到 `static/images/my-note/`。
3. 提交到 `main`。
4. GitHub Actions 运行 pytest、构建、普通检查和隐私检查，成功后部署到 `https://anselljx.com/notes/my-note.html`。
5. 本地继续写之前先运行 `git pull`。

## 图标来源

LinkedIn 图标来自 Font Awesome Free 7.3.1（CC BY 4.0，https://fontawesome.com/license/free）；其余图标来自 Simple Icons（CC0）。
