# anselljx.com

Source code for my personal site, [anselljx.com](https://anselljx.com).

It is a small static blog. I write Markdown, a Python script turns it into plain HTML, and GitHub Actions publishes the result to GitHub Pages. No frameworks, no tracking, no third-party requests.

## What's inside

- **Two sections.** *Blog* is for things written for other people. *Notes* is for things written for myself. Each has its own tags, year and month archive, and search.
- **Quiet design.** One column of text, a sidebar, Verdana everywhere, light and dark mode.
- **Reading features.** Table of contents on the side, collapsible headings, click to zoom images, footnotes, admonitions.
- **Math and code.** KaTeX for formulas (self-hosted) and Pygments for syntax highlighting.
- **Feeds.** Atom feeds for the whole site and for each section.
- **Drafts.** Posts marked `draft: true` or kept in a local `drafts/` folder never reach the published site.

## How it works

```
src/            Markdown content (blog, notes, about page)
static/         CSS, JavaScript, images, icons, KaTeX, favicon
templates/      Jinja2 page templates
blogkit/        The build code
tests/          Tests for the build code
dist/           Generated site (git-ignored, this is what gets published)
drafts/         Local drafts (git-ignored)
```

Only `dist/` is published. The Markdown sources and build scripts are not served by the site.

## Run it locally

Requires Python 3.12 or newer.

```
pip install -r requirements.txt
python build.py
cd dist
python -m http.server 8000
```

Then open `http://localhost:8000`. On Windows, `setup.bat` installs dependencies and enables the pre-commit hook, and `preview.bat` builds and serves the site.

## Writing a post

On Windows, run `new.bat` (or `python new.py`) and select blog or note. Enter a title or leave it blank to fill in later. The script creates the Markdown header with title, date, tags and ID. Edit `tags: []` to add tags. IDs use the section prefix, two-digit year and a two-digit uppercase base-36 counter, starting at 01. The writing guide uses 00. Drafts also count toward the next ID.

You can still run `python new.py blog "My post"` or add `--draft` to create a local draft. Use `--slug` to specify a filename in command-line mode.

1. Create a Markdown file in `src/blog/` or `src/notes/` with a short header:

   ```
   ---
   title: My post
   tags: [example, notes]
   ---
   ```

2. Write the post. Inline math is `$...$`, display math is `$$...$$`.
3. Run `python build.py` and preview it.
4. Commit and push to `main`. GitHub Actions builds and deploys the site.

Optional header fields: `date`, `toc`, `fold`, `zoom`, `draft`. The [Writing Guide](https://anselljx.com/notes/writing-guide.html) on the site lists every supported syntax.

## Checks

```
python check.py
python check.py --privacy
python -m pytest
```

The first checks links, feeds, and generated files. The second scans for secrets, local paths, image metadata, and third-party requests. The same checks run in CI before every deploy.

## Deployment

Pushing to `main` triggers a GitHub Actions workflow that installs the dependencies, runs the checks, builds the site, and publishes `dist/` to GitHub Pages at `anselljx.com`.

## Credits

- [Python-Markdown](https://python-markdown.github.io/), [Pygments](https://pygments.org/), [PyMdown Extensions](https://facelessuser.github.io/pymdown-extensions/), [Jinja2](https://jinja.palletsprojects.com/), [Pillow](https://python-pillow.org/)
- [KaTeX](https://katex.org/) for math rendering
- Icons from [Simple Icons](https://simpleicons.org/) (CC0) and [Font Awesome Free](https://fontawesome.com/) (CC BY 4.0). Brand names and logos belong to their owners.

## License

Code: MIT.
Posts and images: © Ansel Liu. All rights reserved.
