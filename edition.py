"""Select one world headline and render a rolling front page."""
import json
import os
import re
import unicodedata
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime, format_datetime
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

SOURCES = {
    "BBC News": ("https://feeds.bbci.co.uk/news/world/rss.xml", {"www.bbc.com", "www.bbc.co.uk"}),
    "The Guardian": ("https://www.theguardian.com/world/rss", {"www.theguardian.com"}),
    "The New York Times": ("https://rss.nytimes.com/services/xml/rss/nyt/World.xml", {"www.nytimes.com"}),
}
CENTRAL = ZoneInfo("America/Chicago")
STOP = set("the and for with from after before near into over under between amid says say said will would could about that this their they them his her has have had was were are been being who what why how when where new news live updates latest first more than year years world day days report reports officials".split())


def parse(source, data, now):
    found = []
    seen = set()
    for item in ET.fromstring(data).findall("./channel/item"):
        title = (item.findtext("title") or "").strip()
        link = (item.findtext("link") or "").strip()
        try:
            date = parsedate_to_datetime(item.findtext("pubDate", ""))
            url = urlsplit(link)
            if not timedelta(0) <= now-date <= timedelta(hours=24):
                continue
        except (ValueError, TypeError, OverflowError):
            continue
        if not title or url.scheme != "https" or url.netloc not in SOURCES[source][1]:
            continue
        if url.path in seen:
            continue
        seen.add(url.path)
        found.append(dict(source=source, title=title, link=link,
                          rank=len(found)+1, published=date.timestamp()))
        if len(found) == 12:
            break
    return found


def words(title):
    return {w for w in re.findall(r"[^\W_]+", title.casefold())
            if len(w) >= 3 or w in ("us", "uk", "eu", "un")} - STOP


def matches(a, b):
    x, y = words(a["title"]), words(b["title"])
    shared = len(x & y)
    return shared >= 3 and 2*shared >= .42*(len(x)+len(y))


def choose(items, now):
    def candidate(a):
        votes = {a["source"]: a}
        for b in items:
            if b["source"] not in votes and matches(a,b):
                votes[b["source"]] = b
        key = (len(votes), -sum(v["rank"] for v in votes.values()),
               -a["rank"], a["published"])
        return key, a, votes

    _, lead, votes = max(map(candidate, items), key=lambda c:c[0])
    return dict(lead, time=now.isoformat(), day=now.astimezone(CENTRAL).date().isoformat(),
                votes={s:dict(rank=v["rank"],link=v["link"]) for s,v in votes.items()},
                available=list(dict.fromkeys(a["source"] for a in items)))


def collect(now):
    items = []
    for source,(url,_) in SOURCES.items():
        try:
            req = Request(url, headers={"User-Agent":"TopHeadline/1.0 RSS reader"})
            with urlopen(req, timeout=25) as response:
                batch = parse(source,response.read(3_000_000),now)
            print(source,len(batch),"eligible")
            items.extend(batch)
        except Exception as exc:
            print(source,type(exc).__name__)
    if not items:
        raise SystemExit("No fresh stories. Keeping previous edition.")
    return choose(items,now)


def evidence(e):
    n = len(e["votes"])
    if n == 1:
        return ("Only one feed supplied eligible stories." if len(e["available"]) == 1
                else "No cross-feed match. The newest first-ranked headline won.")
    return f"{n} of {len(e['available'])} available feeds carried similar headlines."


def record(history, lead):
    def identity(row):
        text = unicodedata.normalize("NFKC", row["title"]).casefold()
        return " ".join(text.split())
    if history and identity(history[0]) == identity(lead):
        return False
    history.insert(0, dict(lead, guid="top-headline:"+lead["time"]))
    return True


def render(history, base, out, preview=False, checked=None):
    out.mkdir(exist_ok=True)
    e = history[0]
    def anchor(row,label=None):
        return f'<a href="{escape(row["link"])}">{escape(label or row["title"])}</a>'
    ranks = " · ".join(anchor(v,f'{s} #{v["rank"]}') for s,v in e["votes"].items())
    missing = ", ".join(s for s in SOURCES if s not in e["available"])
    stamp = datetime.fromisoformat(e["time"]).astimezone(CENTRAL)
    checked = (checked or stamp).astimezone(CENTRAL)
    volume = (checked.date()-datetime.fromisoformat(history[-1]["day"]).date()).days+1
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
        instant=stamp.isoformat(timespec="seconds"), matched=len(e["votes"]), available=len(e["available"]),
        absent=escape(missing), script=Path("interface.js").read_text(),
        number=f"{volume:04}",headline=anchor(e), source=anchor(e,e["source"]+" ↗"),
        evidence=evidence(e),ranks=ranks,time=stamp.strftime("%b %d, %Y · %H:%M %Z"),
        missing=f"No eligible items from {missing}." if missing else "",
        archive="".join(archive) if archive else "<p data-i=first>Earlier headlines will appear here when the lead changes.</p>",
        label="Fictional preview" if preview else "World edition")
    (out/"index.html").write_text(page)
    root = ET.Element("rss",version="2.0")
    channel = ET.SubElement(root,"channel")
    def field(parent,name,value,**attrs):
        ET.SubElement(parent,name,attrs).text=value
    field(channel,"title","The Top Headline")
    field(channel,"description","World news, updated when the leading headline changes.")
    field(channel,"link",base)
    field(channel,"language","en")
    field(channel,"ttl","30")
    ET.register_namespace("atom","http://www.w3.org/2005/Atom")
    ET.SubElement(channel,"{http://www.w3.org/2005/Atom}link",href=base+"feed.xml",rel="self",type="application/rss+xml")
    for row in history[:90]:
        item = ET.SubElement(channel,"item")
        field(item,"title",row["title"])
        field(item,"source",row["source"],url=SOURCES[row["source"]][0])
        field(item,"link",row["link"])
        field(item,"description",row["source"]+" · "+row["day"]+". "+evidence(row))
        field(item,"guid",row.get("guid","top-headline:"+row["day"]),isPermaLink="false")
        field(item,"pubDate",format_datetime(datetime.fromisoformat(row["time"])))
    ET.ElementTree(root).write(out/"feed.xml",encoding="utf-8",xml_declaration=True)


def main():
    now = datetime.now(timezone.utc)
    path = Path("editions.json")
    history = json.loads(path.read_text()) if path.exists() else []
    changed = record(history,collect(now))
    render(history,os.environ["BASE_URL"].rstrip("/")+"/",Path("_site"),checked=now)
    if changed:
        path.write_text(json.dumps(history,indent=2,ensure_ascii=False)+"\n")


if __name__ == "__main__":
    main()
