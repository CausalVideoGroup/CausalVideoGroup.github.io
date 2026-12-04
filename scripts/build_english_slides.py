"""Localize original slide decks without replacing their layout or runtime."""
from __future__ import annotations

import hashlib
import html
import json
import re
import unicodedata
from pathlib import Path
from html.parser import HTMLParser


def apply_text_patches(source: bytes, patches: list[dict]) -> bytes:
    """Apply reviewed UTF-8 text ranges, rejecting stale or overlapping edits."""
    previous = 0
    output = []
    for patch in patches:
        start, end = patch['start'], patch['end']
        if not previous <= start <= end <= len(source):
            raise ValueError('English text patches overlap or exceed the source')
        if source[start:end] != patch['source'].encode('utf-8'):
            raise ValueError('English text patch no longer matches the original')
        output.extend((source[previous:start], patch['english'].encode('utf-8')))
        previous = end
    output.append(source[previous:])
    return b''.join(output)


def build_deck(root: Path, entry: dict) -> None:
    folder = root / 'discussions' / entry['directory']
    translations = json.loads((folder / entry['english_translations']).read_text(encoding='utf-8'))
    resources = {item['source']: item['output'] for item in translations['sources'] if item['source'] != 'presentation.html'}
    for item in translations['sources']:
        original = (folder / item['source']).read_bytes()
        if hashlib.sha256(original).hexdigest() != item['sha256']:
            raise ValueError(f"{folder / item['source']}: English presentation source has changed")
        translated = apply_text_patches(original, item['patches']).decode('utf-8')
        for source, output in resources.items():
            translated = translated.replace(source, output)
        if item['output'].endswith('.svg'):
            translated = fit_svg_labels(original.decode('utf-8'), translated)
        if item['output'] == entry['english_presentation']:
            labels = json.dumps(translations['runtime_labels'], ensure_ascii=False).replace('</', '<\\/')
            tools = (
                f'<script type="application/json" id="english-runtime-labels">{labels}</script>\n'
                '<script src="../../scripts/english-deck-runtime.js" defer></script>\n'
            )
            class DocumentTags(HTMLParser):
                def __init__(self, text):
                    super().__init__()
                    self.lines = [0] + [index + 1 for index, char in enumerate(text) if char == '\n']
                    self.positions = {}
                    self.feed(text)

                def handle_endtag(self, tag):
                    if tag in {'head', 'body'}:
                        line, column = self.getpos()
                        self.positions[tag] = self.lines[line - 1] + column

            tags = DocumentTags(translated)
            additions = [(tags.positions['head'], '<link rel="stylesheet" href="../../styles/english-presentation.css">\n'),
                         (tags.positions['body'], tools)]
            for position, content in sorted(additions, reverse=True):
                translated = translated[:position] + content + translated[position:]
        target = folder / item['output']
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(translated, encoding='utf-8')


def fit_svg_labels(original: str, english: str) -> str:
    """Keep longer English labels inside the existing diagram boxes."""
    attrs = lambda value: dict(re.findall(r'([\w-]+)="([^"]*)"', value))
    rectangles = []
    for match in re.finditer(r'<rect\b([^>]*)>', original):
        a = attrs(match[1])
        try:
            rectangles.append(tuple(float(a.get(key, '0')) for key in ('x', 'y', 'width', 'height')))
        except ValueError:
            continue
    pattern = re.compile(r'<text\b([^>]*)>([^<]*)</text>')
    sources = list(pattern.finditer(original))
    targets = list(pattern.finditer(english))
    for source, target in reversed(list(zip(sources, targets))):
        if not re.search(r'[\u3400-\u9fff]', source[2]):
            continue
        a = attrs(source[1])
        try:
            x, y, font = float(a.get('x', '0')), float(a.get('y', '0')), float(a.get('font-size', '20'))
        except ValueError:
            continue
        boxes = [(w * h, left, left + w) for left, top, w, h in rectangles if left <= x <= left + w and top <= y <= top + h]
        if not boxes:
            continue
        _, left, right = min(boxes)
        anchor = a.get('text-anchor', 'start')
        available = (2 * min(x - left, right - x) if anchor == 'middle' else x - left if anchor == 'end' else right - x) - 16
        approximate = sum(1 if unicodedata.east_asian_width(c) in {'W', 'F'} else .52 for c in html.unescape(target[2])) * font
        if available > 30 and approximate > available:
            replacement = target[0].replace('>', f' textLength="{available:.1f}" lengthAdjust="spacingAndGlyphs">', 1)
            english = english[:target.start()] + replacement + english[target.end():]
    return english


def validate_deck(root: Path, entry: dict) -> list[str]:
    try:
        from .build_english import PresentationParser
    except ImportError:
        from build_english import PresentationParser
    folder = root / 'discussions' / entry['directory']
    errors = []
    path = folder / entry['english_presentation']
    if not path.is_file():
        return [f'{path}: missing English slide presentation']
    original, english = PresentationParser(), PresentationParser()
    original.feed((folder / entry['original']).read_text(encoding='utf-8'))
    english.feed(path.read_text(encoding='utf-8'))
    if len(english.slides()) != len(original.slides()):
        errors.append(f'{path}: English slides differ in count from the original')
    def structure(parser):
        return [(node.tag, node.attrs.get('id')) for node in parser.root.walk()
                if node.tag not in {'root', 'script', 'link'}]
    if structure(original) != structure(english):
        errors.append(f'{path}: original slide structure or interaction IDs were changed')
    def media(parser):
        return [(node.tag, node.attrs.get('src'), node.attrs.get('poster'), node.attrs.get('href'))
                for node in parser.root.walk() if node.tag in {'img', 'video', 'source', 'image'}]
    originals = json.loads((folder / entry['english_translations']).read_text(encoding='utf-8'))
    reverse_resources = {item['output']: item['source'] for item in originals['sources']}
    english_media = [tuple(reverse_resources.get(value, value) for value in values) for values in media(english)]
    if media(original) != english_media:
        errors.append(f'{path}: original figures or videos were changed')
    return errors
