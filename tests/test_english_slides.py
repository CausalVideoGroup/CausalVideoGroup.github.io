from __future__ import annotations

import json
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.build_english_slides import apply_text_patches, validate_deck

ROOT = Path(__file__).resolve().parent.parent


class EnglishSlideTests(unittest.TestCase):
    def test_localized_vector_diagrams_preserve_shapes_and_positions(self):
        manifest = json.loads((ROOT / 'data/presentation-sources.json').read_text())
        ignored = {'aria-label', 'title', 'lang', 'textLength', 'lengthAdjust'}
        for entry in manifest['entries']:
            folder = ROOT / 'discussions' / entry['directory']
            data = json.loads((folder / entry['english_translations']).read_text())
            for source in data['sources']:
                if not source['source'].endswith('.svg'):
                    continue
                with self.subTest(diagram=source['source']):
                    def shapes(path):
                        return [(node.tag, {k: v for k, v in node.attrib.items() if k not in ignored})
                                for node in ET.parse(path).getroot().iter()]
                    self.assertEqual(shapes(folder / source['source']), shapes(folder / source['output']))

    def test_every_english_deck_preserves_original_structure_and_media(self):
        manifest = json.loads((ROOT / 'data/presentation-sources.json').read_text())
        for entry in manifest['entries']:
            with self.subTest(discussion=entry['directory']):
                self.assertEqual([], validate_deck(ROOT, entry))
                folder = ROOT / 'discussions' / entry['directory']
                page = (folder / entry['english_presentation']).read_text()
                self.assertIn('lang="en"', page)
                self.assertNotIn('class="reading-edition"', page)
                self.assertTrue((folder / entry['english_page']).is_file())

    def test_translation_rejects_stale_or_overlapping_source_ranges(self):
        original = 'before 中文 after'.encode()
        patch = dict(start=7, end=13, source='中文', english='English')
        self.assertEqual(b'before English after', apply_text_patches(original, [patch]))
        with self.assertRaisesRegex(ValueError, 'no longer matches'):
            apply_text_patches(original, [dict(patch, source='changed')])
        with self.assertRaisesRegex(ValueError, 'overlap'):
            apply_text_patches(original, [patch, patch])


if __name__ == '__main__':
    unittest.main()
