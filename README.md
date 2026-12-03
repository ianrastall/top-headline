# The Top Headline

[Front page](https://ianrastall.github.io/top-headline/) · [RSS](https://ianrastall.github.io/top-headline/feed.xml)

A rolling world headline with a daily volume numbered by Chicago date. Earlier leads appear newest first, grouped by date. RSS includes up to 90 articles with their original English BBC headlines. The dark interface offers a light theme and six languages.

## Selection

Each check takes the first item in the [BBC News World RSS feed](https://feeds.bbci.co.uk/news/world/rss.xml) in publisher order. A title revision updates the existing article. Tracking parameters, fragments and the BBC’s UK and international domains identify the same article by its URL path. If an older article leads again, it moves to the top with its original RSS identifier. If the feed or its first item is unusable, the last published edition stays online.

## Publishing

Select GitHub Actions in Settings → Pages. Rolling edition checks on main pushes, manual dispatch and at 16 and 46 minutes past each hour. GitHub can delay or skip scheduled runs. Each successful check refreshes the page timestamp. Reload to see the latest check.

For a local build use Python 3.11+ with timezone data.

```sh
python3 -m unittest
BASE_URL=http://localhost:8000 python3 edition.py
python3 -m http.server 8000 --directory _site
```
