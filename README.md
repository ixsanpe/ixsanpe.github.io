# ixsanpe.github.io

Personal portfolio of Ixeia Sánchez Périz — Senior SWE in Data & AI Systems.

## Structure

```
.
├── content/               # ✏️ All the writing, in Markdown. Edit these.
│   ├── home.md            #    Home page: intro, about, experience, education, skills, recognition
│   ├── portfolio.md       #    The parts of the interactive portfolio
│   ├── projects/*.md      #    Project write-ups
│   ├── talks/*.md         #    Talk pages
│   └── snippets/          #    Hand-made HTML (SVG diagrams, tables, meta tags) the Markdown pulls in
├── templates/             # Page layouts the build fills in, plus per-page CSS (styles/) and JS (scripts/)
├── tools/build.py         # Turns content/ into the HTML pages
├── index.html             # Generated: main page
├── projects/, talks/      # Generated: write-up pages
├── system.js              # Interactive portfolio; its PARTS block is generated from portfolio.md
├── style.css, system.css  # Design tokens and shared components
├── botanicals.js          # Line-art generator (ferns, leaf, edelweiss, pine, ridge)
├── llms.txt               # Plain-text summary of the site for LLM agents (llmstxt.org), hand-written
├── DESIGN_SYSTEM.md       # Design system spec
├── assets/                # Images and video
└── tools/                 # check_site_sync.py, generated-media sources (tools/sailor-video)
```

## Writing

All the text lives in `content/`. Edit the Markdown, then build and commit both the `.md` and the generated HTML:

```bash
python3 tools/build.py
```

Never edit `index.html`, `projects/*.html`, `talks/*.html` or the PARTS block in `system.js` by hand: the next build overwrites them. Each generated file says where it came from. CI runs `python3 tools/build.py --check` and fails if a generated file doesn't match its Markdown.

### A project or talk page

```markdown
---
title: A world model for my robot vacuum
kicker: Personal project • 2026 • in progress
tags: PyTorch, DINOv2, World models
buttons: [Code on GitHub](https://github.com/ixsanpe/systems-lab)
---

I wanted to learn how world models work...

## How it works

- **Data.** I drove it around with random commands...

![Alt text for screen readers](../assets/pic.jpg "Caption under the image")

@include robot-world-model/setup.html
```

Every `##` heading gets an anchor (`#how-it-works`), and a page with three or more of them gets a map button in the bottom-right corner that opens a "Sections" guide (like the Route card on the home page): it marks the section you're reading and jumps to any section on click. Add `toc: no` to the front matter to leave the index out.

What you can use in the body:

| Write | You get |
| --- | --- |
| `## Heading`, paragraphs, `- lists`, `1. lists` | the usual |
| `**bold**`, `*italic*`, `` `code` ``, `[text](url)` | the usual; links to other sites open in a new tab |
| `![alt](../assets/pic.jpg "Caption")` on its own line | an image with a caption |
| `@include folder/name.html` | pastes `content/snippets/folder/name.html` (diagrams, tables) |
| a paragraph starting with `<` | kept as raw HTML |
| `{.learned} Some text` | a paragraph with that CSS class (`{div.note} …` for a div) |
| `{.resources}` alone on the line above a list | puts the class on that list |
| `{.tips#tips}` above a `1.` list | class and id on the list; each numbered item gets `data-n`, which the diagram pins on the Fitness page use to light up the matching card |
| `::: section` … `:::` | wraps what's between in `<section class="section">` (`::: note` gives a div) |
| `+++` | everything above it goes in the page header, under the title |

Optional front-matter keys: `page_title` (browser tab, if not the title), `lede` (intro under the title), `layout: talk` with `image` and `image_alt`, `head` (a snippet of `<meta>` tags), `css` (files in `templates/styles/`, default `project.css`), `script` (a file in `templates/scripts/`). In `title`, `*words*` get the accent colour. The full reference is at the top of `tools/build.py`.

To start a new write-up, copy `content/projects/_template.md` (files starting with `_` aren't built).

### The home page

`content/home.md` has one `#` section per part of the page: Intro, About, Experience, Education, Skills, Portfolio (the line under the heading) and Recognition. Each job in Experience is a `##` heading with `When:` and `Where:` lines under it, then its bullets. In the intro, `:swiss-flag:` draws the flag. The hero links, the contact section and the layout stay in `templates/index.html`.

### The portfolio

`content/portfolio.md` has one `#` section per part of the interactive system, with `Eyebrow:`, `Title:`, `Status:`, `Tags:` and `Links:` lines, then the text. The build writes it into PARTS in `system.js` and into the plain-HTML list in `index.html`, so the two can't drift apart. Where each part sits in the graph (NODES, LAYOUTS, EDGES) is still in `system.js`.

## Adding a project

1. Add a section for it in `content/portfolio.md`.
2. Add its node in `system.js` (NODES, its position in both LAYOUTS, and any EDGES).
3. Optional: write it up in `content/projects/your-project.md` and link it from the `Links:` line.
4. Add it to `llms.txt`, then run `python3 tools/build.py`.

See `DESIGN_SYSTEM.md` §8 for details.

## Humans and LLM agents

The site has one set of content, written for both kinds of reader:

- **Interactive view** (`system.js`): what people see in a browser.
- **Plain-HTML list** (`.sys-static` in `index.html`): the same projects as static HTML with real links, generated from the same `content/portfolio.md`. It shows when JavaScript is off, and scrapers and LLM agents read it. `system.css` hides it once the `js` class is set on `<html>`.
- **`llms.txt`**: a Markdown summary at the site root (experience, projects, talks, contact) for LLM tools.
- **JSON-LD** (`<head>` of `index.html`): schema.org `Person` data such as job title, employer and profile links.

The first two come from `content/`. When you change experience or projects, also update `llms.txt` and the JSON-LD (in `templates/index.html`) by hand. Then check they agree:

```bash
python3 tools/check_site_sync.py
```

The same check runs in GitHub Actions on every pull request and push to `main` (`.github/workflows/check-site-sync.yml`). It fails if:

- a page in `projects/` or `talks/` isn't linked from `system.js`, the plain-HTML list and `llms.txt`
- an external link in `system.js` (code, video) is missing from the plain-HTML list or `llms.txt`
- `llms.txt` or the plain-HTML list links to a file that doesn't exist
- a role in the Experience timeline is missing from `llms.txt`
- the JSON-LD isn't valid, or its `jobTitle` doesn't match the current role

It checks links and role names, not wording, so read `llms.txt` over when you rewrite a description.

## Local development

```bash
python3 -m http.server 8000
```

Visit `http://localhost:8000`.

## Deployment

Push to `main`. GitHub Pages deploys to `https://ixsanpe.github.io`.
