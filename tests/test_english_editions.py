from __future__ import annotations

import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.build_english import PresentationParser, read_english, slide_evidence, validate_sources
from scripts.build_site import load_discussions

ROOT = Path(__file__).resolve().parent.parent


class EnglishEditionTests(unittest.TestCase):
    def test_all_discussions_have_matching_english_editions(self):
        entries = json.loads((ROOT / 'data/presentation-sources.json').read_text())['entries']
        self.assertEqual({item.directory for item in load_discussions(ROOT)}, {entry['directory'] for entry in entries})
        self.assertEqual([], validate_sources(ROOT))
        for entry in entries:
            folder = ROOT / 'discussions' / entry['directory']
            with self.subTest(discussion=entry['directory']):
                sections = read_english(folder / entry['english_source'], entry['slide_count'])
                rendered = (folder / entry['english_page']).read_text()
                self.assertEqual(len(sections), rendered.count('class="reading-slide"'))
                self.assertIn('href="presentation.html"', rendered)
                self.assertIn('href="presentation-en.html"', (folder / 'index.html').read_text())

    def test_stage_deck_counts_only_direct_sections(self):
        parser = PresentationParser()
        parser.feed('<div id="stage"><section id="one"><section>Detail</section></section>'
                    '<section id="two"></section></div><section>Notes</section>')
        self.assertEqual(['one', 'two'], [slide.attrs['id'] for slide in parser.slides()])

    def test_missing_or_untranslated_sections_are_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / 'english.md'
            source.write_text('## 1. First\n\nContent.\n\n## 3. Third\n\nContent.\n')
            with self.assertRaisesRegex(ValueError, 'all 3'):
                read_english(source, 3)
            source.write_text('## 1. First\n\n未翻译\n')
            with self.assertRaisesRegex(ValueError, 'untranslated'):
                read_english(source, 1)

    def test_original_mutation_is_detected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / 'data').mkdir()
            folder = root / 'discussions' / 'example'
            folder.mkdir(parents=True)
            original = '<section class="slide">Original</section>'
            (folder / 'presentation.html').write_text(original)
            (folder / 'presentation-en.md').write_text('## 1. First\n\nTranslated content.\n')
            (folder / 'presentation-en.html').write_text('<html lang="en"></html>')
            entry = dict(directory='example', original='presentation.html', original_sha256=hashlib.sha256(original.encode()).hexdigest(), slide_count=1, english_source='presentation-en.md', english_page='presentation-en.html')
            (root / 'data/presentation-sources.json').write_text(json.dumps({'entries': [entry]}))
            self.assertEqual([], validate_sources(root))
            (folder / 'presentation.html').write_text(original.replace('Original', 'Altered'))
            self.assertTrue(any('original hash differs' in error for error in validate_sources(root)))

    def test_equations_and_media_survive_conversion(self):
        parser = PresentationParser()
        parser.feed('<section class="slide"><div class="formula"><span class="katex">x = y</span><svg viewBox="0 0 1 1"><path d="M0 0"></path></svg></div><img src="assets/figure.png"><video poster="assets/poster.jpg"><source src="assets/clip.mp4" type="video/mp4"></video></section>')
        evidence = slide_evidence(parser.slides()[0], 1)
        self.assertIn('x = y', evidence)
        self.assertEqual(1, evidence.count('<svg'))
        for asset in ('figure.png', 'clip.mp4', 'poster.jpg'):
            self.assertIn('assets/' + asset, evidence)


if __name__ == '__main__':
    unittest.main()
