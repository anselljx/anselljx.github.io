---
title: The Birth of my site
date: 2026-12-21
tags: [web]
id: "261221101"
---

## First Try

I first tried to build a personal website in early October, and it ended in failure. Cursor couldn't reach the foreign models from here, so I was stuck and couldn't solve by myself. I also had no idea how a website was actually put together. I wanted complicated features and a simple structure at the same time, which is close to impossible.

Looking back, I put far more effort into the form than into the content. I couldn't even bring myself to pay for a domain.

This post is the story of the second try, the one that worked: what I did, in order, and where I got stuck.

## The Second Try

Three days ago I started again.This time:NO complicated functions.NO Useless designation.Just a small place to store my words.

I know there's lots of methods across to write blogs which is convenient and beautiful.But I just want to try it on my own.

I also settled where the site would live. GitHub Pages hosts static sites for free: you give it a folder of HTML files and it serves them. A static site has no server code and no database, which is exactly the "simple structure" I couldn't get right the first time.

## Buy a domain first

I started at Porkbun because it is cheap. Then I hit its identity verification. It wanted a photo of my ID, or a phone number to receive a verification code, and the code never arrived. I was not comfortable sending an ID photo either, so I gave up on it.

I compared a few registrars on privacy, price, payment methods, how hard sign-up is, and how stable they are, and chose Dynadot. As far as I could tell when I checked, it is a US registrar that accepts Alipay and UnionPay and includes WHOIS privacy for free. Sign-up was straightforward, and I bought anselljx.com.

## Pointing the domain at GitHub

This part was totally finished by AI cause I have no idea about it!!!

The set:
```markdown
| Type | Host | Value |
|------|------|-------|
| A | root domain | `185.199.108.153` |
| A | root domain | `185.199.109.153` |
| A | root domain | `185.199.110.153` |
| A | root domain | `185.199.111.153` |
| CNAME | `www` | `<your-github-username>.github.io` |
```

Then I told GitHub the domain name in the repository's Pages settings, turned on HTTPS, and the site opened at my own domain. It was only a blank placeholder page, but it was mine.

## From Markdown to a web page

I did not want to write HTML by hand, so the pipeline is:
 
1. I write a post in Markdown.
2. A Python script converts it to HTML, with code highlighting and math rendering.
3. The HTML goes to GitHub, which publishes it.

Eventually that grew into a proper build. Math is rendered with KaTeX, served from the site itself rather than a CDN, so it does not depend on any outside service. Code is highlighted when the page is built.

## My Designation

As you know,I prefer simple design,so I just make 2 parts -- blog and note.Blog is more like formal and note is less formal.

As to why I choose verdana as my font.I just follow Terence Tao's website font.I found it really nice.

Each section has its own tags, archive and search, so a note I scribbled for myself never clutters the blog. The home page mixes the newest posts from both.

## Publishing
 
Publishing used to be the annoying part, and I wanted it to be as close to one step as possible. Now a push to GitHub triggers GitHub Actions, which checks the links and feeds, builds the site, and deploys it. Writing a post means creating one Markdown file, previewing it locally, and pushing.
 
There is also an Atom feed, so anyone can follow the site in a feed reader.

## The day it all broke
 
I made one big mistake. I gave a coding agent a long list of tasks in a single prompt: clean out the test posts, add a delete command, write a manual, adjust the line spacing, and a final audit. It got tangled. My local preview showed a bare directory listing instead of the site, a leftover preview server still had the build folder locked so the build failed, and I could no longer tell what state the project was in.
 
I recovered because I had made a git commit before handing the task over, so I could roll back to a known good state. Then I redid the work in small steps. Two lessons:
 
- Commit before you hand anything to an agent.
- One task at a time.

## Small things I almost missed
 
- **Your email is in every commit.** In a public repository, anyone can read the email address attached to your commits. GitHub offers a private "noreply" address, and you can set git to use it. Check your history, because old commits keep whatever you used before.
- **Photos carry location data.** Pictures from a phone can contain GPS coordinates in their metadata. Strip it before publishing.
- **A public repository is public.** Anything in the source folder is readable by anyone, drafts included. Unfinished writing belongs in a folder git ignores.
- **Back up before you delete.** I copied my test posts somewhere outside the project before removing them.

## What's next
 
The site is built, and it has been a good project, but the point of it was never the site. I'm learning CS61C and operating systems. That is what I want to write about here.Maybe In the future,I can make this website more useful and easier to post.

![birth shot](../../static/images/261221101001.jpg "Birth Shot")