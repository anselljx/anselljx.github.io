# anselljx 博客

## 写文章的三种方式

### 1. VS Code 任务

- `Terminal → Run Task → Preview`：清理图片、构建并在 `http://localhost:8000` 预览。
- `Terminal → Run Task → New Post`：先选 `blog` 或 `notes`，再输入标题，自动创建 Markdown 文件。
- `Ctrl+Shift+B` 或 `Terminal → Run Task → Publish`：清理图片、构建、检查并发布。发布任务的默认提交说明是 `update`。

在 VS Code 中向文章粘贴或拖入图片时，图片会复制到项目根目录的 `images/<文章文件名>/`，并插入相对路径链接。

### 2. 命令行

```powershell
python new.py blog "Post Title"
python new.py notes "Post Title"
```

标题包含中文等非英文字符时，用 `--slug` 手动指定文件名：

```powershell
python new.py blog "中文标题" --slug my-post
```

编辑文章后运行 `preview.bat` 预览。发布时运行：

```powershell
publish.bat
publish.bat "my message"
```

也可以手动执行 `python clean_images.py`、`python build.py`、`python check.py`。

### 3. GitHub 网页

直接在 GitHub 仓库的 `src/blog` 或 `src/notes` 里新建 `.md` 文件，提交后由 GitHub Actions 自动构建上线。构建失败时网站保持旧版本，到仓库的 Actions 页面查看原因。在网页上新建文章后，本地要先 `git pull` 再继续写。

## 文件头

文件头整体可选，用 `---` 包住。栏目由所在文件夹决定，不需要写 `section`。

| 字段 | 是否必填 | 说明 |
| --- | --- | --- |
| `title` | 可选 | 不写则取正文第一个 `# ` 标题并移除该标题；都没有则用文件名 |
| `date` | 可选 | 格式 `2026-12-18`；不写则取文件首次 git 提交日期，未提交时取修改日期 |
| `tags` | 可选 | 逗号分隔，中英文逗号都可以 |
| `summary` | 可选 | 不写则取正文第一段前 60 个字符 |
| `draft` | 可选 | `true` 时跳过该文章，不生成页面、列表、订阅和搜索内容 |
| `updated` | 可选 | 格式 `2026-12-18`；显示在文章日期后并用于订阅的更新时间 |
| `toc` | 可选 | `true` 强制显示目录，`false` 关闭自动目录 |
| `fold` | 可选 | `false` 关闭标题折叠按钮，默认开启 |
| `zoom` | 可选 | `false` 关闭图片点击放大，默认开启 |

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

![图片说明](../../images/my-post/photo.jpg "图注")

![半宽图片](../../images/my-post/photo.jpg){: width="50%" }

![小图片](../../images/my-post/photo.jpg){: .small }

```python
print("hello")
```
````

- 标题会自动生成锚点，悬停标题时显示 `#`。
- 二、三级标题合计不少于 3 个时自动生成目录；宽屏目录在右侧并高亮当前阅读位置，窄屏在正文开头显示折叠目录。
- 文章中的二级和三级标题可以折叠，默认全部展开；日期右侧有 `Collapse all` 和 `Expand all`。地址中的锚点、目录项、脚注链接和页内链接会展开被折叠的目标区域，浏览器页内查找命中折叠内容时也会自动展开。
- 提示框支持 `note`、`tip`、`warning`、`danger`。
- 图片写相对路径即可，构建时会解析到项目的 `images/` 目录。
- 图片可以点击放大，按 `Esc` 或点击遮罩关闭。
- 图片大小可用 `{: width="50%" }`，或用预设类 `{: .small }`、`{: .medium }`、`{: .full }`，分别为正文宽度的 40%、70%、100%。
- 代码块使用围栏语法并标注语言即可获得高亮。

## 文章网址

文件名就是网址，只能包含小写英文字母、数字和短横线，例如 `my-first-post.md`。不符合规则时构建会失败并给出建议名称，不会自动改名。文章发布后不要重命名文件名，否则旧链接会失效。

## 草稿

在文件头写 `draft: true`，构建时会打印 `已跳过草稿：...`，文章不会出现在首页、列表、`posts.json`、`feed.xml` 和搜索内容中。

## 图标来源

LinkedIn 图标来自 Font Awesome Free 7.3.1（CC BY 4.0，https://fontawesome.com/license/free）；其余图标来自 Simple Icons（CC0）。
