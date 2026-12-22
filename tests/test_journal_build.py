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

    def test_learning_paths_and_editorial_metadata(self):
        home = Document(SITE / "index.html")
        links = [attrs.get("href", "") for tag, attrs in home.tags if tag == "a"]
        for topic in ("german", "kiswahili", "exam"):
            self.assertGreaterEqual(links.count(f"/blogs/?topic={topic}"), 2)
        cards = [attrs for _, attrs in home.with_attr("data-article-card")]
        updates = [a for a in cards if "falowen now offers swahili" in a.get("data-metadata", "")]
        self.assertEqual([(a["data-language"], a["data-topic"]) for a in updates], [("kiswahili", "general")])
        tense = [a for a in cards if "german a2: perfekt vs praeteritum made simple" in a.get("data-metadata", "")]
        self.assertEqual([a["data-topic"] for a in tense], ["grammar"])
        examples = [a for a in cards if "mit, bei and zu explained with examples" in a.get("data-metadata", "")]
        self.assertEqual([a["data-topic"] for a in examples], ["grammar"])
        post = Document(SITE / "german-a2-perfekt-vs-praeteritum-made-simple/index.html")
        hero = post.with_class("post-img")
        self.assertEqual(len(hero), 1)
        self.assertIn("44-past-tense.svg", hero[0][1]["src"])
        self.assertNotIn("41-adjective-endings.svg", hero[0][1]["src"])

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
