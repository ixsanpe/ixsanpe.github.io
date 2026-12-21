# Working on this site

Personal portfolio on GitHub Pages. Content is written in Markdown under `content/` and turned into HTML by `tools/build.py`. The README explains the structure and the Markdown syntax (`::: section`, `@include`, `{.class}`).

## Writing: it must sound like me, not like AI

- Write in first person, plain and short. Say what I did and why, in everyday words.
- Avoid AI phrasing: no "taught me", "lessons from", "how X fits together", "Why it matters", "the key insight", grand openers or closing morals. If a heading or sentence sounds like a slide title, rewrite it.
- Prefer concrete facts and numbers over adjectives. Don't add claims the source material doesn't support (e.g. don't widen a training benchmark to "LLMs and inference").
- Keep posts brief. Cut sections that state the obvious rather than trimming every sentence. Fewer, shorter lists (about 4 items, not 8).
- Headings: plain and descriptive ("How the formats store data"), not clever.
- Sources: a simple list, `[Name](link): what it is`, in plain words. Only link pages that open.
- When I give my own words (often dictated and messy), keep my meaning and my point of view; just clean them up.

## Drawings

Small, simple diagrams help more than paragraphs. Put them in `content/snippets/<project>/*.html` as inline SVG using the site's CSS variables (`--accent`, `--text`, `--text-muted`, `--border`, `--surface`), so they work in light and dark mode. Wrap wide ones so they scroll sideways on mobile.

## How to work with me

1. Do a light pass first, then we shape it together.
2. Always list exactly what you changed (quote new text when it's short), and flag anything I should verify.
3. Show me the preview: start the `site` server from `.claude/launch.json` and open the page. Add `?v=N` to bust the cache.
4. Don't commit or push unless I ask. Never commit `.claude/`.

## Checks after every change

```bash
python3 tools/build.py
python3 tools/check_site_sync.py
```

`python3 tools/build.py --check` runs in CI. A new page in `projects/` or `talks/` must be linked from `system.js` (the portfolio graph), the `.sys-static` list and `llms.txt`, or the sync check fails.

## Portfolio graph

Nodes, edges and positions live in `system.js` (`NODES`, `EDGES`, `LAYOUTS` with `wide` and `narrow`). Panel text lives in `content/portfolio.md`. After moving nodes or arrows, check both desktop and mobile.
