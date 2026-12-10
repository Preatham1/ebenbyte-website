#!/usr/bin/env python3
"""
Turns a SpendMap legal Markdown file into a page of this website.

Usage (from the ebenbyte-site folder):
  python3 tools/build_legal.py <path to PRIVACY_POLICY.md> spendmap/privacy/index.html "Privacy Policy" --draft
  python3 tools/build_legal.py <path to TERMS_AND_CONDITIONS.md> spendmap/terms/index.html "Terms & Conditions" --draft

The Markdown lives in the private SpendMap app project (legal/). Only the text is copied here, never code.
--draft adds the yellow "draft" banner and a noindex tag. Leave it off ONLY after the legal review is finished
and every [PLACEHOLDER] is filled in.
"""
import html, re, sys

def inline(text):
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"`(.+?)`", r"<code>\1</code>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', t)
    t = re.sub(r"(?<![\w\"/])(https?://[^\s<)]+)", r'<a href="\1" rel="noopener">\1</a>', t)
    # Placeholders such as [SUPPORT EMAIL] are highlighted so nobody mistakes them for final text.
    t = re.sub(r"\[([A-Z][A-Z0-9 ,.\-—/()]+?)\]", r'<span class="placeholder">[\1]</span>', t)
    return t

def body(md):
    out, para, in_list = [], [], False
    def flush():
        nonlocal para
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
    for raw in md.splitlines():
        line = raw.rstrip()
        m = re.match(r"^(#{1,3})\s+(.*)", line)
        if m:
            flush()
            if in_list: out.append("</ul>"); in_list = False
            level = len(m.group(1))
            out.append(f"<h{level}>{inline(m.group(2))}</h{level}>")
        elif re.match(r"^\s*[-*]\s+", line):
            flush()
            if not in_list: out.append("<ul>"); in_list = True
            out.append("<li>" + inline(re.sub(r"^\s*[-*]\s+", "", line)) + "</li>")
        elif not line.strip():
            flush()
            if in_list: out.append("</ul>"); in_list = False
        else:
            if in_list: out.append("</ul>"); in_list = False
            para.append(line.strip())
    flush()
    if in_list: out.append("</ul>")
    return "\n".join(out)

def page(title, content, draft, path):
    robots = '<meta name="robots" content="noindex">' if draft else ""
    banner = ('<div class="draft-banner" role="note"><strong>Draft for review.</strong> This document is not final. '
              'It is being reviewed and some details (marked in yellow) are still to be filled in.</div>') if draft else ""
    return f"""<!DOCTYPE html>
<html lang="en-IN" class="no-js">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SpendMap {html.escape(title)} · EbenByte</title>
  <meta name="description" content="SpendMap {html.escape(title)}.">
  {robots}
  <meta name="theme-color" content="#F5F3EF">
  <link rel="icon" href="/assets/img/spendmap-icon.svg" type="image/svg+xml">
  <link rel="canonical" href="https://ebenbyte.pages.dev/{path}">
  <link rel="stylesheet" href="/assets/css/style.css">
  <script src="/assets/js/main.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="/">EbenByte</a>
    <button class="menu-btn" aria-expanded="false" aria-controls="site-nav" aria-label="Menu">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
    </button>
    <nav class="nav" id="site-nav" aria-label="Main">
      <a href="/#apps">Apps</a>
      <a href="/spendmap/">SpendMap</a>
      <a href="/spendmap/privacy/">Privacy</a>
      <a href="/support/">Support</a>
    </nav>
  </div>
</header>
<main id="main">
  <div class="wrap legal">
    {banner}
    <article>
{content}
    </article>
  </div>
</main>
<footer class="site-footer">
  <div class="wrap">
    <span>© <span id="year">2026</span> EbenByte · Independent developer brand of Preatham Kare · <a href="mailto:ebenbyte@gmail.com">ebenbyte@gmail.com</a></span>
    <nav aria-label="Footer">
      <a href="/spendmap/">SpendMap</a>
      <a href="/spendmap/privacy/">Privacy Policy</a>
      <a href="/spendmap/terms/">Terms</a>
      <a href="/support/">Support</a>
    </nav>
  </div>
</footer>
</body>
</html>
"""

if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    src, dest, title = sys.argv[1], sys.argv[2], sys.argv[3]
    draft = "--draft" in sys.argv
    md = open(src, encoding="utf-8").read()
    md = re.sub(r"<!--.*?-->", "", md, flags=re.S)   # notes for editors are not page text
    path = dest.replace("index.html", "")
    open(dest, "w", encoding="utf-8").write(page(title, body(md), draft, path))
    print("wrote", dest, "(draft)" if draft else "(FINAL)")
