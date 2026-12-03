import base64
from datetime import timedelta
from io import BytesIO
import json
import sqlite3
import unittest
from urllib.error import HTTPError

from collector import initialize, poll, publish
from test_edition import now, story


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        initialize(self.db)

    def observe(self, title, path, minute):
        def fetch(request, timeout):
            body = f"<rss><channel><item><title>{title}</title><link>https://www.bbc.com/news/{path}</link></item></channel></rss>"
            response = BytesIO(body.encode())
            response.headers = {"ETag": '"test"'}
            return response
        poll(self.db, now+timedelta(minutes=minute), fetch)

    def test_unchanged_and_returning_lead(self):
        self.observe("Alpha", "a", 0)
        self.observe("Alpha", "a?tracking=1", 5)
        def unchanged(request, timeout):
            self.assertEqual(request.get_header("If-none-match"), '"test"')
            raise HTTPError(request.full_url, 304, "", {}, None)
        poll(self.db, now+timedelta(minutes=10), unchanged)
        self.observe("Beta", "b", 15)
        self.observe("Alpha revised", "a", 20)
        self.assertEqual(self.db.execute("SELECT count(*) FROM observations").fetchone()[0], 3)
        state = {"sha": "first", "content": base64.b64encode(json.dumps([story()]).encode()).decode()}
        writes = []
        def upload(token, update=None):
            if update is None:
                return state
            writes.append(update)
            state.update(content=update["content"], sha="second")
            raise OSError("acknowledgement lost")
        with self.assertRaises(OSError):
            publish(self.db, "test", upload)
        self.assertEqual(self.db.execute("SELECT sum(sent) FROM observations").fetchone()[0], 0)
        publish(self.db, "test", upload)
        self.assertEqual(len(writes), 1)
        self.assertEqual(self.db.execute("SELECT sum(sent) FROM observations").fetchone()[0], 3)
        rows = json.loads(base64.b64decode(state["content"]))
        self.assertEqual([r["title"] for r in rows], ["Alpha revised","Beta","One"])

    def test_broken_feed_preserves_state(self):
        self.observe("Good", "a", 0)
        def broken(request, timeout):
            return BytesIO(b"<rss/>")
        with self.assertRaises(ValueError):
            poll(self.db, now+timedelta(minutes=5), broken)
        self.assertEqual(self.db.execute("SELECT title, checked FROM feed").fetchone(), ("Good", now.isoformat()))
