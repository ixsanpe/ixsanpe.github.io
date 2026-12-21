#!/usr/bin/env python3
"""Build the site from the Markdown in content/.

Write in content/, run this, commit both. What it builds:

    content/home.md                 ->  index.html   (templates/index.html)
    content/portfolio.md            ->  the PARTS block in system.js + the plain-HTML
                                        portfolio list (.sys-static) in index.html
    content/projects/<name>.md      ->  projects/<name>.html   (templates/page.html)
    content/talks/<name>.md         ->  talks/<name>.html      (templates/page.html)

Every Markdown page starts with a front-matter block of "key: value" lines:

    ---
    title: A world model for my robot vacuum
    kicker: Personal project • 2026 • in progress
    tags: PyTorch, DINOv2, World models
    buttons: [Code on GitHub](https://github.com/...), [Paper ↗](https://...)
    ---

Optional page keys: page_title (browser tab, if not the title), lede (intro under the
title), layout (project or talk), image + image_alt (talk header photo), head (a
snippet with <meta> tags for <head>), css (files in templates/styles/, default
project.css), script (a file in templates/scripts/). In the title, *words* get the
accent colour.

The body is Markdown:

    ## Heading / ### Subheading
    paragraphs (lines next to each other join into one paragraph)
    - bullet lists      1. numbered lists
    **bold**  *italic*  `code`  [link](https://...)  and inline HTML such as <span>
    ![alt text](../assets/pic.jpg "Caption")   an image on its own line becomes a figure
    @include some-diagram.html                 pastes content/snippets/some-diagram.html
    <div>...</div>                             a block that starts with "<" stays raw HTML
    {.learned} A paragraph with a CSS class    ({div.note} for a div instead of a p)
    {.resources}                               on its own line: puts the class on the
    - a list                                   block right under it
    ::: section                                wraps everything up to the closing :::
    ...                                        in <section class="section">; "::: note"
    :::                                        gives <div class="note">
    +++                                        everything above this line goes in the page
                                               header, under the title and tags

Standard library only. Usage:
    python3 tools/build.py           build everything
    python3 tools/build.py --check   fail if a generated file is out of date (CI)
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
SNIPPETS = CONTENT / "snippets"
TEMPLATES = ROOT / "templates"

PAGE_FOLDERS = ("projects", "talks")
ARROW = '<span aria-hidden="true">→</span>'
GITHUB_ICON = (
    '<svg viewBox="0 0 24 24" width="20" height="20" fill="currentColor" aria-hidden="true">'
    '<path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/></svg>'
)
SWISS_FLAG = (
    '<svg class="flag-ch" viewBox="0 0 32 32" role="img" aria-label="Swiss flag">'
    '<rect width="32" height="32" rx="4" fill="#da291c"/><path d="M13 6h6v7h7v6h-7v7h-6v-7H6v-6h7z" fill="#fff"/></svg>'
)


def die(msg):
    sys.exit(f"build: {msg}")


def rel(path):
    return path.relative_to(ROOT).as_posix()


# ---------------------------------------------------------------- Markdown

LINK = r"\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)"  # [label](url), url may hold (parens)


def inline(text):
    """Inline Markdown. Inline HTML tags pass through; a bare < or & is escaped."""
    codes = []

    def stash(m):
        codes.append("<code>" + html.escape(m.group(1), quote=False) + "</code>")
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash, text)
    text = re.sub(r"&(?!#?\w+;)", "&amp;", text)
    text = re.sub(r"<(?![a-zA-Z/!])", "&lt;", text)

    def link(m):
        label, url = m.group(1), m.group(2).replace("&", "&amp;").replace("&amp;amp;", "&amp;")
        external = url.startswith(("http://", "https://"))
        attrs = ' target="_blank" rel="noopener"' if external else ""
        return f'<a href="{url}"{attrs}>{label}</a>'

    text = re.sub(LINK, link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?![\s*])(.+?)(?<![\s*])\*(?![\w*])", r"<em>\1</em>", text)
    text = text.replace(":swiss-flag:", SWISS_FLAG)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


def links_in(text):
    """[label](url) pairs in a front-matter value."""
    return re.findall(LINK, text)


IMAGE = re.compile(r'^!\[(.*)\]\((\S+?)(?:\s+"(.*)")?\)$')
BULLET = re.compile(r"^[-*]\s+(.*)")
NUMBER = re.compile(r"^(\d+)\.\s+(.*)")
ATTRS = re.compile(r"^\{([a-z0-9]*)((?:[.#][\w-]+)+)\}\s*(.*)$")
CONTAINER = re.compile(r"^:::\s*(.*)$")


def figure(m):
    alt, src, caption = m.group(1), m.group(2), m.group(3)
    alt = html.escape(alt, quote=False).replace('"', "&quot;")
    out = f'<figure class="figure">\n    <img src="{html.escape(src)}" alt="{alt}">\n'
    if caption:
        out += f"    <figcaption>{inline(caption)}</figcaption>\n"
    return out + "</figure>"


def add_class(block_html, classes, id_=""):
    """Put classes (and an id) on the first tag of an HTML block."""
    m = re.match(r"<(\w+)", block_html)
    if not m:
        return block_html
    if id_:
        block_html = block_html.replace(m.group(0), f'{m.group(0)} id="{id_}"', 1)
    if not classes:
        return block_html
    if re.match(r"<\w+[^>]*\sclass=\"", block_html):
        return re.sub(r'class="', f'class="{classes} ', block_html, count=1)
    return block_html.replace(m.group(0), f'{m.group(0)} class="{classes}"', 1)


def split_attrs(spec):
    """'.a.b#x' -> ('a b', 'x')"""
    classes = " ".join(re.findall(r"\.([\w-]+)", spec))
    ids = re.findall(r"#([\w-]+)", spec)
    return classes, ids[0] if ids else ""


def render_block(block, where):
    lines = block.strip("\n").split("\n")
    first = lines[0].strip()
    if m := ATTRS.match(first):
        tag, rest = m.group(1) or "p", m.group(3)
        classes, id_ = split_attrs(m.group(2))
        if rest:
            text = " ".join([rest] + [line.strip() for line in lines[1:]])
            return add_class(f'<{tag} class="{classes}">{inline(text)}</{tag}>' if classes else f"<{tag}>{inline(text)}</{tag}>", "", id_)
        return add_class(render_block("\n".join(lines[1:]), where), classes, id_)
    if first.startswith("@include "):
        name = first.split(None, 1)[1].strip()
        path = SNIPPETS / name
        if not path.exists():
            die(f"{where}: @include {name}: no file content/snippets/{name}")
        return path.read_text(encoding="utf-8").rstrip("\n")
    if first.startswith("<"):
        return block.strip("\n")
    if m := re.match(r"^(#{1,4})\s+(.*)", first):
        level = len(m.group(1))
        out = f"<h{level}>{inline(m.group(2))}</h{level}>"
        if len(lines) > 1:
            out += "\n" + render_block("\n".join(lines[1:]), where)
        return out
    if len(lines) == 1 and (m := IMAGE.match(first)):
        return figure(m)
    if BULLET.match(first) or NUMBER.match(first):
        pattern, tag = (BULLET, "ul") if BULLET.match(first) else (NUMBER, "ol")
        items = []  # (number or None, text)
        for line in lines:
            if m := pattern.match(line.strip()):
                items.append((m.group(1), m.group(2)) if tag == "ol" else (None, m.group(1)))
            else:  # continuation of the previous item
                items[-1] = (items[-1][0], items[-1][1] + " " + line.strip())
        # ordered items carry their number, so pins in a diagram can point at them
        body = "\n".join(f'    <li data-n="{n}">{inline(t)}</li>' if n else f"    <li>{inline(t)}</li>" for n, t in items)
        return f"<{tag}>\n{body}\n</{tag}>"
    return "<p>" + inline(" ".join(line.strip() for line in lines)) + "</p>"


def markdown(src, where):
    """Turn a Markdown body into HTML, handling ::: containers first."""
    lines = src.strip("\n").split("\n")
    out, chunk, i = [], [], 0

    def flush():
        text = "\n".join(chunk).strip("\n")
        chunk.clear()
        for block in re.split(r"\n\s*\n", text):
            if block.strip():
                out.append(render_block(block, where))

    while i < len(lines):
        m = CONTAINER.match(lines[i].strip())
        if m and m.group(1):
            flush()
            depth, j = 1, i + 1
            while j < len(lines):
                n = CONTAINER.match(lines[j].strip())
                if n:
                    depth += 1 if n.group(1) else -1
                    if depth == 0:
                        break
                j += 1
            if depth:
                die(f"{where}: '::: {m.group(1)}' has no closing ':::'")
            words = m.group(1).split()
            tag = "section" if words[0] == "section" else "div"
            inner = markdown("\n".join(lines[i + 1:j]), where)
            out.append(f'<{tag} class="{" ".join(words)}">\n{indent(inner, 4)}\n</{tag}>')
            i = j + 1
            continue
        chunk.append(lines[i])
        i += 1
    flush()
    return "\n\n".join(out)


def indent(text, spaces):
    pad = " " * spaces
    return "\n".join(pad + line if line.strip() else "" for line in text.split("\n"))


def parse(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        die(f"{rel(path)}: missing the --- front matter --- block")
    meta = {}
    for line in m.group(1).splitlines():
        if line.strip():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta, m.group(2)


def fill(template, values, where):
    def sub(m):
        if m.group(1) not in values:
            die(f"{where}: template has {{{{{m.group(1)}}}}} but nothing fills it")
        return values[m.group(1)]
    return re.sub(r"\{\{(\w+)\}\}", sub, template)


# ---------------------------------------------------------------- write-up pages

def add_toc(content, where):
    """Give every <h2> in the content an id; return (content, index nav or "")."""
    used, entries = set(), []

    def anchor(m):
        attrs, label = m.group(1), m.group(2)
        if "id=" in attrs:
            return m.group(0)
        plain = html.unescape(re.sub(r"<[^>]+>", "", label))
        slug = re.sub(r"[^a-z0-9]+", "-", plain.lower()).strip("-") or "section"
        base, n = slug, 2
        while slug in used:
            slug, n = f"{base}-{n}", n + 1
        used.add(slug)
        entries.append((slug, re.sub(r"<(?!/?(?:code|em|strong)\b)[^>]+>", "", label)))
        return f'<h2{attrs} id="{slug}">{label}</h2>'

    content = re.sub(r"<h2([^>]*)>(.*?)</h2>", anchor, content, flags=re.S)
    if len(entries) < 3:  # a short page doesn't need an index
        return content, ""
    items = "\n".join(
        f'            <li><a href="#{slug}"><span class="pr-dot"></span><span>{label}</span></a></li>' for slug, label in entries
    )
    nav = (
        '<aside class="page-route" id="pageRoute" aria-label="Sections on this page">\n'
        '    <div class="page-route-head"><span class="eyebrow">Sections</span><span class="pr-pct">0%</span></div>\n'
        '    <div class="pr-stops">\n'
        '        <span class="pr-track" aria-hidden="true"><span class="pr-walked"></span></span>\n'
        "        <ol>\n"
        f"{items}\n"
        "        </ol>\n"
        "    </div>\n"
        "</aside>\n"
        '<button class="page-route-toggle" id="pageRouteToggle" type="button" aria-label="Show sections" aria-expanded="false">\n'
        '    <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M9 4 3 6v14l6-2 6 2 6-2V4l-6 2-6-2z"/><path d="M9 4v14M15 6v14"/></svg>\n'
        "</button>"
    )
    return content, nav


def render_page(path):
    meta, body = parse(path)
    where = rel(path)
    for key in ("title", "kicker"):
        if key not in meta:
            die(f"{where}: front matter needs '{key}:'")
    layout = meta.get("layout", "project")
    if layout not in ("project", "talk"):
        die(f"{where}: layout must be project or talk")

    header_extra = ""
    if re.search(r"^\+\+\+\s*$", body, re.M):
        top, body = re.split(r"^\+\+\+\s*$", body, maxsplit=1, flags=re.M)
        header_extra = markdown(top, where)

    title = meta["title"]
    plain_title = re.sub(r"\*(.+?)\*", r"\1", title)
    h1 = re.sub(r"\*(.+?)\*", r'<span class="accent">\1</span>', html.escape(title, quote=False))

    head = []
    head.append(f'<div class="post-date">{html.escape(meta["kicker"], quote=False)}</div>')
    head.append(f"<h1>{h1}</h1>")
    if meta.get("image"):
        alt = html.escape(meta.get("image_alt", ""))
        head.append(f'<img src="{html.escape(meta["image"])}" alt="{alt}" class="talk-image">')
    if meta.get("lede"):
        head.append(f'<p class="lede">{inline(meta["lede"])}</p>')
    tags = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    if tags:
        spans = "\n".join(f'    <span class="tech-tag">{html.escape(t)}</span>' for t in tags)
        head.append(f'<div class="tech-tags">\n{spans}\n</div>')
    if header_extra:
        head.append(header_extra)

    content = markdown(body, where)
    if meta.get("buttons"):
        buttons = []
        for label, url in links_in(meta["buttons"]):
            icon = GITHUB_ICON + "\n    " if "github.com" in url else ""
            buttons.append(f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{icon}{inline(label)}</a>')
        content += '\n\n<div class="link-buttons">\n' + indent("\n".join(buttons), 4) + "\n</div>"

    content, toc = add_toc(content, where)
    if meta.get("toc", "yes").strip().lower() == "no":
        toc = ""

    css = []
    for name in (meta.get("css") or "project.css").split(","):
        css_path = TEMPLATES / "styles" / name.strip()
        if not css_path.exists():
            die(f"{where}: css: no file templates/styles/{name.strip()}")
        css.append(css_path.read_text(encoding="utf-8").rstrip("\n"))
    extra_head = ""
    if meta.get("head"):
        extra_head = (SNIPPETS / meta["head"]).read_text(encoding="utf-8").rstrip("\n") + "\n"
    script = ""
    if meta.get("script"):
        script = "\n\n" + (TEMPLATES / "scripts" / meta["script"]).read_text(encoding="utf-8").rstrip("\n")

    values = {
        "generated_note": f"Generated from {where} by tools/build.py. Edit that file, not this one.",
        "page_title": html.escape(meta.get("page_title", plain_title), quote=False),
        "head": indent(extra_head, 4).rstrip("\n") + "\n" if extra_head else "",
        "css": indent("\n\n".join(css), 8),
        "layout": layout,
        "header": indent("\n".join(head), 12),
        "content": indent(content, 12),
        "toc": indent(toc, 4) + "\n" if toc else "",
        "script": indent(script, 8) if script else "",
    }
    return fill((TEMPLATES / "page.html").read_text(encoding="utf-8"), values, where)


# ---------------------------------------------------------------- home page

def sections(body, level):
    """Split Markdown into {heading: text} at headings of the given level."""
    marker = "#" * level + " "
    out, name = {}, None
    for line in body.split("\n"):
        if line.startswith(marker):
            name = line[len(marker):].strip()
            out[name] = []
        elif name is not None:
            out[name].append(line)
    return {k: "\n".join(v).strip("\n") for k, v in out.items()}


def ordered_sections(body, level):
    marker = "#" * level + " "
    out = []
    for line in body.split("\n"):
        if line.startswith(marker):
            out.append([line[len(marker):].strip(), []])
        elif out:
            out[-1][1].append(line)
    return [(k, "\n".join(v).strip("\n")) for k, v in out]


def fields(text):
    """Leading 'Key: value' lines, then the rest."""
    lines = text.split("\n")
    meta = {}
    while lines and re.match(r"^[A-Za-z_]+:\s", lines[0]):
        key, _, value = lines.pop(0).partition(":")
        meta[key.strip().lower()] = value.strip()
    return meta, "\n".join(lines).strip("\n")


def list_items(text):
    return [m.group(1) for line in text.split("\n") if (m := BULLET.match(line.strip()))]


def need(d, key, where):
    if key not in d:
        die(f"{where}: needs a '{key}' section")
    return d[key]


def render_home(static_list):
    path = CONTENT / "home.md"
    where = rel(path)
    meta, body = parse(path)
    top = sections(body, 1)

    intro = inline(need(top, "Intro", where))
    # keep the last two words and the flag on one line
    intro = re.sub(r"(\S+ \S+) (<svg class=\"flag-ch\".*?</svg>)(\S*)",
                   r'<span style="white-space:nowrap">\1 \2\3</span>', intro)

    about = ordered_sections(need(top, "About", where), 2)
    if len(about) != 2:
        die(f"{where}: About needs two '##' cards: the intro card and the focus card")
    (about_title, about_text), (focus_title, focus_text) = about

    jobs = []
    for role, text in ordered_sections(need(top, "Experience", where), 2):
        f, rest = fields(text)
        when = html.escape(f.get("when", ""), quote=False).replace("– ", "–<br>", 1)
        bullets = "\n".join(f"        <li>{inline(i)}</li>" for i in list_items(rest))
        jobs.append(
            "<li>\n"
            f'    <div class="when">{when}</div>\n'
            '    <div class="what">\n'
            f"        <h3>{inline(role)}</h3>\n"
            f'        <p class="org">{inline(f.get("where", ""))}</p>\n'
            "        <ul>\n" + indent(bullets, 4) + "\n        </ul>\n"
            "    </div>\n"
            "</li>"
        )

    education = []
    for item in list_items(need(top, "Education", where)):
        m = re.match(r"\*\*(.+?)\*\*\s*(.*)", item)
        if not m:
            die(f"{where}: Education items look like '- **Degree** School · dates'")
        education.append(f"<li><strong>{inline(m.group(1))}</strong><span>{inline(m.group(2))}</span></li>")

    def tags(text):
        names = [s.strip() for s in text.replace("\n", " ").split(",") if s.strip()]
        return "".join(f'<span class="tech-tag">{html.escape(s)}</span>' for s in names)

    skills_text = need(top, "Skills", where)
    groups = list_items(skills_text)
    if groups:  # "- Topic: a, b, c" lines
        skill_parts = []
        for item in groups:
            topic, sep, names = item.partition(":")
            if not sep:
                die(f"{where}: Skills items look like '- Topic: skill, skill'")
            skill_parts.append(
                '<div class="skill-group">\n'
                f'    <p class="skill-topic">{inline(topic.strip())}</p>\n'
                f'    <div class="tech-tags">{tags(names)}</div>\n'
                "</div>"
            )
        skills = "\n".join(skill_parts)
    else:  # a single comma-separated line
        skills = f'<div class="tech-tags">{tags(skills_text)}</div>'

    recognition = []
    for item in list_items(need(top, "Recognition", where)):
        year, _, text = item.partition(":")
        recognition.append(f"<li><time>{year.strip()}</time><span>{inline(text.strip())}</span></li>")

    values = {
        "generated_note": f"Generated from {where} and content/portfolio.md by tools/build.py. Edit those, not this file.",
        "location": html.escape(meta.get("location", ""), quote=False),
        "tagline": inline(meta.get("tagline", "")),
        "intro": intro,
        "about_title": inline(about_title),
        "about": indent(markdown(about_text, where), 16),
        "focus_title": inline(focus_title),
        "focus": indent("\n".join(f"<li>{inline(i)}</li>" for i in list_items(focus_text)), 20),
        "timeline": indent("\n".join(jobs), 20),
        "education": indent("\n".join(education), 20),
        "skills": indent(skills, 16),
        "portfolio_sub": inline(need(top, "Portfolio", where)),
        "portfolio_static": static_list,
        "recognition": indent("\n".join(recognition), 20),
    }
    return fill((TEMPLATES / "index.html").read_text(encoding="utf-8"), values, where)


# ---------------------------------------------------------------- portfolio (system.js)

def js_str(s):
    return "'" + s.replace("\\", "\\\\").replace("'", "\\'") + "'"


def js_tpl(s):
    return "`" + s.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${") + "`"


def part_body(text, where):
    """A part's body: paragraphs, then optional '### Title' items (used for talks)."""
    def para_links(h):
        # a paragraph that is only a link becomes a read-more link
        h = re.sub(r"<p><a href=", '<p><a class="read-more" href=', h)
        return h.replace(" →</a>", f" {ARROW}</a>")

    chunks = re.split(r"^### ", text, flags=re.M)
    out = []
    if chunks[0].strip():
        out.append(para_links(markdown(chunks[0], where).replace("\n\n", "\n")))
    for chunk in chunks[1:]:
        name, _, rest = chunk.partition("\n")
        inner = para_links(markdown(rest, where).replace("\n\n", "")) if rest.strip() else ""
        out.append(f'<div class="item"><strong>{inline(name.strip())}</strong>{inner}</div>')
    return "\n".join(out)


def load_portfolio():
    path = CONTENT / "portfolio.md"
    where = rel(path)
    parts = []
    for pid, text in ordered_sections(path.read_text(encoding="utf-8"), 1):
        f, body = fields(text)
        for key in ("eyebrow", "title"):
            if key not in f:
                die(f"{where}: part '{pid}' needs '{key.capitalize()}:'")
        links = []
        for label, url in links_in(f.get("links", "")):
            label = html.escape(label, quote=False).replace(" →", f" {ARROW}")
            links.append((url, label, url.startswith(("http://", "https://"))))
        parts.append({
            "id": pid, "eyebrow": f["eyebrow"], "title": f["title"], "status": f.get("status"),
            "live": f.get("live", "").lower() in ("yes", "true"),
            "index": f.get("index", "yes").lower() not in ("no", "false"),
            "tags": [t.strip() for t in f.get("tags", "").split(",") if t.strip()],
            "links": links, "body": part_body(body, f"{where} ({pid})"),
        })
    return parts


def render_parts_js(parts):
    out = ["const PARTS = {"]
    for n, p in enumerate(parts):
        fields_js = [
            f"eyebrow: {js_str(inline(p['eyebrow']))}",
            f"title: {js_str(inline(p['title']))}",
        ]
        if p["status"]:
            fields_js.append(f"status: {js_str(inline(p['status']))}")
        if p["live"]:
            fields_js.append("live: true")
        fields_js.append(f"body: {js_tpl(p['body'])}")
        if p["tags"]:
            fields_js.append("tags: [" + ", ".join(js_str(t) for t in p["tags"]) + "]")
        if p["links"]:
            items = []
            for url, label, external in p["links"]:
                items.append(f"[{js_str(url)}, {js_str(label)}" + (", true]" if external else "]"))
            fields_js.append("links: [" + ", ".join(items) + "]")
        comma = "," if n < len(parts) - 1 else ""
        out.append(f"    {p['id']}: {{\n        " + ",\n        ".join(fields_js) + f"\n    }}{comma}")
    out.append("};")
    order = [p["id"] for p in parts if p["index"]]
    out.append("// order of the index under the graph")
    out.append("const PARTS_ORDER = [" + ", ".join(js_str(i) for i in order) + "];")
    return indent("\n".join(out), 4)


def render_static(parts):
    """The plain-HTML portfolio list in index.html, for no-JS readers and LLM agents."""
    arts = []
    for p in parts:
        if not p["index"]:
            continue
        eyebrow = inline(p["eyebrow"]) + (f" · {inline(p['status'])}" if p["status"] else "")
        lines = [f'<p class="eyebrow">{eyebrow}</p>', f"<h3>{inline(p['title'])}</h3>", p["body"]]
        if p["tags"]:
            lines.append(f'<p class="tags">{" · ".join(html.escape(t) for t in p["tags"])}</p>')
        if p["links"]:
            links = " ".join(f'<a class="read-more" href="{html.escape(u)}">{label}</a>' for u, label, _ in p["links"])
            lines.append(f'<p class="card-links">{links}</p>')
        arts.append("<article>\n" + indent("\n".join(lines), 4) + "\n</article>")
    return indent("\n".join(arts), 16)


GEN_START = "    // ---- generated from content/portfolio.md by tools/build.py: edit that file, not this block ----"
GEN_END = "    // ---- end of generated block ----"


def render_system_js(parts):
    src = (ROOT / "system.js").read_text(encoding="utf-8")
    pattern = re.escape(GEN_START) + r"\n.*?" + re.escape(GEN_END)
    if not re.search(pattern, src, re.S):
        die("system.js: can't find the generated PARTS block markers")
    block = GEN_START + "\n" + render_parts_js(parts) + "\n" + GEN_END
    return re.sub(pattern, lambda m: block, src, flags=re.S)


# ---------------------------------------------------------------- main

def outputs():
    files = {}
    for folder in PAGE_FOLDERS:
        for src in sorted((CONTENT / folder).glob("*.md")):
            if src.name.startswith("_"):  # templates to copy, not pages
                continue
            files[ROOT / folder / (src.stem + ".html")] = render_page(src)
    parts = load_portfolio()
    files[ROOT / "system.js"] = render_system_js(parts)
    files[ROOT / "index.html"] = render_home(render_static(parts))
    return files


def main():
    check = "--check" in sys.argv[1:]
    stale = []
    for out, page in outputs().items():
        current = out.read_text(encoding="utf-8") if out.exists() else None
        if page == current:
            continue
        if check:
            stale.append(rel(out))
        else:
            out.write_text(page, encoding="utf-8")
            print(f"built {rel(out)}")
    if stale:
        print("These files don't match their Markdown source. Run python3 tools/build.py and commit:")
        for name in stale:
            print(f"  - {name}")
        sys.exit(1)


if __name__ == "__main__":
    main()
