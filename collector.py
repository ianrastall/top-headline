"""Poll BBC World, journal changes locally, and optionally publish them to GitHub."""
import argparse
import base64
import json
import os
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from edition import BBC_FEED, article_path, first_item, record

API = "https://api.github.com/repos/ianrastall/top-headline/contents/editions.json"


def initialize(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS feed (
            id INTEGER PRIMARY KEY CHECK(id = 1), etag TEXT, modified TEXT,
            article TEXT, title TEXT, checked TEXT
        );
        CREATE TABLE IF NOT EXISTS observations (
            id INTEGER PRIMARY KEY, payload TEXT NOT NULL, sent INTEGER DEFAULT 0
        );
    """)


def poll(db, now, open_url=urlopen):
    state = db.execute("SELECT etag, modified, article, title FROM feed").fetchone()
    headers = {"User-Agent": "TheTopHeadline/2.0 RSS reader"}
    if state:
        for name, value in zip(("If-None-Match", "If-Modified-Since"), state[:2]):
            if value:
                headers[name] = value
    try:
        response = open_url(Request(BBC_FEED, headers=headers), timeout=25)
    except HTTPError as exc:
        if exc.code != 304 or state is None:
            raise
        exc.close()
        with db:
            db.execute("UPDATE feed SET checked=? WHERE id=1", (now.isoformat(),))
        return
    with response:
        lead = first_item(response.read(3_000_000), now)
        key = article_path(lead["link"])
        with db:
            if not state or state[2:] != (key, lead["title"]):
                db.execute("INSERT INTO observations(payload) VALUES (?)", (json.dumps(lead),))
            db.execute("INSERT OR REPLACE INTO feed VALUES (1,?,?,?,?,?)",
                       (response.headers.get("ETag"), response.headers.get("Last-Modified"),
                        key, lead["title"], now.isoformat()))


def github(token, body=None):
    url = API + ("?ref=main" if body is None else "")
    req = Request(url, data=None if body is None else json.dumps(body).encode(),
                  headers={"Authorization": "Bearer "+token, "User-Agent": "TheTopHeadline/2.0",
                           "Accept": "application/vnd.github+json", "Content-Type": "application/json"})
    with urlopen(req, timeout=25) as response:
        return json.load(response)


def publish(db, token, call=github):
    rows = db.execute("SELECT id, payload FROM observations WHERE sent=0 ORDER BY id LIMIT 100").fetchall()
    if not rows:
        return
    remote = call(token)
    history = json.loads(base64.b64decode(remote["content"]))
    through = history[0].get("collector_cursor") if history else None
    latest = history[0].get("observed_at", history[0]["time"]) if history else ""
    changed = False
    for _, payload in rows:
        lead = json.loads(payload)
        if through and lead["time"] <= through:
            continue  # An earlier upload may have succeeded before its acknowledgement arrived.
        if lead["time"] < latest:
            # A collector can start offline while GitHub still samples the feed.
            # Insert older observations without replacing a more recent public lead.
            pos = next((i for i,r in enumerate(history) if r["time"] < lead["time"]), len(history))
            key = article_path(lead["link"])
            match = next((i for i,r in enumerate(history) if article_path(r["link"]) == key), None)
            if match is None:
                history.insert(pos, dict(lead, guid="top-headline:"+lead["time"]))
            elif match >= pos and match > 0:
                row = history.pop(match)
                history.insert(pos, dict(lead, first_day=row.get("first_day", row["day"]),
                                         guid=row.get("guid", "top-headline:"+row["day"])))
        else:
            record(history, lead)
            latest = lead["time"]
        through = lead["time"]
        history[0]["observed_at"] = latest
        history[0]["collector_cursor"] = through
        changed = True
    if changed:
        content = (json.dumps(history, ensure_ascii=False, indent=2)+"\n").encode()
        call(token, {"branch": "main", "sha": remote["sha"],
                     "message": "Publish observed BBC lead changes",
                     "content": base64.b64encode(content).decode()})
    with db:
        db.execute("UPDATE observations SET sent=1 WHERE id<=?", (rows[-1][0],))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path.home()/".top-headline"/"collector.sqlite3")
    parser.add_argument("--once", action="store_true", help="Perform one check and exit")
    parser.add_argument("--publish", action="store_true", help="Publish observations to the project repository")
    args = parser.parse_args()
    token = os.environ.get("HEADLINE_GITHUB_TOKEN")
    if args.publish and not token:
        parser.error("--publish requires HEADLINE_GITHUB_TOKEN")
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(args.db) as db:
        initialize(db)
        while True:
            started = time.monotonic()
            failed = False
            try:
                poll(db, datetime.now(timezone.utc))
            except Exception as exc:
                print("BBC check failed:", exc, file=sys.stderr, flush=True)
                failed = True
            if args.publish:
                try:
                    publish(db, token)
                except Exception as exc:
                    print("GitHub upload pending:", exc, file=sys.stderr, flush=True)
                    failed = True
            if args.once:
                return int(failed)
            time.sleep(max(0, 300-(time.monotonic()-started)))


if __name__ == "__main__":
    raise SystemExit(main())
