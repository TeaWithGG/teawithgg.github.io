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

    def test_testimonial_pages_use_same_deployment(self):
        urls = []
        for page in PAGES:
            text = (ROOT / page).read_text()
            match = re.search(r"const TESTIMONIALS_API\s*=\s*'([^']+)'", text)
            self.assertIsNotNone(match)
            urls.append(match.group(1))
        self.assertEqual(urls[0], urls[1])

    def test_testimonial_images_are_escaped(self):
        for page in PAGES:
            text = (ROOT / page).read_text()
            self.assertIn('escapeHTML(t.photo)', text)
            self.assertIn('escapeHTML(initial)', text)

    def test_experience_has_distinct_sections_and_disclosures(self):
        text = (ROOT / 'index.html').read_text()
        for anchor in ('experience', 'pick-films-internship', 'pitex-internship'):
            self.assertEqual(text.count('id="' + anchor + '"'), 1)
        self.assertEqual(text.count('<details class="more-photos">'), 2)
        self.assertIn('href="#experience"', text)

    def test_experience_follows_about(self):
        text = (ROOT / 'index.html').read_text()
        self.assertLess(text.index('<section id="about">'), text.index('<section id="experience"'))
        self.assertLess(text.index('<section id="experience"'), text.index('<section id="philosophy">'))

    def test_direct_work_links_open_accordions(self):
        text = (ROOT / 'index.html').read_text()
        for anchor in ('films-sec', 'journalism-sec', 'photography-sec'):
            self.assertIn('id="' + anchor + '"', text)
            self.assertIn('href="#' + anchor + '"', text)
        self.assertIn("window.addEventListener('hashchange',openLinkedWork)", text)

    def test_internships_are_present(self):
        text = (ROOT / 'index.html').read_text()
        for name in ('PICK Films', 'PITEX 2026'):
            self.assertIn(name, text)

if __name__ == '__main__':
    unittest.main()
