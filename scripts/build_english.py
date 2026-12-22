#!/usr/bin/env python3
"""Render English reading editions while checking their original presentations."""

from __future__ import annotations

import hashlib
import html
import json
import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path


@dataclass
class Element:
    tag: str
    attrs: dict[str, str | None] = field(default_factory=dict)
    children: list = field(default_factory=list)

    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child, Element):
                yield from child.walk()

    def serialize(self) -> str:
        attrs = ''.join(f' {key}="{html.escape(value or "", quote=True)}"' for key, value in self.attrs.items())
        content = ''.join(child.serialize() if isinstance(child, Element) else html.escape(child) for child in self.children)
        return f'<{self.tag}{attrs}>{content}</{self.tag}>'


class PresentationParser(HTMLParser):
    VOID = set('area base br col embed hr img input link meta param source track wbr'.split())

    def __init__(self):
        super().__init__()
        self.root = Element('root')
        self.stack = [self.root]

    def handle_starttag(self, tag, attributes):
        node = Element(tag, dict(attributes))
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attributes):
        self.handle_starttag(tag, attributes)
        self.handle_endtag(tag)

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        self.stack[-1].children.append(data)

    def slides(self):
        slides = [node for node in self.root.walk() if 'slide' in (node.attrs.get('class') or '').split()]
        if slides:
            return slides
        # Some standalone decks navigate the direct sections of #stage.
        return [child for node in self.root.walk() if node.attrs.get('id') == 'stage'
                for child in node.children if isinstance(child, Element) and child.tag == 'section']


def read_english(source: Path, expected_count: int):
    text = source.read_text(encoding='utf-8')
    if re.search(r'[\u4e00-\u9fff]', text):
        raise ValueError(f'{source}: untranslated Chinese in English reading source')
    sections = re.split(r'^## (\d+)\. (.+)\n', text, flags=re.MULTILINE)
    entries = []
    for index in range(1, len(sections), 3):
        number, title, body = sections[index:index + 3]
        entries.append((int(number), title, body.strip()))
    if [entry[0] for entry in entries] != list(range(1, expected_count + 1)):
        raise ValueError(f'{source}: English sections must match all {expected_count} original slides in order')
    if any(not body for _, _, body in entries):
        raise ValueError(f'{source}: empty English slide')
    return entries


def slide_evidence(slide: Element, number: int) -> str:
    pieces = []
    seen = set()
    embedded = set()
    for node in slide.walk():
        if id(node) in embedded:
            continue
        if 'formula' in (node.attrs.get('class') or '').split():
            pieces.append(f'<div class="equation">{node.serialize()}</div>')
            embedded.update(id(child) for child in node.walk())
        elif node.tag == 'svg' and 'stage-mark' not in (node.attrs.get('class') or '').split():
            pieces.append(f'<figure class="original-diagram">{node.serialize()}<figcaption>Original diagram from slide {number}; labels retain the source language.</figcaption></figure>')
            embedded.update(id(child) for child in node.walk())
        elif node.tag == 'img' and node.attrs.get('src'):
            src = node.attrs['src']
            if src in seen:
                continue
            seen.add(src)
            pieces.append(f'<figure><img loading="lazy" src="{html.escape(src, quote=True)}" alt="Original figure from slide {number}"><figcaption>Figure retained from original slide {number}.</figcaption></figure>')
        elif node.tag == 'video':
            src = node.attrs.get('src')
            sources = [child for child in node.children if isinstance(child, Element) and child.tag == 'source']
            source_html = ''.join(f'<source src="{html.escape(child.attrs.get("src") or "", quote=True)}" type="{html.escape(child.attrs.get("type") or "video/mp4", quote=True)}">' for child in sources)
            attrs = f' src="{html.escape(src, quote=True)}"' if src else ''
            poster = node.attrs.get('poster')
            if poster:
                attrs += f' poster="{html.escape(poster, quote=True)}"'
            if src or sources:
                pieces.append(f'<video controls muted playsinline preload="none"{attrs}>{source_html}</video>')
        elif node.tag == 'math':
            pieces.append(f'<div class="equation">{node.serialize()}</div>')
    links = []
    for node in slide.walk():
        href = node.attrs.get('href') if node.tag == 'a' else None
        if href and not href.startswith(('#', 'javascript:')) and href not in seen:
            seen.add(href)
            label = ''.join(child for child in node.children if isinstance(child, str)).strip()
            if not label or re.search(r'[\u4e00-\u9fff]', label):
                label = f'Source {len(links) + 1}'
            links.append(f'<a href="{html.escape(href, quote=True)}">{html.escape(label)}</a>')
    if links:
        pieces.append('<p class="source-links">Original source links: ' + ' · '.join(links) + '</p>')
    return '\n'.join(pieces)


def validate_sources(root: Path):
    manifest_path = root / 'data' / 'presentation-sources.json'
    if not manifest_path.exists():
        return []
    errors = []
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    for entry in manifest['entries']:
        folder = root / 'discussions' / entry['directory']
        original = folder / entry['original']
        if not original.is_file():
            errors.append(f'{original}: missing original presentation')
            continue
        if hashlib.sha256(original.read_bytes()).hexdigest() != entry['original_sha256']:
            errors.append(f'{original}: original hash differs from audited source')
        parser = PresentationParser()
        parser.feed(original.read_text(encoding='utf-8'))
        if len(parser.slides()) != entry['slide_count']:
            errors.append(f'{original}: original slide count differs from audit')
        try:
            read_english(folder / entry['english_source'], entry['slide_count'])
        except (ValueError, FileNotFoundError) as error:
            errors.append(str(error))
        if not (folder / entry['english_page']).is_file():
            errors.append(f'{folder}: missing rendered English edition')
        if entry.get('english_presentation'):
            try:
                from .build_english_slides import validate_deck
            except ImportError:
                from build_english_slides import validate_deck
            errors.extend(validate_deck(root, entry))
    return errors


def build(root: Path):
    try:
        from .build_site import load_discussions, render_markdown
    except ImportError:
        from build_site import load_discussions, render_markdown
    manifest_path = root / 'data' / 'presentation-sources.json'
    if not manifest_path.exists():
        return
    manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
    discussions = {item.directory: item for item in load_discussions(root)}
    for entry in manifest['entries']:
        folder = root / 'discussions' / entry['directory']
        original = folder / entry['original']
        digest = hashlib.sha256(original.read_bytes()).hexdigest()
        if digest != entry['original_sha256']:
            raise ValueError(f'{original}: original hash differs from the audited source; review source and translation together')
        parser = PresentationParser()
        parser.feed(original.read_text(encoding='utf-8'))
        slides = parser.slides()
        if len(slides) != entry['slide_count']:
            raise ValueError(f'{original}: original slide count differs from the audit')
        entries = read_english(folder / entry['english_source'], len(slides))
        item = discussions[entry['directory']]
        equation_style = ''
        if any('formula' in (node.attrs.get('class') or '').split() for node in parser.root.walk()):
            for node in parser.root.walk():
                if node.tag == 'style':
                    css = ''.join(child for child in node.children if isinstance(child, str))
                    if css.lstrip().startswith('@font-face') and '.katex' in css:
                        (folder / 'assets' / 'reading-equations.css').write_text(css, encoding='utf-8')
                        equation_style = '<link rel="stylesheet" href="assets/reading-equations.css">'
                        break
        toc = '<ol>' + ''.join(f'<li><a href="#slide-{number}">{html.escape(title)}</a></li>' for number, title, _ in entries) + '</ol>'
        articles = []
        for (number, title, text), original_slide in zip(entries, slides):
            _, body, _ = render_markdown(text)
            articles.append(f'<section class="reading-slide" id="slide-{number}"><p class="eyebrow">Slide {number} / {len(slides)}</p><h2>{html.escape(title)}</h2>{body}{slide_evidence(original_slide, number)}</section>')
        page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(item.title)} · English reading notes</title><meta name="description" content="English reading edition of all {len(slides)} slides from {html.escape(item.leader_name, quote=True)}'s {item.date} presentation."><link rel="stylesheet" href="../../styles/main.css">{equation_style}<link rel="stylesheet" href="../../styles/reading-edition.css"></head>
<body><header class="site-header"><div class="nav-wrap"><a class="brand" href="../../">CausalVideoGroup</a><nav class="site-nav" aria-label="Discussion navigation"><a href="./">Overview</a><a href="presentation.html" hreflang="zh-CN">Oral</a><a href="summary.html">Summary</a><a href="references.html">References</a></nav></div></header>
<main><header class="page-header"><p class="eyebrow">{item.date} · {html.escape(item.leader_name)}</p><h1>{html.escape(item.title)}</h1><p class="lede">English reading notes · {len(slides)} slides</p><p>This companion provides an English reading of every slide, consolidating repeated explanatory notes. Original figures, equations, media, and source links are retained; figure labels keep their source language. Use the English slide presentation for keyboard navigation, interactive glossaries, detailed notes, and evidence overlays. This page is a separate reading companion.</p><p><a href="../../docs/archive-audit.html">Source verification record</a></p></header><details class="reading-contents"><summary>Contents · all {len(slides)} slides</summary>{toc}</details><article class="prose reading-edition">{''.join(articles)}</article></main>
<footer class="site-footer"><div class="site-footer-inner"><span>© CausalVideoGroup</span><a href="./">Discussion overview</a></div></footer></body></html>
'''
        (folder / entry['english_page']).write_text(page, encoding='utf-8')
        if entry.get('english_presentation'):
            try:
                from .build_english_slides import build_deck
            except ImportError:
                from build_english_slides import build_deck
            build_deck(root, entry)


if __name__ == '__main__':
    build(Path(__file__).resolve().parent.parent)
