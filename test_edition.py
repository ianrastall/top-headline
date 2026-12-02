import unittest
from tempfile import TemporaryDirectory
from edition import *

now = datetime(2026,12,2,15,tzinfo=timezone.utc)
a,b,c = SOURCES
def story(source,title,rank=1,age=0):
    return dict(title=title,link="https://example.org/?a=1&b=2",
                source=source,rank=rank,published=now.timestamp()-age)

class Tests(unittest.TestCase):
    def test_votes(self):
        title="Island nations agree on ocean treaty"
        items=[story(a,"Unrelated story"),story(a,title,2),story(a,title,3),
               story(b,"Ocean treaty agreed by island nations")]
        lead=choose(items,now)
        self.assertEqual(lead["source"],b)
        self.assertEqual(lead["votes"][a]["rank"],2)
        self.assertEqual(len(lead["votes"]),2)

    def test_fallback(self):
        self.assertEqual(choose([story(a,"A",1,30),story(b,"B",1,10),
                                 story(b,"C",2)],now)["title"],"B")

    def test_filter(self):
        def item(link,age):
            return f"<item><title>Test</title><link>{link}</link><pubDate>{format_datetime(now-timedelta(hours=age))}</pubDate></item>"
        url="https://www.bbc.com/news/test"
        data=item(url,26)+item("javascript:alert(1)",1)+item(url,0)*2
        self.assertEqual(len(parse(a,"<rss><channel>"+data+"</channel></rss>",now)),1)

    def test_render(self):
        lead=choose([story(a,"A & B <script>")],now)
        with TemporaryDirectory() as tmp:
            out=Path(tmp)
            render([lead],"https://example.org/",out)
            self.assertIn("A &amp; B &lt;script&gt;",(out/"index.html").read_text())
            self.assertEqual(ET.parse(out/"feed.xml").findtext(".//item/title"),lead["title"])

    def test_changes(self):
        original = choose([story(a,"One")],now)
        history = [original]
        self.assertFalse(record(history,choose([story(b," ONE ")],now+timedelta(days=1))))
        for i,title in enumerate(["Two","One"],1):
            self.assertTrue(record(history,choose([story(a,title)], now+timedelta(minutes=i*30))))
        with TemporaryDirectory() as tmp:
            out=Path(tmp)
            render(history,"https://example.org/",out,checked=now+timedelta(days=1))
            page=(out/"index.html").read_text()
            self.assertIn("Vol. 0002",page)
            self.assertEqual(page.count("<li>"),2)
            ids=[g.text for g in ET.parse(out/"feed.xml").findall(".//guid")]
            self.assertEqual(ids[-1],"top-headline:2026-12-02")
            self.assertEqual(len(set(ids)),3)
