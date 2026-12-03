"""Select one world headline and render a rolling front page."""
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
            changed = (row["title"], row["link"]) != (lead["title"], lead["link"])
            row.update(title=lead["title"], link=lead["link"])
            return changed
        history.pop(index)
        history.insert(0, dict(lead, first_day=row.get("first_day", row["day"]),
                               guid=row.get("guid", "top-headline:"+row["day"])))
        return True
    history.insert(0, dict(lead, guid="top-headline:"+lead["time"]))
    return True


def render(history, base, out, preview=False, checked=None):
    out.mkdir(exist_ok=True)
    e = history[0]
    def anchor(row,label=None):
        return f'<a href="{escape(row["link"])}">{escape(label or row["title"])}</a>'
    stamp = datetime.fromisoformat(e["time"]).astimezone(CENTRAL)
    checked = (checked or stamp).astimezone(CENTRAL)
    volume = (checked.date()-datetime.fromisoformat(min(r.get("first_day", r["day"]) for r in history)).date()).days+1
    archive = []
    last = None
    for row in history[1:]:
        when = datetime.fromisoformat(row["time"]).astimezone(CENTRAL)
        if when.date() != last:
            if last:
                archive.append("</ol>")
            last = when.date()
            archive.append(f'<h3><time datetime="{last}">{when:%B %d, %Y}</time></h3><ol role="list">')
        archive.append(f'<li><small><time datetime="{when.isoformat(timespec="seconds")}">{when:%H:%M %Z}</time> · <bdi lang="en">{escape(row["source"])}</bdi></small><div lang="en" dir="ltr">{anchor(row)}</div></li>')
    if archive:
        archive.append("</ol>")
    page = Path("paper.html").read_text().format(
        day=checked.strftime("%A, %B %d, %Y").replace(" 0"," "),
        checked=checked.isoformat(timespec="seconds"), clock=checked.strftime("%H:%M %Z"),
        instant=stamp.isoformat(timespec="seconds"),
        script=Path("interface.js").read_text(),
        number=f"{volume:04}",headline=anchor(e), source=anchor(e,e["source"]+" ↗"),
        time=stamp.strftime("%b %d, %Y · %H:%M %Z"),
        archive="".join(archive) if archive else "<p data-i=first>Earlier headlines will appear here when the lead changes.</p>",
        label="Fictional preview" if preview else "World edition")
    (out/"index.html").write_text(page)
    root = ET.Element("rss",version="2.0")
    channel = ET.SubElement(root,"channel")
    def field(parent,name,value,**attrs):
        ET.SubElement(parent,name,attrs).text=value
    field(channel,"title","The Top Headline")
    field(channel,"description","The first article in the BBC News World feed.")
    field(channel,"link",base)
    field(channel,"language","en")
    field(channel,"ttl","30")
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


def update_readme(lead, path=Path("README.md")):
    start = "<!-- headline:start -->"
    end = "<!-- headline:end -->"
    original = path.read_text(encoding="utf-8")
    before, marker, rest = original.partition(start)
    _, closing, after = rest.partition(end)
    if not (marker and closing):
        raise ValueError("README headline markers missing")
    article_path(lead["link"])
    link = f'<a href="{escape(lead["link"])}">{escape(lead["title"])}</a>'
    updated = f"{before}{start}\n\n{link} · BBC News\n\n{end}{after}"
    if updated != original:
        path.write_text(updated, encoding="utf-8")


def main():
    now = datetime.now(timezone.utc)
    path = Path("editions.json")
    history = json.loads(path.read_text()) if path.exists() else []
    if history and history[0].get("observed_at"):
        now = datetime.fromisoformat(history[0]["observed_at"])
        changed = False
    else:
        changed = record(history,collect(now))
    update_readme(history[0])
    render(history,os.environ["BASE_URL"].rstrip("/")+"/",Path("_site"),checked=now)
    if changed:
        path.write_text(json.dumps(history,indent=2,ensure_ascii=False)+"\n")


if __name__ == "__main__":
    main()
