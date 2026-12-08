"""Publish the first BBC World headline to the repository and RSS."""
import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import format_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

BBC_FEED = "https://feeds.bbci.co.uk/news/world/rss.xml"
BBC_HOSTS = {"bbc.com", "www.bbc.com", "bbc.co.uk", "www.bbc.co.uk"}
CENTRAL = ZoneInfo("America/Chicago")


def article_path(link):
    url = urlsplit(link)
    if url.scheme != "https" or url.netloc not in BBC_HOSTS or not url.path.strip("/"):
        raise ValueError("The first BBC feed item has an invalid article URL")
    return url.path.rstrip("/")


def first_item(data, now):
    item = ET.fromstring(data).find("./channel/item")
    if item is None:
        raise ValueError("BBC World News feed is empty")
    title = (item.findtext("title") or "").strip()
    if not title:
        raise ValueError("The first BBC feed item has no headline")
    link = (item.findtext("link") or "").strip()
    article_path(link)
    return dict(source="BBC News", title=title, link=link, time=now.isoformat(),
                day=now.astimezone(CENTRAL).date().isoformat())


def collect(now):
    req = Request(BBC_FEED, headers={"User-Agent": "TopHeadline/1.0 RSS reader"})
    with urlopen(req, timeout=25) as response:
        return first_item(response.read(3_000_000), now)


def record(history, lead):
    key = article_path(lead["link"])
    for index, row in enumerate(history):
        if article_path(row["link"]) != key:
            continue
        if index == 0:
            if row["title"] == lead["title"]:
                return False
            row.update(title=lead["title"], link=lead["link"])
            return True
        history.pop(index)
        history.insert(0, dict(lead, first_day=row.get("first_day", row["day"]),
                               guid=row.get("guid", "top-headline:"+row["day"])))
        return True
    history.insert(0, dict(lead, guid="top-headline:"+lead["time"]))
    return True


def render(history, base, out, repo_url):
    out.mkdir(exist_ok=True)
    destination = escape(repo_url, quote=True)
    redirect = (f'<!doctype html><html lang="en"><meta charset="utf-8">'
                f'<meta http-equiv="refresh" content="0; url={destination}">'
                f'<title>The Top Headline</title><a href="{destination}">The Top Headline on GitHub</a></html>\n')
    (out/"index.html").write_text(redirect, encoding="utf-8")
    root = ET.Element("rss",version="2.0")
    channel = ET.SubElement(root,"channel")
    def field(parent,name,value,**attrs):
        ET.SubElement(parent,name,attrs).text=value
    field(channel,"title","The Top Headline")
    field(channel,"description","The first article in the BBC News World feed.")
    field(channel,"link",repo_url)
    field(channel,"language","en")
    field(channel,"ttl","60")
    ET.register_namespace("atom","http://www.w3.org/2005/Atom")
    ET.SubElement(channel,"{http://www.w3.org/2005/Atom}link",href=base+"feed.xml",rel="self",type="application/rss+xml")
    for row in history[:90]:
        item = ET.SubElement(channel,"item")
        field(item,"title",row["title"])
        field(item,"source",row["source"],url=BBC_FEED)
        field(item,"link",row["link"])
        field(item,"description",row["source"]+" · "+row["day"])
        field(item,"guid",row.get("guid","top-headline:"+row["day"]),isPermaLink="false")
        field(item,"pubDate",format_datetime(datetime.fromisoformat(row["time"])))
    ET.ElementTree(root).write(out/"feed.xml",encoding="utf-8",xml_declaration=True)


def article_link(row):
    article_path(row["link"])
    return f'<a href="{escape(row["link"])}">{escape(row["title"])}</a>'


def update_readme(history, base, path=Path("README.md")):
    start = "<!-- headline:start -->"
    end = "<!-- headline:end -->"
    original = path.read_text(encoding="utf-8")
    before, marker, rest = original.partition(start)
    _, closing, after = rest.partition(end)
    if not (marker and closing):
        raise ValueError("README headline markers missing")
    lines = ["BBC World — "+article_link(history[0]), "",
             f"[Subscribe via RSS]({base}feed.xml) · [Full archive](editions.json)"]
    if len(history) > 1:
        lines.extend(["", "## Earlier headlines", ""])
        for row in history[1:11]:
            stamp = datetime.fromisoformat(row["time"]).astimezone(CENTRAL)
            lines.append(f'- {stamp:%b %d, %Y · %H:%M %Z} — {article_link(row)}')
    block = "\n".join(lines)
    updated = f"{before}{start}\n\n{block}\n\n{end}{after}"
    if updated != original:
        path.write_text(updated, encoding="utf-8")


def main():
    now = datetime.now(timezone.utc)
    path = Path("editions.json")
    history = json.loads(path.read_text()) if path.exists() else []
    changed = record(history, collect(now))
    base = os.environ["BASE_URL"].rstrip("/")+"/"
    repository = os.environ.get("GITHUB_REPOSITORY", "ianrastall/top-headline")
    update_readme(history, base)
    render(history, base, Path("_site"), "https://github.com/"+repository)
    if changed:
        path.write_text(json.dumps(history,indent=2,ensure_ascii=False)+"\n")


if __name__ == "__main__":
    main()
