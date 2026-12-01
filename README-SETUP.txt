CALVIN & HOBBES GOComics IMAGE INDEX — SETUP

This version keeps your existing viewer and adds a GoComics-first image source.
The original GitHub archive mirrors remain as fallbacks for missing/unindexed dates.

FILES
- index.html: updated viewer; all existing features are preserved.
- comics.json: date -> GoComics original image URL index (starts empty).
- update_comics.py: builds or resumes the URL index.
- .github/workflows/update-comics.yml: lets GitHub Actions run the indexer and commit comics.json.

INSTALL
1. Extract this ZIP into the root of your GitHub repository, alongside index.html.
   It should create/replace index.html and add comics.json, update_comics.py,
   README-SETUP.txt, and .github/workflows/update-comics.yml.
2. Commit and push those files to your repository.
3. In GitHub, open the repository's Actions tab.
4. Select "Update GoComics image index" and choose "Run workflow".
5. Leave the default date range (1985-11-18 through 1995-12-31) and run it.
6. If GoComics temporarily rate-limits the run, wait a while and run it again
   with "Skip dates that already have an image URL" enabled. This resumes by
   checking dates that still have no entry.

You may need to enable Actions and allow GitHub Actions to write to the repository.
The workflow declares contents: write; repository/org policy can still override it.

LOCAL TEST
Install Python 3.11+ and run:
  python -m pip install --upgrade comics
  python update_comics.py --start-date 1990-01-01 --end-date 1990-01-10

Then commit comics.json. The website fetches it automatically. No server or
Cloudflare Worker is required at runtime.

NOTES
- The first full archive index can take a while because it checks each calendar date.
- GoComics can rate-limit automated requests. The script saves progress every 25 dates
  and stops cleanly if the library reports a block; rerun in "only missing" mode.
- GoComics image URLs are used directly, so the browser receives the image from
  GoComics' asset host. The site falls back to the existing GIF mirrors if an entry
  is absent or an image fails to load.
