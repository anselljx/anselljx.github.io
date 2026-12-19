# anselljx 博客

## 本地发布

在 VS Code 里在 `src/blog` 或 `src/notes` 新建 `.md` 文件，文件头必须包含 `title` 和 `date`（格式 `2026-12-18`）。首次使用先运行 `pip install -r requirements.txt`。

运行 `python build.py` 生成页面，运行 `python check.py` 检查，再运行 `python -m http.server 8000`，浏览器访问 `http://localhost:8000/` 预览。

确认后运行 `publish.bat`，或者在 VS Code 的 Source Control 里提交并 Sync Changes。

## 网页发布

直接在 GitHub 仓库的 `src/blog` 或 `src/notes` 里新建 `.md` 文件，文件头必须有 `title` 和 `date`（格式 `2026-12-18`），提交后由 GitHub Actions 自动构建上线。构建失败时网站保持旧版本，到仓库的 Actions 页面查看原因。

在网页上新建文章后，本地要先 `git pull` 再继续写。

## 图标来源

LinkedIn 图标来自 Font Awesome Free 7.3.1（CC BY 4.0，https://fontawesome.com/license/free）；其余图标来自 Simple Icons（CC0）。
