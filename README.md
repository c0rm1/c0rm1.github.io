# Why trust the numbers?: project hub (c0rm1.github.io)

Static site, no framework. Everything is generated from `data.py` by `build.py`.

## Update a project
1. In `data.py`, change its `status` (`planned` → `built` → `shipped`). Add `repo="https://github.com/c0rm1/…"`, plus `image`, `alt` and `caption` if it has a headline visual (put the file in `assets/`).
2. `python build.py`
3. `git add -A && git commit -m "Day N shipped" && git push`

## Publish on GitHub Pages (once)
1. Create a public repo named exactly `c0rm1.github.io`.
2. Copy this folder in, commit and push to `main`.
3. Repo → Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
4. It's live at https://c0rm1.github.io within a minute or two. `404.html` is picked up automatically.

## Google Calendar
`advent.ics` is generated with the site (a build day and a video day for each project). The "Subscribe in Google Calendar" button adds it as a live calendar, which Google refreshes every few hours, so status changes after a deploy flow through on their own. Each project's drawer also has a one-click "add video day" link.
The subscribe button only works once the site is live at c0rm1.github.io; before that, the preview's button points at a file that doesn't exist yet.

## For agents (no visible section needed)
- The calendar, titles and statuses are rendered into the HTML at build time, so readers that don't run JavaScript still see everything
- `<head>`: a description naming the data files, `<link rel="alternate">` to projects.json / llms.txt / advent.ics, and schema.org JSON-LD (Person, WebSite with its data files, ItemList of projects with dates and status)
- An HTML comment at the top of `<body>` lists the files for agents that read raw HTML
- A small "Also as data" line in the footer
- Stable anchors `/#day-NN`

## Motion (from the notes)
- **Liquid cursor reveal** on the Day 1 image: a spring-linked trail uncovers the model's view (field lines, boxes, IDs, speeds) under the broadcast frame. It drifts by itself when idle and only animates while on screen.
- **3D flip** on calendar days: the back shows the event and when the video goes out. The first hover waits 450 ms; later hovers within a second flip at once.
- **Click path reveal**: an arrow draws from the build day to the next day's "Day N video" marker, which lights up. It wraps Sunday to Monday.
- **Genie drawer**: project details grow out of the day you clicked and fold back into it.
- **Hyperspace tunnel** on the 404 page: "Back" accelerates to warp, then navigates.
- All of it is off under prefers-reduced-motion. The reveal then shows a static split.
- Held back: cylinder carousel (until about 6 projects ship), particle disintegration and click momentum (no meaning here), 3D flythrough (too heavy for a landing page).

## Design rules followed (from the notes)
One accent (#ff5a1f), no gradients, Archivo + Public Sans (not Inter), a 4/8-based spacing scale, one corner radius (10px), tabular numbers, real SVG icons, a custom favicon and 404, designed empty and loading states, buttons that scale to 0.97 when pressed, spring easing, transform-only animation that switches off under reduced motion, no theme transitions (the page follows the system theme), and the filter choice remembered between visits.

## Public Google Calendar (build days only)
A separate public calendar, "Why trust the numbers?", carries one all-day event per project on its build day, and nothing from your personal timetable.
1. Create it (Google Calendar → Other calendars → + → Create new calendar), then Settings → Access permissions → "Make available to public".
2. Copy its Calendar ID (Settings → Integrate calendar, ends in `@group.calendar.google.com`) into `BRAND["gcal_id"]` in `data.py`, then rebuild. The Subscribe button then adds that calendar instead of the .ics feed.
`advent.ics` mirrors the same 25 events for people who use Outlook or Apple Calendar.

## Instagram views (stats.json)
The page reads `stats.json` live, and shows an empty state until it has numbers.
1. Make @whytrustthenumbers a professional (creator) account.
2. Create a Meta app with "Instagram API with Instagram Login" and grant `instagram_business_basic` and `instagram_business_manage_insights`. Generate a long-lived token (lasts 60 days).
3. Move `move-to-.github-workflows/instagram-stats.yml` to `.github/workflows/instagram-stats.yml` (my tools can't write into `.github`).
4. In the GitHub repo: Settings → Secrets → Actions → new secret `IG_TOKEN`.
5. Actions → "Instagram stats" → Run workflow. After that it runs every 6 hours and commits `stats.json` when views change.
6. Refresh the token before 60 days: `https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=OLD` → paste the new token into the secret.

## Header and About
The header has the wordmark plus four icon links: calendar, built so far (hammer), GitHub and Instagram. Tooltips: the first waits 500 ms, later ones are instant. "About me" is an accordion in the footer, so it isn't in the first screen; it animates its height with `interpolate-size`.
