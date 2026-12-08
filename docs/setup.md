# Run your own copy

Enable Actions in your fork and select **GitHub Actions** under **Settings → Pages**. Pages serves `feed.xml`; the old front-page address redirects to the repository. Run **Rolling edition** once to publish the fork's feed and update its README links.

Checks run hourly. GitHub's cron trigger drops most scheduled runs, so each run queues the next one through an environment wait timer. Under **Settings → Environments**, create an environment named `hourly-timer` with a **Wait timer** of 60 minutes. Without it the chain stops after one run and only the best-effort hourly cron remains. An unchanged edition skips deployment. The workflow uses its built-in token for the archive, README and RSS.

To display the lead in your fork's **About** description, add an Actions repository secret named `HEADLINE_DESCRIPTION_TOKEN`. Use a fine-grained token scoped to your fork with **Administration: write**. Renew the token when it expires. If the About website points to the Pages root, the workflow changes that link to the RSS feed. Search indexing is managed by GitHub.

For a local build with Python 3.11 or later and timezone data:

```sh
python3 -m unittest
BASE_URL=http://localhost:8000 python3 edition.py
python3 -m http.server 8000 --directory _site
```
