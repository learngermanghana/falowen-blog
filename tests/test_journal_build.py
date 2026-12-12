"""Smoke-test generated journal pages without third-party Python dependencies."""
import json
from pathlib import Path
from html.parser import HTMLParser
import unittest

SITE = Path("_site")

class Document(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def with_attr(self, key):
        return [(tag, a) for tag, a in self.tags if key in a]

    def with_class(self, name):
        return [(tag, a) for tag, a in self.tags if name in a.get("class", "").split()]

class JournalBuild(unittest.TestCase):
    def test_home_and_library(self):
        index = json.loads((SITE / "search.json").read_text(encoding="utf-8"))
        for path in ["index.html", "blogs/index.html"]:
            doc = Document(SITE / path)
            self.assertEqual(len(doc.with_attr("data-article-card")), len(index))
            self.assertGreater(len(index), 0)
            self.assertEqual(len(doc.with_attr("data-journal-filter")), 8)
            self.assertTrue(doc.with_class("journal-site"))
            self.assertTrue(doc.with_class("journal-library-page"))
            self.assertTrue(doc.with_class("journal-brand"))
        home = Document(SITE / "index.html")
        self.assertEqual(len(home.with_class("journal-feature")), 1)
        self.assertTrue(home.with_class("journal-feature")[0][1]["href"].endswith("/german-sentence-structure-verb-second/"))

    def test_feature_article(self):
        doc = Document(SITE / "german-sentence-structure-verb-second/index.html")
        self.assertTrue(doc.with_class("journal-post-page"))
        self.assertTrue(doc.with_class("journal-reading"))
        self.assertEqual(len(doc.with_class("article-toc")), 1)
        self.assertTrue(doc.with_class("journal-exercise"))
        self.assertTrue(any(t == "details" for t, a in doc.tags))
        self.assertTrue(any(t == "link" and a.get("rel") == "canonical" for t, a in doc.tags))
        self.assertTrue((SITE / "sitemap.xml").is_file())

if __name__ == "__main__":
    unittest.main()
