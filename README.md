# The Top Headline

[Front page](https://ianrastall.github.io/top-headline/) · [RSS](https://ianrastall.github.io/top-headline/feed.xml)

## Current headline

<!-- headline:start -->

<a href="https://www.bbc.co.uk/news/articles/cqe85n2mmkg3o?at_medium=RSS&amp;at_campaign=rss">Rubio warns Ukraine war risks spreading into other countries</a> · BBC News

<!-- headline:end -->

A rolling world headline with a daily volume numbered by Chicago date. Earlier leads appear newest first, grouped by date. RSS includes up to 90 articles with their original English BBC headlines. The dark interface offers a light theme and six languages.

## Selection

Each check takes the first item in the [BBC News World RSS feed](https://feeds.bbci.co.uk/news/world/rss.xml) in publisher order. A title revision updates the existing article. Tracking parameters, fragments and the BBC’s UK and international domains identify the same article by its URL path. If an older article leads again, it moves to the top with its original RSS identifier. If the feed or its first item is unusable, the last published edition stays online.

## Publishing

Select GitHub Actions in Settings → Pages. Rolling edition checks on main pushes, manual dispatch and at 16 and 46 minutes past each hour. GitHub can delay or skip scheduled runs. Each successful check refreshes the page timestamp. Reload to see the latest check.

The README, public page and RSS use the same archived article. The README changes only when its headline block changes.

## Five-minute collector

Run `python collector.py` on one always-on machine using Python 3.11+. On Windows, install timezone data with `py -m pip install tzdata` first. It checks immediately and every five minutes while running. Use `--once` for a single check. The SQLite journal defaults to `~/.top-headline/collector.sqlite3`; use `--db PATH` to choose a persistent location. Inspect `feed.checked` for the last successful poll and `observations` for recorded changes.

Local capture works immediately. For shared publication, configure `HEADLINE_GITHUB_TOKEN` on the collector host with contents read/write access scoped to this repository and run `python collector.py --publish`. Pending observations are replayed in order and committed using GitHub's file revision check. Upload failures stay queued for the next poll. An unchanged response or headline creates no new observation. GitHub Pages builds the README, page, and RSS from the archive exactly as received.

The first published batch switches the repository into external-collector mode by recording `observed_at` on its lead. After that, the displayed timestamp is the last observation published by the collector. Later GitHub runs render that snapshot. To return to GitHub polling, stop the publishing collector and remove the lead's `observed_at` and `collector_cursor` fields in a commit to main.

For a local build use Python 3.11+ with timezone data.

```sh
python3 -m unittest
BASE_URL=http://localhost:8000 python3 edition.py
python3 -m http.server 8000 --directory _site
```
