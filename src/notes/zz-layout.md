---
title: Layout Test
date: 2026-12-19
tags: [test, layout]
---

This article checks the article layout, table of contents, section folding, image sizing, image zoom, wide tables, and wide formulas.

## Section One

This is the first paragraph under Section One. It gives the section enough text to fold and unfold.

This is the second paragraph under Section One. It should stay inside the foldable range of this heading.

### Subsection One

This is the first paragraph under Subsection One. The nested section should collapse with Section One when the parent section is collapsed.

This is the second paragraph under Subsection One. It checks that a nested heading keeps its own folding state.

## Section Two

This is the first paragraph under Section Two. The wide image below is the first image in the article.

This is the second paragraph under Section Two. It should remain visible when the article is opened.

![Wide image](../../static/images/zz-layout/wide.png)

This is the paragraph after the wide image. The image should shrink to the article width without causing a page-level horizontal scrollbar.

### Subsection Two

This is the first paragraph under Subsection Two. The next image is intentionally small.

This is the second paragraph under Subsection Two. The following image checks the 50% width attribute.

![Half image](../../static/images/zz-layout/half.png){: width="50%" }

## Section Three

This is the first paragraph under Section Three. The next image uses the small preset class.

This is the second paragraph under Section Three. The table below is intentionally wider than the article.

![Small preset image](../../static/images/zz-layout/small-preset.png){: .small }

| Column A | Column B | Column C | Column D | Column E | Column F | Column G | Column H | Column I | Column J | Column K | Column L | Column M | Column N | Column O | Column P | Column Q | Column R | Column S | Column T |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| alpha one | beta two | gamma three | delta four | epsilon five | zeta six | eta seven | theta eight | iota nine | kappa ten | lambda eleven | mu twelve | nu thirteen | xi fourteen | omicron fifteen | pi sixteen | rho seventeen | sigma eighteen | tau nineteen | upsilon twenty |
| alpha twenty-one | beta twenty-two | gamma twenty-three | delta twenty-four | epsilon twenty-five | zeta twenty-six | eta twenty-seven | theta twenty-eight | iota twenty-nine | kappa thirty | lambda thirty-one | mu thirty-two | nu thirty-three | xi thirty-four | omicron thirty-five | pi thirty-six | rho thirty-seven | sigma thirty-eight | tau thirty-nine | upsilon forty |

## Section Four

This is the first paragraph under Section Four. It contains a small image that should be centered.

This is the second paragraph under Section Four. The long formula below should scroll inside its own container.

![Small image](../../static/images/zz-layout/small.png)

$$
\begin{aligned}
f(x) &= a_0 + a_1 x + a_2 x^2 + a_3 x^3 + a_4 x^4 + a_5 x^5 + a_6 x^6 + a_7 x^7 + a_8 x^8 + a_9 x^9 \\
&\quad + a_{10} x^{10} + a_{11} x^{11} + a_{12} x^{12} + a_{13} x^{13} + a_{14} x^{14} + a_{15} x^{15} + a_{16} x^{16} + a_{17} x^{17} + a_{18} x^{18} + a_{19} x^{19}
\end{aligned}
$$

This is the final paragraph. It includes a footnote[^layout-note] for the folding and link checks.

[^layout-note]: This footnote is part of the layout test and should not be folded.
