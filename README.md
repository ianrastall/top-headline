# The Top Headline

[Front page](https://ianrastall.github.io/top-headline/) · [RSS](https://ianrastall.github.io/top-headline/feed.xml)

A rolling world headline with a daily volume numbered by Chicago date. Earlier leads appear newest first, grouped by date. RSS includes the latest 90 changes. Publishers retain their original English headlines. The dark interface offers a light theme and six languages.

## Selection

BBC News, The Guardian and The New York Times each supply up to 12 eligible items from their world RSS feed, in feed order. Items must have an approved HTTPS article URL and a timestamp within 24 hours. Duplicate paths count once.

Each candidate counts its own feed and the first direct match from each other feed. A match requires three shared distinct words and a Dice similarity of at least 0.42 after removing common words. Ties go to the lowest total rank, best candidate rank, newest article, then configured source order. Similar wording is an imperfect proxy for shared coverage. Feed position may reflect publication time.

## Publishing

Select GitHub Actions in Settings → Pages. Rolling edition checks on main pushes, manual dispatch and at 16 and 46 minutes past each hour. GitHub can delay or skip scheduled runs. Each successful check refreshes the page timestamp. Only a change of headline text (ignoring case, whitespace and Unicode compatibility variants) creates an archive commit and RSS entry. A returning lead gets a new entry. If no items qualify, the previous page remains live. Reload to see the latest check.

For a local build use Python 3.11+ with timezone data.

```sh
python3 -m unittest
BASE_URL=http://localhost:8000 python3 edition.py
python3 -m http.server 8000 --directory _site
```
