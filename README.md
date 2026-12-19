# anselljx 博客

## 本地发文

在 `src/blog` 或 `src/notes` 里新建 `.md` 文件，文件头必须包含 `title` 和 `date`。首次使用先运行 `pip install -r requirements.txt`。

运行 `python build.py` 生成页面，再运行 `python -m http.server 8000`，浏览器访问 `http://localhost:8000/` 预览。确认后运行 `publish.bat` 提交并推送。

## 网页发文

直接在 GitHub 仓库的 `src/blog` 或 `src/notes` 里新建 `.md` 文件，文件头必须包含 `title` 和 `date`。保存并提交后，由 GitHub Actions 自动构建上线。
