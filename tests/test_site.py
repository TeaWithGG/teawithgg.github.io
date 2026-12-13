"""Dependency-free checks for the static portfolio."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
PAGES = ('index.html', 'testimonials.html')

class Assets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []
    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ('src', 'href') and value and not value.startswith(('https:', 'http:', 'mailto:', '#', 'data:')):
                self.paths.append(unquote(urlsplit(value).path))

class SiteTests(unittest.TestCase):
    def test_local_assets_exist(self):
        for page in PAGES:
            parser = Assets()
            parser.feed((ROOT / page).read_text())
            for path in parser.paths:
                with self.subTest(page=page, path=path):
                    self.assertTrue((ROOT / path).is_file())

    def test_inline_javascript_parses(self):
        for page in PAGES:
            text = (ROOT / page).read_text()
            for script in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>', text, re.S):
                with self.subTest(page=page):
                    result = subprocess.run(['node', '--check'], input=script, text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr)

    def test_testimonial_images_are_escaped(self):
        for page in PAGES:
            text = (ROOT / page).read_text()
            self.assertIn('escapeHTML(t.photo)', text)
            self.assertIn('escapeHTML(initial)', text)

    def test_internships_are_present(self):
        text = (ROOT / 'index.html').read_text()
        for name in ('PICK Films', 'PITEX 2026'):
            self.assertIn(name, text)

if __name__ == '__main__':
    unittest.main()
