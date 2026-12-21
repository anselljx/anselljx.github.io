---
title: "Writing Guide: Markdown Cheat Sheet"
date: 2026-12-19
tags: [meta, markdown]
id: "000000000"
---

This page is a live cheat sheet for the Markdown this site actually renders. Each section shows the source first, then the rendered result.

## File header fields

The file header is optional YAML between `---` lines. The section comes from the folder (`src/blog` or `src/notes`); the slug comes from the filename.

### Fields

````markdown
| Field | Required | Default | Meaning | Example |
| --- | --- | --- | --- | --- |
| `title` | No | first `#` heading, else filename | Article title | `title: "My Post"` |
| `date` | No | first git commit date, else file mtime | Display date, `YYYY-MM-DD` | `date: 2026-12-19` |
| `tags` | No | empty list | YAML list of tags | `tags: [meta, markdown]` |
| `summary` | No | first paragraph, 60 characters | List and feed summary | `summary: "A short summary."` |
| `draft` | No | `false` | Skip in normal builds | `draft: true` |
| `updated` | No | empty | Update date, `YYYY-MM-DD` | `updated: 2026-12-20` |
| `toc` | No | auto, on with 3+ `h2`/`h3` | Force or disable the table of contents | `toc: false` |
| `fold` | No | `true` | Enable heading folding | `fold: false` |
| `zoom` | No | `true` | Enable click-to-zoom images | `zoom: false` |
````

| Field | Required | Default | Meaning | Example |
| --- | --- | --- | --- | --- |
| `title` | No | first `#` heading, else filename | Article title | `title: "My Post"` |
| `date` | No | first git commit date, else file mtime | Display date, `YYYY-MM-DD` | `date: 2026-12-19` |
| `tags` | No | empty list | YAML list of tags | `tags: [meta, markdown]` |
| `summary` | No | first paragraph, 60 characters | List and feed summary | `summary: "A short summary."` |
| `draft` | No | `false` | Skip in normal builds | `draft: true` |
| `updated` | No | empty | Update date, `YYYY-MM-DD` | `updated: 2026-12-20` |
| `toc` | No | auto, on with 3+ `h2`/`h3` | Force or disable the table of contents | `toc: false` |
| `fold` | No | `true` | Enable heading folding | `fold: false` |
| `zoom` | No | `true` | Enable click-to-zoom images | `zoom: false` |

### Header example

````markdown
---
title: "My Post"
date: 2026-12-19
tags: [meta, markdown]
summary: "A short summary."
updated: 2026-12-20
toc: true
fold: true
zoom: true
draft: false
---
````

The header above is metadata, not body text. The title, date, and tags appear in the article header and listings. Unknown fields produce a warning; an invalid date or a non-list `tags` value fails the build.

## Headings, table of contents, and folding

````markdown
## Section title

### Subsection title
````

This page's `h2` and `h3` headings are the live example. They get anchors, appear in the table of contents, and get fold buttons. The table of contents turns on automatically with three or more `h2`/`h3` headings. `toc: true` forces it, `toc: false` turns it off, and `fold: false` disables folding.

## Paragraphs, line breaks, and rules

````markdown
First paragraph.

Second paragraph.

First line  
Second line after two trailing spaces.

---

After a horizontal rule.
````

First paragraph.

Second paragraph.

First line  
Second line after two trailing spaces.

---

After a horizontal rule.

## Inline formatting

````markdown
**bold**, *italic*, and `inline code`.

Escaped: \*not italic\* and \_not italic\_.

HTML characters are escaped: `<tag> &`.
````

**bold**, *italic*, and `inline code`.

Escaped: \*not italic\* and \_not italic\_.

HTML characters are escaped: `<tag> &`.

## Not enabled

Strikethrough, highlight, and task lists are not enabled. The markers render as plain text.

````markdown
~~strikethrough~~ and ==highlight==
````

~~strikethrough~~ and ==highlight==

````markdown
- [ ] task list
````

- [ ] task list

## Lists

````markdown
- One
- Two

1. First
2. Second

- Outer
  - Inner
    - Deeper

1. One
   - Nested bullet
````

- One
- Two

1. First
2. Second

- Outer
  - Inner
    - Deeper

1. One
   - Nested bullet

## Blockquotes

````markdown
> A quote.
>
> > A nested quote.
````

> A quote.
>
> > A nested quote.

## Code blocks

````markdown
```python
def add(a, b):
    return a + b
```

```bash
python build.py
```

```json
{"name": "anselljx"}
```

```c
int square(int x) { return x * x; }
```
````

```python
def add(a, b):
    return a + b
```

```bash
python build.py
```

```json
{"name": "anselljx"}
```

```c
int square(int x) { return x * x; }
```

## Tables

````markdown
| Left | Center | Right |
| :--- | :---: | ---: |
| a | b | c |
| longer | value | 123 |
````

| Left | Center | Right |
| :--- | :---: | ---: |
| a | b | c |
| longer | value | 123 |

````markdown
| Column A | Column B | Column C | Column D | Column E | Column F | Column G | Column H |
| --- | --- | --- | --- | --- | --- | --- | --- |
| alpha one | beta two | gamma three | delta four | epsilon five | zeta six | eta seven | theta eight |
| alpha twenty-one | beta twenty-two | gamma twenty-three | delta twenty-four | epsilon twenty-five | zeta twenty-six | eta twenty-seven | theta twenty-eight |
````

| Column A | Column B | Column C | Column D | Column E | Column F | Column G | Column H |
| --- | --- | --- | --- | --- | --- | --- | --- |
| alpha one | beta two | gamma three | delta four | epsilon five | zeta six | eta seven | theta eight |
| alpha twenty-one | beta twenty-two | gamma twenty-three | delta twenty-four | epsilon twenty-five | zeta twenty-six | eta twenty-seven | theta twenty-eight |

Wide tables scroll horizontally inside the article.

## Links

````markdown
[External link](https://example.com)

[This guide](writing-guide.html)

[File header fields](#file-header-fields)

[Reference-style link][md]

<https://example.com>

[md]: https://daringfireball.net/projects/markdown/
````

[External link](https://example.com)

[This guide](writing-guide.html)

[File header fields](#file-header-fields)

[Reference-style link][md]

<https://example.com>

[md]: https://daringfireball.net/projects/markdown/

External links get `rel="noopener noreferrer"` automatically. `mailto:` links are excluded.

## Images

### Basic image

````markdown
![Example image](../../static/images/writing-guide/example.png)
````

![Example image](../../static/images/writing-guide/example.png)

### Figure caption

A title becomes a `figcaption`.

````markdown
![Example image](../../static/images/writing-guide/example.png "Figure caption")
````

![Example image](../../static/images/writing-guide/example.png "Figure caption")

### Width and preset classes

`{: width="50%" }` sets a width; `.small`, `.medium`, and `.full` use preset widths.

````markdown
![Example image](../../static/images/writing-guide/example.png){: width="50%" }
````

![Example image](../../static/images/writing-guide/example.png){: width="50%" }

````markdown
![Small](../../static/images/writing-guide/example.png){: .small }
![Medium](../../static/images/writing-guide/example.png){: .medium }
![Full](../../static/images/writing-guide/example.png){: .full }
````

![Small](../../static/images/writing-guide/example.png){: .small }

![Medium](../../static/images/writing-guide/example.png){: .medium }

![Full](../../static/images/writing-guide/example.png){: .full }

### Linked image and zoom

````markdown
[![Example image](../../static/images/writing-guide/example.png)](https://example.com)
````

[![Example image](../../static/images/writing-guide/example.png)](https://example.com)

An image wrapped in a link does not open the zoom dialog. Set `zoom: false` in the header to disable click-to-zoom for the whole article.

### Pasting images in VS Code

Pasted images in VS Code go to `static/images/<article filename>/`, so a note at `src/notes/my-note.md` uses `../../static/images/my-note/image.png`.

## Math

### Inline and display

````markdown
Inline $E = mc^2$.

$$
\frac{a}{b} + \sum_{i=1}^{n} x_i + \int_0^1 x^2\,dx
$$
````

Inline $E = mc^2$.

$$
\frac{a}{b} + \sum_{i=1}^{n} x_i + \int_0^1 x^2\,dx
$$

### Matrices and alignment

````markdown
$$
\begin{matrix}
a & b \\
c & d
\end{matrix}
$$
````

$$
\begin{matrix}
a & b \\
c & d
\end{matrix}
$$

````markdown
$$
\begin{aligned}
a &= b + c \\
d &= e + f
\end{aligned}
$$
````

$$
\begin{aligned}
a &= b + c \\
d &= e + f
\end{aligned}
$$

### Symbols and relations

````markdown
$\alpha, \beta, \gamma$ and $x^2$, $x_i$.
````

$\alpha, \beta, \gamma$ and $x^2$, $x_i$.

````markdown
$a < b$, $a > b$, and $A \mathbin{\&} B$.
````

$a < b$, $a > b$, and $A \mathbin{\&} B$.

The `&` in `aligned` is an alignment marker; `\&` is a literal ampersand.

## Footnotes

````markdown
This sentence has a footnote[^1] and another[^2].

[^1]: Short footnote.
[^2]: A longer footnote that explains the detail. It can contain **formatting** and a [link](https://example.com).
````

This sentence has a footnote[^1] and another[^2].

[^1]: Short footnote.
[^2]: A longer footnote that explains the detail. It can contain **formatting** and a [link](https://example.com).

## Admonitions

### Types

````markdown
!!! note "Note"
    A note.

!!! tip "Tip"
    A tip.

!!! warning "Warning"
    A warning.

!!! danger "Danger"
    A danger.
````

!!! note "Note"
    A note.

!!! tip "Tip"
    A tip.

!!! warning "Warning"
    A warning.

!!! danger "Danger"
    A danger.

## Details

````markdown
<details>
<summary>Click to expand</summary>
A raw HTML details block.
</details>
````

<details>
<summary>Click to expand</summary>
A raw HTML details block.
</details>

## Raw HTML

````markdown
<div style="text-align: center">Centered text</div>

<span style="color: #c0392b">Colored text</span>

H<sub>2</sub>O and x<sup>2</sup>
````

<div style="text-align: center">Centered text</div>

<span style="color: #c0392b">Colored text</span>

H<sub>2</sub>O and x<sup>2</sup>

Raw HTML is allowed for simple presentation such as centering, color, and superscript or subscript. Script tags are not allowed in article content.

## New article template

````markdown
---
title: "Post title"
date: 2026-12-19
tags: [notes]
summary: "One-sentence summary."
updated: 2026-12-19
toc: true
fold: true
zoom: true
draft: false
---

Opening paragraph.

## Section

### Subsection

- A list item
- Another item

$$
E = mc^2
$$

![Example image](../../static/images/my-post/example.png "Figure caption")

[^1]: A footnote.
````
