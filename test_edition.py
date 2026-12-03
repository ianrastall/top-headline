import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

from edition import first_item, record, render, update_readme

now = datetime(2026, 12, 2, 15, tzinfo=timezone.utc)


def story(title="One", path="/news/one", when=now):
    return dict(title=title, source="BBC News", link="https://www.bbc.com"+path,
                day=when.date().isoformat(), time=when.isoformat())


class Tests(unittest.TestCase):
    def test_first_in_publisher_order(self):
        data = """<rss><channel><item><title>First</title><link>https://www.bbc.com/news/one</link>
          <pubDate>Mon, 30 Nov 2026 09:00:00 GMT</pubDate></item>
          <item><title>Newer</title><link>https://www.bbc.com/news/two</link>
          <pubDate>Wed, 02 Dec 2026 14:00:00 GMT</pubDate></item></channel></rss>"""
        self.assertEqual(first_item(data, now)["title"], "First")

    def test_unusable_lead(self):
        for xml in ("<rss/>", "<rss><channel><item><title>A</title><link>https://example.org/a</link></item></channel></rss>"):
            with self.assertRaises(ValueError):
                first_item(xml, now)

    def test_article_edits_and_return(self):
        history = [story()]
        edited = dict(story("Updated"), link="https://www.bbc.co.uk/news/one?at_medium=RSS#top")
        equivalent = dict(history[0], link="https://www.bbc.co.uk/news/one?tracking=1")
        self.assertFalse(record(history, equivalent))
        self.assertEqual(history[0]["link"], story()["link"])
        self.assertTrue(record(history, edited))
        self.assertFalse(record(history, edited))
        self.assertEqual(len(history), 1)
        self.assertTrue(record(history, story("Updated", "/news/two", now+timedelta(minutes=30))))
        self.assertTrue(record(history, dict(edited, time=(now+timedelta(hours=1)).isoformat())))
        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["guid"], "top-headline:2026-12-02")

    def test_render(self):
        lead = story("A & B <script>")
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            render([lead], "https://example.org/", out, "https://github.com/example/test")
            self.assertIn("url=https://github.com/example/test", (out/"index.html").read_text())
            readme = out/"README.md"
            readme.write_text("# The Top Headline\n\n<!-- headline:start --><!-- headline:end -->")
            update_readme([lead, story("Earlier", "/news/earlier")], "https://example.org/", readme)
            text = readme.read_text()
            self.assertIn("A &amp; B &lt;script&gt;", text)
            self.assertLess(text.index("BBC World —"), text.index("## Earlier headlines"))
            self.assertIn("https://example.org/feed.xml", text)
            self.assertEqual(ET.parse(out/"feed.xml").findtext(".//item/title"), lead["title"])
