# Why Trust the Numbers? · the site

A homemade sports analytics advent calendar: 25 doors, one project behind each, 1–25 December 2026.
Static site built by Python; hosted on GitHub Pages at https://c0rm1.github.io.

## Build
```
python build.py            # writes index.html, day-NN.html (live days only), 404.html, projects.json, llms.txt, sitemap.xml
WTN_NOW=2026-12-10T10:00 python build.py   # preview the site as it will look on a later day
```
- `data.py`: people, brand, the 25 projects, and the filters (sport, topic, language). Flag and college football file under American football.
- `pages.py`: the advent board (home page) and the American football field page.
- `venue_page.py`: the venue pages for every other sport, and how the ball moves on each (`MOTION`).
- `venues/`: `extract.py` turns the logo artifact's sport animations into `venues.json`; `balls.json` holds the hand-drawn football and sliotar.
- `results/day-NN.json`: numbers and media a project's publish step writes (e.g. Day 1's `claddagh.py publish`); merged into that day's page.

## Doors open when the video goes out
A door is a link only from 09:00 Irish time on its video day; before that it has no page at all (`build.py` deletes any it finds) and clicking it says when it opens. `.github/workflows/open-doors.yml` rebuilds at 09:02 every day, so each door opens on its own.

## For agents
Every door is a plain link once live; project pages list their stops (plan, data, architecture, results, demo, Instagram video, code, course skills) as plain links in order. `projects.json` (with `live` and `opens` per project), `llms.txt`, schema.org JSON-LD in each page's `<head>`, and `sitemap.xml` (live pages only).

## Motion
- Home: each door opens on a hinge, then the page zooms onto its logo and hands over to the project page at the same size.
- Project pages: the logo turns into the venue (the logo artifact's animations), play runs top to bottom (baseball: home at the bottom), and scrolling moves the ball between the tiles, holding at each one. Darts turns the board to each target and keeps a 301 checkout.
- Everything respects `prefers-reduced-motion`.

## Instagram views
`.github/workflows/instagram-stats.yml` runs `scripts/sync_instagram.py` every 6 hours and commits `stats.json`. It needs one repository secret, `IG_TOKEN` (Instagram API with Instagram Login, `instagram_business_basic`); without it the counter shows a dash.

## Before the first push
Move `move-to-.github-workflows/*.yml` into `.github/workflows/`.
