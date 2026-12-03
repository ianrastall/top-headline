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

GitHub Actions checks BBC World at 16 and 46 minutes past each hour. A new lead or title revision updates the archive and README. An unchanged scheduled check produces no commit or deployment. The workflow also publishes changes to the site itself and retries editions that failed to reach Pages. The page shows when the published edition was updated. The Actions log records individual checks.

GitHub runs the entire workflow using its built-in token. Select GitHub Actions in Settings → Pages. Pushes to main and manual runs can also publish an edition. GitHub can delay or skip scheduled runs.

### Headline in GitHub search

GitHub repository search uses the About description. To put the current headline there, add an Actions repository secret named `HEADLINE_DESCRIPTION_TOKEN` containing a fine-grained token for this repository with Administration: write. The optional step compares the description with `BBC World — <headline>` and patches the description when they differ. Search visibility depends on GitHub indexing. The feed and Pages use the built-in workflow token.

For a local build use Python 3.11+ with timezone data.

```sh
python3 -m unittest
BASE_URL=http://localhost:8000 python3 edition.py
python3 -m http.server 8000 --directory _site
```
