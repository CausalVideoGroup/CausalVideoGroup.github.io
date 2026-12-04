#!/usr/bin/env python3
"""Generate website indexes from discussion metadata using the standard library."""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from pathlib import Path

try:
    from .new_discussion import load_people
except ImportError:  # Direct execution: python3 scripts/build_site.py
    from new_discussion import load_people


START = "<!-- GENERATED:{name}:START -->"
END = "<!-- GENERATED:{name}:END -->"


@dataclass(frozen=True)
class Discussion:
    directory: str
    title: str
    date: str
    topic_slug: str
    leader_name: str
    leader_short_name: str
    status: str
    summary: str
    tags: tuple[str, ...]
    related_projects: tuple[str, ...]
    slides_english: str | None = None


@dataclass(frozen=True)
class Project:
    directory: str
    title: str
    slug: str
    status: str
    summary: str
    leader_name: str
    leader_short_name: str
    tags: tuple[str, ...]


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] == '"':
        return value[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    return value


def read_discussion_metadata(path: Path) -> Discussion:
    """Read the documented metadata fields without requiring a YAML package."""
    lines = path.read_text(encoding="utf-8").splitlines()
    scalar: dict[str, str] = {}
    leader: dict[str, str] = {}
    lists: dict[str, list[str]] = {"tags": [], "related_projects": []}
    index = 0

    while index < len(lines):
        line = lines[index]
        top = re.fullmatch(r"([a-z_]+):(?:\s*(.*))?", line)
        if not top:
            index += 1
            continue
        key, raw_value = top.group(1), (top.group(2) or "")
        if key == "leader":
            index += 1
            while index < len(lines):
                nested = re.fullmatch(r"  ([a-z_]+):\s*(.+)", lines[index])
                if not nested:
                    break
                leader[nested.group(1)] = unquote(nested.group(2))
                index += 1
            continue
        if key in lists:
            index += 1
            while index < len(lines):
                item = re.fullmatch(r"  -\s+(.+)", lines[index])
                if not item:
                    break
                lists[key].append(unquote(item.group(1)))
                index += 1
            continue
        if raw_value in (">", ">-", "|", "|-"):
            index += 1
            parts: list[str] = []
            while index < len(lines) and (not lines[index] or lines[index].startswith("  ")):
                parts.append(lines[index].strip())
                index += 1
            scalar[key] = " ".join(part for part in parts if part)
            continue
        scalar[key] = unquote(raw_value)
        index += 1

    required = ("title", "date", "topic_slug", "status", "summary")
    missing = [key for key in required if not scalar.get(key)]
    missing.extend(key for key in ("name", "short_name") if not leader.get(key))
    if missing:
        raise ValueError(f"{path}: missing metadata fields: {', '.join(missing)}")
    return Discussion(
        directory=path.parent.name,
        title=scalar["title"],
        date=scalar["date"],
        topic_slug=scalar["topic_slug"],
        leader_name=leader["name"],
        leader_short_name=leader["short_name"],
        status=scalar["status"],
        summary=scalar["summary"],
        tags=tuple(lists["tags"]),
        related_projects=tuple(lists["related_projects"]),
        slides_english=scalar.get("slides_english") or None,
    )


def load_discussions(root: Path) -> list[Discussion]:
    discussions = [
        read_discussion_metadata(path)
        for path in (root / "discussions").glob("*/metadata.yaml")
    ]
    return sorted(discussions, key=lambda item: (item.date, item.directory), reverse=True)


def read_project_metadata(path: Path) -> Project:
    text = path.read_text(encoding="utf-8")
    def value(key: str) -> str:
        match = re.search(rf"^{key}:\s+(.+)$", text, re.MULTILINE)
        return unquote(match.group(1)) if match else ""
    summary_match = re.search(r"^summary:\s+[>|]-?\n((?:  .*\n?)+)", text, re.MULTILINE)
    summary = " ".join(line.strip() for line in summary_match.group(1).splitlines()) if summary_match else value("summary")
    leader = re.search(r'^leaders:\n  - name:\s+"?([^"\n]+)"?\n    short_name:\s+([a-z0-9-]+)', text, re.MULTILINE)
    tag_block = re.search(r"^tags:\n((?:  - .+\n?)+)", text, re.MULTILINE)
    tags = tuple(re.findall(r"^  - (.+)$", tag_block.group(1), re.MULTILINE)) if tag_block else ()
    if not all((value("title"), value("slug"), value("status"), summary, leader)):
        raise ValueError(f"{path}: incomplete project metadata")
    return Project(path.parent.name, value("title"), value("slug"), value("status"), summary, leader.group(1), leader.group(2), tags)


def load_projects(root: Path) -> list[Project]:
    return sorted((read_project_metadata(path) for path in (root / "projects").glob("*/metadata.yaml")), key=lambda item: item.title.lower())


def replace_region(source: str, name: str, content: str) -> str:
    start, end = START.format(name=name), END.format(name=name)
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    if not pattern.search(source):
        raise ValueError(f"generated region {name!r} not found")
    return pattern.sub(f"{start}\n{content.rstrip()}\n{end}", source, count=1)


def tags_html(tags: tuple[str, ...]) -> str:
    return " ".join(f'<span class="tag">{html.escape(tag)}</span>' for tag in tags)


INLINE_MARKDOWN = re.compile(
    r"(`[^`]+`|\[[^\]]+\]\([^)]+\)|https?://[^\s<]+|\*\*[^*]+\*\*)"
)


def render_inline_markdown(source: str) -> str:
    """Render the small inline-Markdown subset used by discussion notes."""
    rendered: list[str] = []
    cursor = 0
    for match in INLINE_MARKDOWN.finditer(source):
        rendered.append(html.escape(source[cursor:match.start()]))
        token = match.group(0)
        if token.startswith("`"):
            rendered.append(f"<code>{html.escape(token[1:-1])}</code>")
        elif token.startswith("["):
            label, url = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", token).groups()
            rendered.append(
                f'<a href="{html.escape(url, quote=True)}">{html.escape(label)}</a>'
            )
        elif token.startswith("http"):
            rendered.append(
                f'<a href="{html.escape(token, quote=True)}">{html.escape(token)}</a>'
            )
        else:
            rendered.append(f"<strong>{html.escape(token[2:-2])}</strong>")
        cursor = match.end()
    rendered.append(html.escape(source[cursor:]))
    return "".join(rendered)


def render_markdown(source: str) -> tuple[str, str, bool]:
    """Return title, styled HTML body, and whether Mermaid is required."""
    lines = source.splitlines()
    title = "Discussion material"
    output: list[str] = []
    paragraph: list[str] = []
    list_type: str | None = None
    code_lines: list[str] = []
    code_language = ""
    in_code = False
    uses_mermaid = False

    def close_paragraph() -> None:
        if paragraph:
            output.append(f"<p>{render_inline_markdown(' '.join(paragraph))}</p>")
            paragraph.clear()

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            output.append(f"</{list_type}>")
            list_type = None

    for line in lines:
        fence = re.fullmatch(r"```\s*([A-Za-z0-9_-]*)", line)
        if fence:
            close_paragraph()
            close_list()
            if not in_code:
                in_code = True
                code_language = fence.group(1).lower()
                code_lines = []
            else:
                code = "\n".join(code_lines)
                if code_language == "mermaid":
                    output.append(f'<pre class="mermaid">{html.escape(code)}</pre>')
                    uses_mermaid = True
                else:
                    language_class = f' class="language-{html.escape(code_language)}"' if code_language else ""
                    output.append(f"<pre><code{language_class}>{html.escape(code)}</code></pre>")
                in_code = False
            continue
        if in_code:
            code_lines.append(line)
            continue
        if not line.strip():
            close_paragraph()
            close_list()
            continue
        heading = re.fullmatch(r"(#{1,4})\s+(.+)", line)
        if heading:
            close_paragraph()
            close_list()
            level = len(heading.group(1))
            heading_text = heading.group(2)
            if level == 1 and title == "Discussion material":
                title = heading_text
            else:
                output.append(f"<h{level}>{render_inline_markdown(heading_text)}</h{level}>")
            continue
        item = re.fullmatch(r"\s*[-*]\s+(.+)", line)
        ordered_item = re.fullmatch(r"\s*\d+\.\s+(.+)", line)
        if item or ordered_item:
            close_paragraph()
            desired_type = "ul" if item else "ol"
            if list_type != desired_type:
                close_list()
                output.append(f"<{desired_type}>")
                list_type = desired_type
            item_text = (item or ordered_item).group(1)
            task = re.fullmatch(r"\[([ xX])\]\s+(.+)", item_text)
            if task:
                checked = " checked" if task.group(1).lower() == "x" else ""
                output.append(
                    f'<li class="task-item"><input type="checkbox" disabled{checked}> '
                    f"{render_inline_markdown(task.group(2))}</li>"
                )
            else:
                output.append(f"<li>{render_inline_markdown(item_text)}</li>")
            continue
        close_list()
        paragraph.append(line.strip())

    if in_code:
        output.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
    close_paragraph()
    close_list()
    return title, "\n".join(output), uses_mermaid


def discussion_material_page(item: Discussion, source_path: Path) -> str:
    title, body, uses_mermaid = render_markdown(source_path.read_text(encoding="utf-8"))
    mermaid = ""
    if uses_mermaid:
        mermaid = '''\n<script type="module">
  import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";
  mermaid.initialize({ startOnLoad: true, theme: "neutral" });
</script>'''
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{html.escape(title, quote=True)} for {html.escape(item.title, quote=True)}.">
  <title>{html.escape(title)} · {html.escape(item.title)} · CausalVideoGroup</title>
  <link rel="stylesheet" href="../../styles/main.css">
</head>
<body>
  <header class="site-header"><div class="nav-wrap">
    <a class="brand" href="../../">CausalVideoGroup</a>
    <nav class="site-nav" aria-label="Discussion navigation"><a href="./">Overview</a><a href="summary.html">Summary</a><a href="references.html">References</a><a href="meeting-note.html">Meeting note</a></nav>
  </div></header>
  <main>
    <header class="page-header"><p class="eyebrow">{html.escape(item.date)} · {html.escape(item.leader_name)}</p><h1>{html.escape(title)}</h1><p class="lede">{html.escape(item.title)}</p></header>
    <article class="prose markdown-body">{body}</article>
  </main>
  <footer class="site-footer"><div class="site-footer-inner"><span>© CausalVideoGroup</span><a href="./">Back to discussion</a></div></footer>{mermaid}
</body>
</html>
'''


def build_discussion_materials(root: Path, discussions: list[Discussion]) -> None:
    for item in discussions:
        folder = root / "discussions" / item.directory
        for source_name in ("references.md", "meeting-note.md"):
            source_path = folder / source_name
            if source_path.is_file():
                destination = source_path.with_suffix(".html")
                destination.write_text(
                    discussion_material_page(item, source_path), encoding="utf-8"
                )


def presentation_edition_links(item: Discussion, prefix: str) -> str:
    original = f"{prefix}discussions/{item.directory}/presentation.html"
    links = (
        f'<a class="edition-link" href="{html.escape(original, quote=True)}" '
        f'hreflang="zh-CN" aria-label="Oral presentation: {html.escape(item.title, quote=True)}">Oral</a>'
    )
    if not item.slides_english:
        return links
    url = f"{prefix}discussions/{item.directory}/{item.slides_english}"
    return links + ' ' + (
        f'<a class="edition-link" href="{html.escape(url, quote=True)}" '
        f'hreflang="en" lang="en" aria-label="English version: {html.escape(item.title, quote=True)}">English</a>'
    )


def build_discussion_presentation_links(root: Path, discussions: list[Discussion]) -> None:
    """Place a direct English link next to the existing Chinese Oral link."""
    legacy_options = re.compile(r'\s*<!-- GENERATED:presentation-language:START -->.*?<!-- GENERATED:presentation-language:END -->\s*', re.DOTALL)
    original_link = re.compile(r'<a\b([^>]*\bhref="presentation\.html"[^>]*)>.*?</a>', re.DOTALL)
    navigation = re.compile(r'(<nav\b[^>]*class="[^"]*\bsite-nav\b[^"]*"[^>]*>)(.*?)(</nav>)', re.DOTALL)
    for item in discussions:
        if not item.slides_english:
            continue
        folder = root / "discussions" / item.directory
        english_link = re.compile(r'\s*<a\b[^>]*\bhref="' + re.escape(item.slides_english) + r'"[^>]*>.*?</a>', re.DOTALL)
        for page in sorted(folder.glob("*.html")):
            if page.name == "presentation.html":
                continue
            source = page.read_text(encoding="utf-8")
            rendered = legacy_options.sub('\n', source)
            if page.name != item.slides_english:
                rendered = english_link.sub('', rendered)

                def pair(match):
                    attributes = re.sub(r'\s+(?:hreflang|lang|aria-current)="[^"]*"', '', match[1])
                    english_class = ' class="button secondary"' if re.search(r'class="[^"]*\bbutton\b', attributes) else ''
                    return (
                        f'<a{attributes} hreflang="zh-CN">Oral</a> '
                        f'<a{english_class} href="{html.escape(item.slides_english, quote=True)}" hreflang="en">English</a>'
                    )

                rendered, count = original_link.subn(pair, rendered)
                if not count:
                    links = (
                        '<a href="presentation.html" hreflang="zh-CN">Oral</a> '
                        f'<a href="{html.escape(item.slides_english, quote=True)}" hreflang="en">English</a>'
                    )
                    rendered, count = navigation.subn(lambda match: match[1] + match[2].rstrip() + links + match[3], rendered, count=1)
                    if not count:
                        raise ValueError(f"{page}: missing navigation for presentation links")
            page.write_text(rendered, encoding="utf-8")


def discussion_card(item: Discussion, prefix: str) -> str:
    url = f"{prefix}discussions/{html.escape(item.directory)}/"
    return (
        '<article class="card">'
        f'<p class="meta">{html.escape(item.date)} · {html.escape(item.leader_name)}</p>'
        f'<h3>{html.escape(item.title)}</h3>'
        f'<p>{html.escape(item.summary)}</p>'
        f'<p><span class="tag">{html.escape(item.status)}</span> {tags_html(item.tags)}</p>'
        f'<div class="card-actions"><a class="card-link" href="{url}">Read discussion</a>'
        f'{presentation_edition_links(item, prefix)}</div>'
        '</article>'
    )


def project_card(item: Project, prefix: str) -> str:
    return ('<article class="card">' f'<p class="meta">{html.escape(item.status)} · {html.escape(item.leader_name)}</p>' f'<h3>{html.escape(item.title)}</h3><p>{html.escape(item.summary)}</p>' f'<p>{tags_html(item.tags)}</p><a class="card-link" href="{prefix}projects/{html.escape(item.slug)}/" hreflang="en">View project (English)</a></article>')


def write_region(path: Path, name: str, content: str) -> None:
    source = path.read_text(encoding="utf-8")
    rendered = replace_region(source, name, content)
    path.write_text(rendered, encoding="utf-8")


def build(root: Path) -> None:
    try:
        from .build_english import build as build_english
    except ImportError:
        from build_english import build as build_english
    build_english(root)
    discussions = load_discussions(root)
    projects = load_projects(root)
    leaders = load_people(root / "data" / "people.yaml")
    build_discussion_materials(root, discussions)
    build_discussion_presentation_links(root, discussions)

    recent = discussions[:3]
    home_content = (
        '<div class="grid">'
        + "\n".join(discussion_card(item, "") for item in recent)
        + "</div>"
        if recent
        else '<div class="empty-state">No discussions have been published yet.</div>'
    )
    write_region(root / "index.html", "recent-discussions", home_content)

    project_content = ('<div class="grid">' + "\n".join(project_card(item, "") for item in projects) + '</div>') if projects else '<div class="empty-state">Public project pages will appear here.</div>'
    write_region(root / "index.html", "project-list", project_content)
    project_archive = ('<div class="grid">' + "\n".join(project_card(item, "../") for item in projects) + '</div>') if projects else '<div class="empty-state">No public projects have been added yet.</div>'
    write_region(root / "projects" / "index.html", "project-archive", project_archive)

    archive_content = (
        '<div class="grid">'
        + "\n".join(discussion_card(item, "../") for item in discussions)
        + "</div>"
        if discussions
        else '<div class="empty-state">No discussions have been published yet.</div>'
    )
    write_region(root / "discussions" / "index.html", "discussion-archive", archive_content)

    group_cards = []
    discussion_leader_cards = []
    for short_name, leader in leaders.items():
        led = [item for item in discussions if item.leader_short_name == short_name]
        owned = [item for item in projects if item.leader_short_name == short_name]
        links = "".join(
            f'<li><a href="../discussions/{html.escape(item.directory)}/">{html.escape(item.date)} · {html.escape(item.title)}</a> {presentation_edition_links(item, "../")}</li>'
            for item in led
        )
        project_links = "".join(
            f'<li><a href="../projects/{html.escape(item.slug)}/" hreflang="en">Project · {html.escape(item.title)} (English)</a></li>'
            for item in owned
        )
        detail = f"<ul>{project_links}{links}</ul>" if project_links or links else "<p>No published projects or discussions yet.</p>"
        if leader.role == "group-leader":
            detail = ""
        profile_links = []
        if leader.email:
            profile_links.append(f'<a href="mailto:{html.escape(leader.email)}">Email</a>')
        if leader.github:
            profile_links.append(f'<a href="https://github.com/{html.escape(leader.github)}">GitHub</a>')
        if leader.website:
            profile_links.append(f'<a href="{html.escape(leader.website)}">Website</a>')
        profiles = f'<p class="person-links">{" · ".join(profile_links)}</p>' if profile_links else ""
        card = (
            f'<article class="card"><p class="meta">{html.escape(leader.role.replace("-", " ").title())} · {html.escape(short_name)}</p>'
            f'<h3>{html.escape(leader.name)}</h3>{profiles}{detail}</article>'
        )
        if leader.role == "group-leader":
            group_cards.append(card)
        else:
            discussion_leader_cards.append(card)
    people_content = (
        '<div class="leadership-row">' + "\n".join(group_cards) + '</div>'
        '<h2 class="people-section-title">Discussion Leaders</h2>'
        '<div class="grid">' + "\n".join(discussion_leader_cards) + '</div>'
    )
    write_region(root / "people" / "index.html", "people-list", people_content)

    tag_map: dict[str, list[Discussion]] = {}
    for item in discussions:
        for tag in item.tags:
            tag_map.setdefault(tag, []).append(item)
    project_tag_map: dict[str, list[Project]] = {}
    for item in projects:
        for tag in item.tags:
            project_tag_map.setdefault(tag, []).append(item)
    tag_cards = []
    for tag in sorted(set(tag_map) | set(project_tag_map)):
        items = tag_map.get(tag, [])
        links = "".join(
            f'<li><a href="../discussions/{html.escape(item.directory)}/">{html.escape(item.title)}</a> {presentation_edition_links(item, "../")}</li>'
            for item in items
        )
        project_links = "".join(
            f'<li><a href="../projects/{html.escape(item.slug)}/" hreflang="en">Project · {html.escape(item.title)} (English)</a></li>'
            for item in project_tag_map.get(tag, [])
        )
        tag_cards.append(
            f'<article class="card"><p class="meta">{len(items)} discussion(s) · {len(project_tag_map.get(tag, []))} project(s)</p>'
            f'<h3>{html.escape(tag)}</h3><ul>{project_links}{links}</ul></article>'
        )
    tag_content = (
        '<div class="grid">' + "\n".join(tag_cards) + "</div>"
        if tag_cards
        else '<div class="empty-state">No tags have been published yet.</div>'
    )
    write_region(root / "tags" / "index.html", "tag-list", tag_content)

    base = "https://causalvideogroup.github.io"
    urls = [
        f"{base}/", f"{base}/about.html", f"{base}/guidelines.html",
        f"{base}/contribute.html", f"{base}/projects/",
        f"{base}/discussions/", f"{base}/people/", f"{base}/tags/",
    ]
    urls.extend(f"{base}/projects/{item.slug}/" for item in projects)
    urls.extend(f"{base}/discussions/{item.directory}/" for item in discussions)
    if (root / 'docs' / 'archive-audit.html').is_file():
        urls.append(f'{base}/docs/archive-audit.html')
    for item in discussions:
        if (root / 'discussions' / item.directory / 'presentation-en.html').is_file():
            urls.append(f'{base}/discussions/{item.directory}/presentation-en.html')
        if (root / 'discussions' / item.directory / 'reading-en.html').is_file():
            urls.append(f'{base}/discussions/{item.directory}/reading-en.html')
        urls.extend(
            f"{base}/discussions/{item.directory}/{page}"
            for page in (
                "summary.html",
                "references.html",
                "meeting-note.html",
            )
        )
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "\n".join(f"  <url><loc>{html.escape(url)}</loc></url>" for url in urls)
    sitemap += "\n</urlset>\n"
    (root / "sitemap.xml").write_text(sitemap, encoding="utf-8")


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    build(root)
    print(f"Generated indexes for {len(load_discussions(root))} discussion(s) and {len(load_projects(root))} project(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
