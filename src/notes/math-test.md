---
title: 公式渲染测试
date: 2026-12-19
tags: [math, test]
summary: 一篇用于检查 KaTeX 行内公式、块公式、求和矩阵和代码块的测试文章。
---

行内公式 $E = mc^2$，带下标的 $a_1 + a_2 + \dots + a_n$，以及包含小于号和大于号的 $a < b$。美元符号可以写成 \$5。

块公式：

$$\int_{-\infty}^{\infty} e^{-x^2}\,dx = \sqrt{\pi}$$

求和：

$$\sum_{i=1}^{n} a_i$$

矩阵：

$$
\begin{pmatrix}
a & b \\
c & d
\end{pmatrix}
$$

普通代码块不受影响：

```
a_1 * b_2
```
