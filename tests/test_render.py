from blogkit import render


def test_summary_excludes_math_and_toc():
    content = '<details class="toc"><summary>Contents</summary><div class="toc">Entry</div></details><p>Before <span class="arithmatex">\\(a^2\\)</span> after.</p>'
    summary = render.make_auto_summary(content, 60)
    assert summary == "Before after."
    assert "Contents" not in summary
    assert "a^2" not in summary


def test_summary_skips_formula_only_paragraph():
    content = '<p><span class="arithmatex">\\(a^2\\)</span></p><p>Real text.</p>'
    assert render.make_auto_summary(content, 60) == "Real text."


def test_summary_truncates():
    content = "<p>" + "x" * 70 + "</p>"
    assert render.make_auto_summary(content, 60) == "x" * 60 + "…"


def test_external_links_get_rel_but_mailto_does_not():
    mailto = "mailto:" + "user" + "@" + "example.com"
    content = '<a href="https://example.com">x</a><a href="' + mailto + '">y</a>'
    result = render.add_external_link_rel(content)
    assert 'href="https://example.com" rel="noopener noreferrer"' in result
    assert 'href="' + mailto + '" rel=' not in result


def test_mailto_links_are_entity_encoded():
    mailto = "mailto:" + "user" + "@" + "example.com"
    result = render.encode_mailto_links('<a href="' + mailto + '">x</a>')
    assert "&#117;" in result
    assert ("user" + "@" + "example.com") not in result
