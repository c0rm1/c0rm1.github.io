"""Build the static site from data.py: index.html, 404.html, projects.json, llms.txt,
advent.ics (Google Calendar feed), robots.txt, sitemap.xml, favicon.svg.  Run: python build.py

The calendar, project titles and statuses are rendered into the HTML at build time,
so agents and scripts that don't run JavaScript still read everything. JS only adds
the interactions (filters, flips, paths, drawer, liquid reveal)."""
import datetime as dt
import html
import json
from pathlib import Path
from urllib.parse import quote, urlencode

from data import BRAND, MODULES, P, PERSON, SITE, TOPICS

OUT = Path(__file__).parent
esc = lambda s: html.escape(str(s), quote=True)
D = lambda s: dt.date.fromisoformat(s)
HOST = SITE.split("//", 1)[1]
ST = {"planned": "Planned", "built": "Built", "shipped": "Shipped"}


def fmt(d):
    x = D(d)
    return f"{x.strftime('%a')} {x.day} {x.strftime('%b')}"


def project_url(p):
    return f"{SITE}/#day-{p['day']:02d}"


def gcal_add(p):
    """One-click 'add this build day' to Google Calendar (all-day)."""
    d0 = D(p["build"])
    return "https://calendar.google.com/calendar/render?" + urlencode({
        "action": "TEMPLATE", "text": gcal_title(p),
        "dates": f"{d0:%Y%m%d}/{d0 + dt.timedelta(days=1):%Y%m%d}", "details": gcal_desc(p)})


def gcal_subscribe():
    """Public Google Calendar once BRAND['gcal_id'] is set; until then, the .ics feed."""
    if BRAND.get("gcal_id"):
        return "https://calendar.google.com/calendar/render?" + urlencode({"cid": BRAND["gcal_id"]})
    return "https://calendar.google.com/calendar/render?" + urlencode({"cid": f"webcal://{HOST}/advent.ics"})


# ---------- machine-readable files -------------------------------------------------
def projects_json():
    return {
        "schema": f"{SITE}/projects.json#v1",
        "description": "Machine-readable index of Cormac Kehoe's December 2026 sports-analytics project series. "
                       "status: planned = scheduled; built = code complete, final run pending; shipped = public with results. "
                       "Each project is built on `build` and its video goes out on `out` (the day of the real event).",
        "calendar_feed": f"{SITE}/advent.ics",
        "person": {k: PERSON[k] for k in ("name", "headline", "seeking", "email", "github", "linkedin", "location")},
        "modules": MODULES,
        "projects": [{**{k: v for k, v in p.items() if k not in ("image", "image2", "alt", "caption", "reveal")},
                      "url": project_url(p), "image": f"{SITE}/{p['image']}" if p.get("image") else None,
                      "repo": p.get("repo"), "video_url": p.get("video_url"),
                      "modules": [MODULES[m] for m in p["modules"]]} for p in P],
    }


def llms_txt():
    lines = [f"# {BRAND['name']} ({BRAND['handle']}), by {PERSON['name']}", "", f"> {BRAND['tagline']} {PERSON['headline']} Looking for: {PERSON['seeking']}.", "",
             "This site is a hub for a 25-day sports-analytics project series (1 to 25 December 2026). Day N is built on "
             "N December, the day before the real sporting event it is about; its short video goes out on the event day. "
             f"Structured data: {SITE}/projects.json (each project has sports, topics and languages). Live counters: {SITE}/stats.json. Calendar feed (iCalendar): {SITE}/advent.ics.", "",
             "## Contact", f"- Instagram: {BRAND['instagram']}", f"- Email: {PERSON['email']}", f"- GitHub: {PERSON['github']}", f"- LinkedIn: {PERSON['linkedin']}", "",
             "## Experience",
             *[f"- {e['role']}, {e['org']} ({e['dates']}): " + " ".join(e["points"]) for e in PERSON["experience"]],
             *[f"- {w['title']}, {w['org']} ({w['dates']}): {w['text']}" for w in PERSON["other_work"]],
             f"- Education: {PERSON['education']['degree']}, {PERSON['education']['school']} ({PERSON['education']['dates']})",
             "", "## Projects"]
    lines += [f"- [Day {p['day']}: {p['title']}]({project_url(p)}): {p['sport']}. {p['summary']} "
              f"Status: {p['status']}. Built {p['build']}, video {p['out']}." for p in P]
    lines += ["", "## Optional", f"- [Full data]({SITE}/projects.json)", f"- [Calendar feed]({SITE}/advent.ics)",
              f"- [Code]({PERSON['github']})"]
    return "\n".join(lines) + "\n"


def ics_fold(line):
    out, b = [], line.encode()
    while len(b) > 74:
        cut = 74
        while (b[cut] & 0xC0) == 0x80:      # don't split a UTF-8 character
            cut -= 1
        out.append(b[:cut].decode()); b = b" " + b[cut:]
    out.append(b.decode())
    return "\r\n".join(out)


def ics_text(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def gcal_title(p):
    return f"Day {p['day']} · {p['sport']} · {p['title']}"


def gcal_desc(p):
    """Plain description shared by the .ics feed and the Google Calendar events."""
    return (f"{p['summary']}\n\nTimed for: {p['event']}\nVideo out: {fmt(p['out'])} at {BRAND['release_time']}, "
            f"\"{p['video']}\"\nTopics: {', '.join(p['topics'])}\nStatus: {ST[p['status']]}\n\n{project_url(p)}")


def advent_ics(stamp):
    """Public feed: one event per project, on its build day. Mirrors the public Google Calendar."""
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//c0rm1//Sports Analytics Advent//EN", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", "X-WR-CALNAME:Why trust the numbers? · December projects", "X-WR-TIMEZONE:Europe/Dublin",
         "X-WR-CALDESC:One sports-analytics project a day\\, built the day before the event it's about.",
         "REFRESH-INTERVAL;VALUE=DURATION:PT6H", "X-PUBLISHED-TTL:PT6H"]
    for p in P:   # one all-day event per project, on its build day only
        d0 = D(p["build"])
        desc = (f"{p['sport']}. {p['summary']} Timed for: {p['event']}. "
                f"Video \"{p['video']}\" out {fmt(p['out'])}. Status: {ST[p['status']]}. {project_url(p)}")
        L += ["BEGIN:VEVENT", f"UID:day-{p['day']:02d}-build@{HOST}", f"DTSTAMP:{stamp}",
              f"DTSTART;VALUE=DATE:{d0:%Y%m%d}", f"DTEND;VALUE=DATE:{d0 + dt.timedelta(days=1):%Y%m%d}",
              f"SUMMARY:{ics_text(gcal_title(p))}", f"DESCRIPTION:{ics_text(desc)}",
              f"URL:{project_url(p)}", f"CATEGORIES:{ics_text(', '.join(p['sports']))}", "TRANSP:TRANSPARENT", "END:VEVENT"]
    L.append("END:VCALENDAR")
    return "\r\n".join(ics_fold(x) for x in L) + "\r\n"


def jsonld():
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "Person", "@id": f"{SITE}/#me", "name": PERSON["name"], "url": SITE, "email": f"mailto:{PERSON['email']}",
         "sameAs": [PERSON["github"], PERSON["linkedin"], BRAND["instagram"]], "jobTitle": "Software Engineering Intern",
         "worksFor": {"@type": "Organization", "name": "IBM"},
         "alumniOf": {"@type": "CollegeOrUniversity", "name": PERSON["education"]["school"]},
         "seeks": {"@type": "Demand", "description": PERSON["seeking"]},
         "knowsAbout": ["Sports analytics", "Machine learning", "Data mining", "Cloud computing", "Computer vision"]},
        {"@type": "Brand", "@id": f"{SITE}/#brand", "name": BRAND["name"], "alternateName": BRAND["handle"],
         "slogan": BRAND["tagline"], "url": SITE, "sameAs": [BRAND["instagram"]]},
        {"@type": "WebSite", "@id": f"{SITE}/#site", "url": SITE, "name": BRAND["name"],
         "author": {"@id": f"{SITE}/#me"}, "publisher": {"@id": f"{SITE}/#brand"}, "description": BRAND["tagline"],
         "hasPart": [{"@type": "Dataset", "name": "projects.json", "url": f"{SITE}/projects.json", "encodingFormat": "application/json"},
                     {"@type": "Dataset", "name": "stats.json", "url": f"{SITE}/stats.json", "encodingFormat": "application/json"},
                     {"@type": "DigitalDocument", "name": "llms.txt", "url": f"{SITE}/llms.txt", "encodingFormat": "text/plain"},
                     {"@type": "DigitalDocument", "name": "advent.ics", "url": f"{SITE}/advent.ics", "encodingFormat": "text/calendar"}]},
        {"@type": "ItemList", "name": "Sports Analytics Advent 2026", "numberOfItems": len(P), "itemListElement": [
            {"@type": "ListItem", "position": p["day"], "item": {
                "@type": "CreativeWork", "name": p["title"], "url": project_url(p), "about": p["sports"],
                "keywords": p["topics"] + p["languages"] + p["skills"],
                "description": p["summary"], "author": {"@id": f"{SITE}/#me"}, "creativeWorkStatus": p["status"],
                "dateCreated": p["build"], "datePublished": p["out"],
                "subjectOf": {"@type": "Event", "name": p["event"]}}} for p in P]}]}


# ---------- page parts -----------------------------------------------------------------
FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#10223a"/><g fill="#3a4d6b"><rect x="6" y="6" width="5" height="5" rx="1.2"/><rect x="13.5" y="6" width="5" height="5" rx="1.2"/><rect x="21" y="6" width="5" height="5" rx="1.2"/><rect x="6" y="13.5" width="5" height="5" rx="1.2"/><rect x="21" y="13.5" width="5" height="5" rx="1.2"/><rect x="6" y="21" width="5" height="5" rx="1.2"/><rect x="13.5" y="21" width="5" height="5" rx="1.2"/><rect x="21" y="21" width="5" height="5" rx="1.2"/></g><rect x="13.5" y="13.5" width="5" height="5" rx="1.2" fill="#ff5a1f"/></svg>"""

HEAD = f"""<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..100,600..800&family=Public+Sans:wght@400;600&display=swap" rel="stylesheet">"""

ICON = {
 "code": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m16 18 6-6-6-6M8 6l-6 6 6 6"/></svg>',
 "user": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="3" width="20" height="18" rx="2"/><circle cx="9" cy="10" r="2.5"/><path d="M5 17c.8-2 2.3-3 4-3s3.2 1 4 3M15 9h4M15 13h3"/></svg>',
 "mail": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
 "x": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>',
 "cal": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/></svg>',
 "calplus": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M12 14v4M10 16h4"/></svg>',
 "hammer": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m15 12-8.4 8.4a2.1 2.1 0 1 1-3-3L12 9"/><path d="M17.6 15 22 10.6M20.9 11.7l-1.3-1.3c-.6-.6-.9-1.3-.9-2.1v-.9L16.2 5a5.6 5.6 0 0 0-4-1.6H9l.9.8a6.2 6.2 0 0 1 2.1 4.6V10l2 2h1.2c.8 0 1.5.3 2.1.9l1.3 1.3"/></svg>',
 "github": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/></svg>',
 "insta": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><path d="M17.5 6.5h.01"/></svg>',
 "dl": '<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>',
 "chev": '<svg class="icon chev" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
 "play": '<svg class="pi" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 2l7 4-7 4z" fill="currentColor"/></svg>',
 "mark": '<svg class="mark" viewBox="0 0 32 32" aria-hidden="true"><rect width="32" height="32" rx="7" fill="currentColor"/><g fill="var(--bg)" opacity=".28"><rect x="6" y="6" width="5" height="5" rx="1.2"/><rect x="13.5" y="6" width="5" height="5" rx="1.2"/><rect x="21" y="6" width="5" height="5" rx="1.2"/><rect x="6" y="13.5" width="5" height="5" rx="1.2"/><rect x="21" y="13.5" width="5" height="5" rx="1.2"/><rect x="6" y="21" width="5" height="5" rx="1.2"/><rect x="13.5" y="21" width="5" height="5" rx="1.2"/><rect x="21" y="21" width="5" height="5" rx="1.2"/></g><rect x="13.5" y="13.5" width="5" height="5" rx="1.2" fill="#ff5a1f"/></svg>',
}

CSS = """/* VOICE everyday: a sports-analytics account's home, read in the first ten seconds
   IDEA a club's fixture wall for December, one fixture (project) per date, built the day before the match
   PICTURE the December month grid; days flip to show the event, a path draws from build day to video day
   COLOUR white ground, navy ink #10223a, one accent: signal orange #ff5a1f; night #0c1522
   TYPE Archivo condensed 800 for the wordmark, numbers and headings; Public Sans for text; tabular figures
   LAYOUT slim header (wordmark + four icon links), title with live rolling counters, facet bar, month grid; About lives in the footer */
:root{color-scheme:light dark;interpolate-size:allow-keywords;--bg:light-dark(#ffffff,#0c1522);--ink:light-dark(#10223a,#e8edf5);--mute:light-dark(#56657d,#9aa8bd);--line:light-dark(#dfe4ec,#223149);--tile:light-dark(#f3f5f9,#132036);--back:light-dark(#10223a,#e8edf5);--back-ink:light-dark(#ffffff,#0c1522);--pop:light-dark(#ffffff,#16243b);--acc:#ff5a1f;--acc-ink:light-dark(#c63d08,#ff8a5c);
--s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px;--s8:64px;--r:10px;--spring:cubic-bezier(.2,.9,.25,1.15)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
html{scroll-padding-top:88px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Public Sans",system-ui,sans-serif;overflow-x:clip;font-variant-numeric:tabular-nums}
h1,h2,h3,.num,.word{font-family:Archivo,"Arial Narrow",sans-serif;font-stretch:78%;font-weight:800;letter-spacing:-.01em;line-height:1.05;margin:0}
h1{font-size:clamp(34px,5vw,52px);text-wrap:balance}
h2{font-size:clamp(28px,3.4vw,38px);margin-bottom:var(--s5)}
h3{font-size:22px}
a{color:inherit;text-underline-offset:3px}
a:hover{color:var(--acc-ink)}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.wrap{max-width:1240px;margin:0 auto}
.band{padding:var(--s7) max(5vw,16px)}
.band+.band{border-top:1px solid var(--line)}
header.site{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
header.site{padding:0 max(5vw,16px)}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;gap:var(--s4);padding:var(--s3) 0}
.brand{display:flex;align-items:center;gap:var(--s3);text-decoration:none}
.mark{width:32px;height:32px;flex:none;color:var(--ink)}
.word{font-size:24px}
.ibar{display:flex;gap:var(--s1)}
.ib{position:relative;width:44px;height:44px;display:grid;place-items:center;border-radius:var(--r);text-decoration:none;color:var(--ink);transition:transform .18s var(--spring),background-color .15s}
.ib:hover{background:var(--tile);color:var(--ink)}
.ib:active{transform:scale(.97)}
.ib .icon{width:22px;height:22px}
.tip{position:absolute;top:calc(100% + 6px);left:50%;translate:-50% 0;white-space:nowrap;background:var(--ink);color:var(--bg);font-size:13px;padding:4px 8px;border-radius:6px;pointer-events:none;opacity:0;scale:.97;transition:opacity .12s,scale .12s}
.ib[data-tip-on] .tip{opacity:1;scale:1}
.ib:last-child .tip{left:auto;right:0;translate:none}
@media(hover:none){.tip{display:none}}
.icon{width:18px;height:18px;flex:none;vertical-align:-3px}
.pi{width:9px;height:9px;flex:none}
.top{margin-bottom:var(--s6)}
.lede{color:var(--mute);max-width:64ch;margin:var(--s3) 0 0}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s4);margin-top:var(--s6)}
.stat{border-top:3px solid var(--ink);padding-top:var(--s3);display:grid;gap:2px}
.stat.live{border-color:var(--acc)}
.stat .num{font-size:clamp(36px,5vw,56px);display:flex;align-items:baseline}
.stat .lbl{color:var(--mute);font-size:14px}
.stat .lbl b{color:var(--ink);font-weight:600}
.odo{display:inline-flex;overflow:hidden;height:1.05em;line-height:1.05}
.odo .dg{display:inline-block;height:1.05em;overflow:hidden}
.odo .strip{display:flex;flex-direction:column;transition:transform .7s var(--spring)}
.odo .strip span{height:1.05em}
.odo .sep{display:inline-block}
.odo .unit{font-size:.42em;color:var(--mute);margin:0 .18em 0 .06em;align-self:flex-end;font-stretch:100%}
.muted-num{color:var(--mute)}
.bar{display:flex;flex-wrap:wrap;gap:var(--s3);align-items:center;justify-content:space-between;margin-bottom:var(--s3)}
.month{font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:24px}
.acts,.facets{display:flex;flex-wrap:wrap;gap:var(--s2);align-items:center}
.facets{margin-bottom:var(--s4)}
button{font:inherit;color:inherit;cursor:pointer;transition:transform .18s var(--spring),background-color .15s,border-color .15s}
button:active,.btn:active{transform:scale(.97)}
.fb{min-height:44px;padding:0 var(--s3) 0 var(--s4);border:1px solid var(--line);background:transparent;border-radius:var(--r);display:inline-flex;align-items:center;gap:var(--s2)}
.fb[data-on]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.fb .chev{transition:transform .2s var(--spring)}
.fb[aria-expanded=true] .chev{transform:rotate(180deg)}
.fwrap{position:relative}
.menu{position:absolute;z-index:6;top:calc(100% + 6px);left:0;min-width:240px;max-height:min(60vh,420px);overflow:auto;background:var(--pop);border:1px solid var(--line);border-radius:var(--r);padding:var(--s1);box-shadow:0 8px 24px rgb(8 14 24/.12);transform-origin:top left;opacity:0;scale:.97;translate:0 -4px;pointer-events:none;transition:opacity .14s,scale .18s var(--spring),translate .18s var(--spring)}
.menu[data-open]{opacity:1;scale:1;translate:0 0;pointer-events:auto}
.opt{display:flex;width:100%;justify-content:space-between;gap:var(--s4);align-items:center;min-height:40px;padding:0 var(--s3);border:0;border-radius:6px;background:transparent;text-align:left}
.opt:hover,.opt:focus-visible{background:var(--tile)}
.opt[aria-checked=true]{font-weight:600;color:var(--acc-ink)}
.opt .c{color:var(--mute);font-size:13px}
.opt:disabled{opacity:.4;cursor:default}
.clear{min-height:44px;padding:0 var(--s3);border:0;background:transparent;color:var(--mute);text-decoration:underline;text-underline-offset:3px}
.btn{display:inline-flex;align-items:center;gap:var(--s2);min-height:44px;padding:0 var(--s4);border-radius:var(--r);border:1px solid var(--ink);text-decoration:none;font-weight:600;background:transparent;transition:transform .18s var(--spring),border-color .15s}
.btn.primary{background:var(--ink);color:var(--bg)}
.btn:hover{color:inherit;border-color:var(--acc)}
.btn.primary:hover{color:var(--bg)}
.cal{position:relative}
.dow,.grid{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:var(--s2)}
.dow{margin-bottom:var(--s2);color:var(--mute);font-size:13px;font-weight:600}
.cell{position:relative;min-height:148px;perspective:900px;border:0;padding:0;background:none;text-align:left;transition:opacity .25s}
.cell.out{min-height:0;border:1px dashed var(--line);border-radius:var(--r);padding:var(--s3);color:var(--mute);display:flex;flex-direction:column;gap:var(--s1)}
.cell.out .num{font-size:22px;opacity:.55}
.flip{position:relative;display:block;height:100%;min-height:inherit;transform-style:preserve-3d;transition:transform .55s var(--spring)}
.cell[data-flipped] .flip{transform:rotateY(180deg)}
.face{position:absolute;inset:0;border-radius:var(--r);padding:var(--s3);display:flex;flex-direction:column;gap:var(--s1);backface-visibility:hidden;-webkit-backface-visibility:hidden;border:1px solid var(--line);background:var(--tile);overflow:hidden}
.face.back{transform:rotateY(180deg);background:var(--back);color:var(--back-ink);border-color:var(--back);font-size:13px;line-height:1.35}
.face.back b{font-size:12px;font-weight:600;opacity:.7}
.face.back .vt{font-style:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.cell:hover .front{border-color:var(--mute)}
.front .num{font-size:30px}
.front .dn{display:flex;align-items:baseline;justify-content:space-between;gap:var(--s2)}
.front .sport{font-size:12px;color:var(--mute)}
.front .t{font-weight:600;font-size:13.5px;line-height:1.3;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.st{margin-top:auto;font-size:12px;display:flex;align-items:center;gap:6px;color:var(--mute)}
.vid{display:inline-flex;align-items:center;gap:4px;font-size:12px;font-weight:600;color:var(--acc-ink);white-space:nowrap;border-radius:6px;padding:1px 4px;margin:-1px -4px;transition:background-color .2s,color .2s}
.vid.hit{background:var(--acc);color:#fff}
.dot{width:8px;height:8px;border-radius:50%;border:2px solid var(--mute);flex:none}
.cell[data-status=built] .front{border-color:var(--acc)}
.cell[data-status=built] .dot{border-color:var(--acc)}
.cell[data-status=shipped] .front{background:var(--acc);border-color:var(--acc);color:#fff}
.cell[data-status=shipped] .sport,.cell[data-status=shipped] .st,.cell[data-status=shipped] .vid{color:#fff}
.cell[data-status=shipped] .dot{background:#fff;border-color:#fff}
.cell[data-today] .front{box-shadow:inset 0 0 0 2px var(--ink)}
.cell[data-dim]{opacity:.22}
.paths{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
.paths path{fill:none;stroke:var(--acc);stroke-width:2.5;stroke-linecap:round}
.legend{display:flex;flex-wrap:wrap;gap:var(--s2) var(--s5);color:var(--mute);font-size:14px;margin-top:var(--s3)}
.legend span{display:flex;gap:6px;align-items:center}
.empty{border:1px dashed var(--line);border-radius:var(--r);padding:var(--s4) var(--s5);margin:0 0 var(--s4);display:flex;flex-wrap:wrap;gap:var(--s3);align-items:center;justify-content:space-between;color:var(--mute)}
.feat{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--s6)}
.feat article{display:grid;gap:var(--s3);align-content:start}
.ph{aspect-ratio:16/9;border-radius:var(--r);overflow:hidden;background:var(--tile);position:relative}
.ph::before{content:"Loading image";position:absolute;inset:0;display:grid;place-items:center;color:var(--mute);font-size:13px}
.ph img,.ph canvas{position:relative;width:100%;height:100%;object-fit:cover;display:block;opacity:0;transition:opacity .4s}
.ph img.on,.ph canvas.on{opacity:1}
.ph.err::before{content:"Image unavailable. The project page has the full output."}
.liquid{cursor:none;touch-action:pan-y}
.liquid .hint{position:absolute;left:var(--s3);bottom:var(--s3);background:rgb(16 34 58/.82);color:#fff;font-size:13px;padding:var(--s1) var(--s3);border-radius:var(--r);pointer-events:none;transition:opacity .3s}
.liquid.used .hint{opacity:0}
figcaption{color:var(--mute);font-size:14px;margin-top:var(--s2)}
.tag{display:inline-block;font-size:13px;border:1px solid var(--line);border-radius:var(--r);padding:2px var(--s2);margin:0 var(--s1) var(--s1) 0}
.meta{color:var(--mute);font-size:14px}
.res{border-left:3px solid var(--acc);padding-left:var(--s3)}
footer .row{display:flex;flex-wrap:wrap;gap:var(--s4) var(--s6);justify-content:space-between;align-items:center}
footer .links{display:flex;flex-wrap:wrap;gap:var(--s2)}
details.about{margin-top:var(--s5);border-top:1px solid var(--line)}
details.about summary{list-style:none;display:inline-flex;align-items:center;gap:var(--s2);min-height:44px;margin-top:var(--s4);padding:0 var(--s4);border:1px solid var(--line);border-radius:var(--r);cursor:pointer;font-weight:600;transition:transform .18s var(--spring),border-color .15s}
details.about summary::-webkit-details-marker{display:none}
details.about summary:hover{border-color:var(--ink)}
details.about summary:active{transform:scale(.97)}
details.about[open] summary .chev{transform:rotate(180deg)}
details.about summary .chev{transition:transform .25s var(--spring)}
details.about::details-content{block-size:0;overflow-y:clip;transition:block-size .42s var(--spring),content-visibility .42s allow-discrete}
details.about[open]::details-content{block-size:auto}
.cols{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:var(--s7);padding-top:var(--s5)}
.job{margin-bottom:var(--s5)}
.job ul{margin:var(--s2) 0 0;padding-left:var(--s5)}
.machine{color:var(--mute);font-size:13px;margin:var(--s5) 0 0}
dialog{border:0;padding:0;margin:0 0 0 auto;height:100%;max-height:none;max-width:100%;width:min(560px,100%);background:var(--bg);color:var(--ink);box-shadow:-1px 0 0 var(--line);overflow:auto}
dialog::backdrop{background:rgb(8 14 24/.45)}
.dlg{padding:var(--s6) var(--s5);display:grid;gap:var(--s4)}
.dlg header{display:flex;justify-content:space-between;align-items:start;gap:var(--s4)}
.x{width:44px;height:44px;border-radius:var(--r);border:1px solid var(--line);background:transparent;display:grid;place-items:center;flex:none}
.kv{display:grid;grid-template-columns:auto minmax(0,1fr);gap:var(--s1) var(--s4);margin:0}
.kv dt{color:var(--mute);font-size:14px}.kv dd{margin:0}
@media(max-width:900px){.feat,.cols{grid-template-columns:minmax(0,1fr)}.cell{min-height:128px}}
@media(max-width:720px){.dow,.grid{gap:4px}.cell{min-height:64px}.face{padding:6px}.front .t,.front .sport,.st span,.face.back{display:none}.front .num{font-size:20px}.front .dn{flex-direction:column;gap:2px}.vid{font-size:0;gap:0}.vid .pi{width:8px;height:8px}.cell.out{padding:6px}.cell.out .num{font-size:16px}.stats{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.stat.live{grid-column:1/-1;order:-1}.word{font-size:20px}}
@media(max-width:600px){.facets{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}.fwrap{position:static}.fb,.clear{flex:none}.menu{left:16px;right:16px;min-width:0}.ibar{gap:0}.ib{width:40px}.mark{display:none}dialog{margin:auto 0 0;height:auto;max-height:90svh;width:100%;border-radius:var(--r) var(--r) 0 0}}
@media(max-width:380px){.word{font-size:18px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}"""


def cell_html(d, p, prev):
    """One date in the month grid. p = project built that day (or None); prev = project whose video goes out that day."""
    vid = (f'<span class="vid" title="Video out: Day {prev["day"]}">{ICON["play"]} Day {prev["day"]} video</span>'
           if prev else "")
    if not p:
        return (f'<div class="cell out" role="gridcell" data-date="{d}"><span class="num">{D(d).day}</span>'
                f'{vid}</div>')
    back = (f'<span class="face back" aria-hidden="true"><b>Timed for</b>{esc(p["event"])}<b>Video out {esc(fmt(p["out"]))}</b>'
            f'<i class="vt">“{esc(p["video"])}”</i></span>')
    facets = (f'data-sport="{esc("|".join(p["sports"]))}" data-topic="{esc("|".join(p["topics"]))}" '
              f'data-language="{esc("|".join(p["languages"]))}"')
    return (f'<button class="cell" role="gridcell" data-open="{p["day"]}" data-date="{d}" data-status="{p["status"]}" {facets} '
            f'aria-label="{esc(fmt(d))}, Day {p["day"]}: {esc(p["title"])}. {esc(", ".join(p["sports"]))}; {esc(", ".join(p["topics"]))}; {ST[p["status"]]}.">'
            f'<span class="flip"><span class="face front"><span class="dn"><span class="num">{p["day"]}</span>{vid}</span>'
            f'<span class="sport">{esc(p["sport"])}</span><span class="t">{esc(p["title"])}</span>'
            f'<span class="st"><i class="dot"></i><span>{ST[p["status"]]}</span></span></span>{back}</span></button>')


def calendar_html():
    by_build = {p["build"]: p for p in P}
    by_out = {p["out"]: p for p in P}
    start = dt.date(2026, 11, 30)            # Monday before 1 Dec
    cells = []
    for i in range(35):                      # Mon 30 Nov .. Sun 3 Jan
        d = (start + dt.timedelta(days=i)).isoformat()
        cells.append(cell_html(d, by_build.get(d), by_out.get(d)))
    dows = "".join(f"<span>{x}</span>" for x in ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
    return (f'<div class="cal" id="cal"><div class="dow" aria-hidden="true">{dows}</div>'
            f'<div class="grid" role="grid" aria-label="December 2026 project calendar">{"".join(cells)}</div>'
            f'<svg class="paths" id="paths" aria-hidden="true"></svg></div>')


def feature_html(p):
    if p.get("reveal"):
        pic = (f'<div class="ph liquid" data-base="{esc(p["reveal"][0])}" data-top="{esc(p["reveal"][1])}" '
               f'role="img" aria-label="{esc(p["alt"])}"><canvas></canvas><span class="hint">Move across the frame to see what the model sees</span></div>')
    else:
        pic = f'<div class="ph"><img src="{esc(p["image"])}" alt="{esc(p["alt"])}" loading="lazy" width="960" height="540"></div>'
    cap = f'<figcaption>{esc(p["caption"])}</figcaption>' if p.get("caption") else ""
    return f"""<article><figure style="margin:0">{pic}{cap}</figure>
<p class="meta">Day {p['day']} · {esc(p['sport'])} · {esc(p['event'])}</p>
<h3><a href="#day-{p['day']:02d}" data-open="{p['day']}">{esc(p['title'])}</a></h3>
<p>{esc(p['summary'])}</p>{f'<p class="res">{esc(p["result"])}</p>' if p.get('result') else ''}
<div>{''.join(f'<span class="tag">{esc(s)}</span>' for s in p['skills'])}</div></article>"""


JS = r"""{
const D=JSON.parse(document.getElementById('data').textContent),P=D.projects,B=D.brand;
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const e=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const fmt=d=>new Date(d+'T12:00:00').toLocaleDateString('en-IE',{weekday:'short',day:'numeric',month:'short'}).replace(',','');
const today=new Date().toISOString().slice(0,10);
const ST={planned:'Planned',built:'Built',shipped:'Shipped'};
const store={get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch(_){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}}};

/* ---------- rolling digits (odometer) ---------- */
function odo(el,text){
  text=String(text);
  if(el.dataset.v===text)return;
  const old=el.dataset.v||'';el.dataset.v=text;el.setAttribute('aria-label',el.dataset.label?el.dataset.label.replace('{}',text):text);
  if(el.children.length!==text.length||old.replace(/\d/g,'0')!==text.replace(/\d/g,'0')){
    el.innerHTML=[...text].map(ch=>/\d/.test(ch)?`<span class="dg"><span class="strip">${'0123456789'.split('').map(n=>`<span>${n}</span>`).join('')}</span></span>`:(/[a-z]/.test(ch)?`<span class="unit">${ch}</span>`:`<span class="sep">${e(ch)}</span>`)).join('');
    el.offsetWidth;   // start every new digit from 0, then roll
  }
  [...text].forEach((ch,i)=>{if(/\d/.test(ch)){const s=el.children[i].firstChild;s.style.transform=`translateY(-${+ch*1.05}em)`}});
}

/* ---------- stats: built count, live countdown to the next video, Instagram views ---------- */
const nBuilt=P.filter(p=>p.status!=='planned').length;
const odoBuilt=document.getElementById('o-built'),odoCount=document.getElementById('o-count'),odoViews=document.getElementById('o-views');
const rel=B.release_time.split(':').map(Number);
const at=d=>{const t=new Date(d+'T00:00:00');t.setHours(rel[0],rel[1],0,0);return t};
function tick(){
  const now=new Date(),next=P.find(p=>at(p.out)>now);
  const lbl=document.getElementById('l-count');
  if(!next){odo(odoCount,'0d00h00m');lbl.innerHTML='All 25 videos are out. Thanks for following.';return}
  let s=Math.max(0,Math.floor((at(next.out)-now)/1000));const d=Math.floor(s/86400);s%=86400;
  const h=Math.floor(s/3600),m=Math.floor(s/60)%60,sec=s%60,p2=n=>String(n).padStart(2,'0');
  odo(odoCount,(d?d+'d':'')+p2(h)+'h'+p2(m)+'m'+p2(sec)+'s');
  lbl.innerHTML=`until the <b>Day ${next.day}</b> video: ${e(next.sport)}`;
}
requestAnimationFrame(()=>{odo(odoBuilt,String(nBuilt));tick();setInterval(tick,1000)});
function views(st){
  const l=document.getElementById('l-views');
  if(st&&st.instagram&&Number.isFinite(st.instagram.total_views)){
    const v=st.instagram.total_views,fmtV=v>=1e6?(v/1e6).toFixed(1)+'m':v>=1e4?Math.round(v/1e3)+'k':String(v);
    odo(odoViews,fmtV.replace('.',','));
    l.innerHTML=`Instagram views across <b>${st.instagram.posts}</b> videos · updated ${e(new Date(st.instagram.updated).toLocaleDateString('en-IE',{day:'numeric',month:'short'}))}`;
  }else{odoViews.textContent='–';odoViews.classList.add('muted-num');l.textContent='Instagram views appear here once the first video is out.'}
}
fetch('stats.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(views).catch(()=>views(D.stats));

/* ---------- header icon tooltips: the first waits, later ones are instant ---------- */
let tipWarm=0,tipT;
document.querySelectorAll('.ib').forEach(a=>{
  const on=()=>{clearTimeout(tipT);const show=()=>{a.setAttribute('data-tip-on','');tipWarm=Date.now()};Date.now()-tipWarm<800?show():tipT=setTimeout(show,500)};
  const off=()=>{clearTimeout(tipT);if(a.hasAttribute('data-tip-on'))tipWarm=Date.now();a.removeAttribute('data-tip-on')};
  a.addEventListener('pointerenter',on);a.addEventListener('pointerleave',off);a.addEventListener('focus',on);a.addEventListener('blur',off);
});

/* ---------- faceted filters: sport x topic x language x status, remembered ---------- */
const FACETS=[['sport','Sport'],['topic','Topic'],['language','Language'],['status','Status']];
const cells=[...document.querySelectorAll('.cell[data-open]')];
let sel=Object.assign({sport:'',topic:'',language:'',status:''},store.get('wttn-filters',{}));
const has=(c,k,v)=>!v||(k==='status'?c.dataset.status===v:c.dataset[k].split('|').includes(v));
const match=(c,s=sel)=>FACETS.every(([k])=>has(c,k,s[k]));
const opts={};
FACETS.forEach(([k])=>{const set=new Set();P.forEach(p=>(k==='status'?[p.status]:p[k==='sport'?'sports':k==='topic'?'topics':'languages']).forEach(v=>set.add(v)));opts[k]=[...set]});
opts.topic=D.topics.filter(t=>opts.topic.includes(t));opts.status=['built','shipped','planned'].filter(s=>opts.status.includes(s)||s==='shipped');
const bar=document.getElementById('facets');let openMenu=null;
function drawFacets(){
  bar.innerHTML=FACETS.map(([k,l])=>`<div class="fwrap"><button class="fb" id="fb-${k}" aria-haspopup="menu" aria-expanded="false" ${sel[k]?'data-on':''} data-facet="${k}">${e(sel[k]?(k==='status'?ST[sel[k]]:sel[k]):l)} __CHEV__</button><div class="menu" role="menu" id="m-${k}" aria-labelledby="fb-${k}"></div></div>`).join('')+(Object.values(sel).some(Boolean)?'<button class="clear" id="clear">Clear filters</button>':'');
}
function fillMenu(k){
  const m=document.getElementById('m-'+k);
  const count=v=>cells.filter(c=>match(c,{...sel,[k]:v})).length;
  m.innerHTML=`<button class="opt" role="menuitemradio" aria-checked="${!sel[k]}" data-set="${k}" data-v=""><span>Any ${e(k)}</span><span class="c">${count('')}</span></button>`+
    opts[k].map(v=>{const n=count(v);return `<button class="opt" role="menuitemradio" aria-checked="${sel[k]===v}" data-set="${k}" data-v="${e(v)}"><span>${e(k==='status'?ST[v]:v)}</span><span class="c">${n}</span></button>`}).join('');
}
function toggleMenu(k){
  const was=openMenu;closeMenu();if(was===k)return;
  fillMenu(k);const m=document.getElementById('m-'+k),b=document.getElementById('fb-'+k);
  m.setAttribute('data-open','');b.setAttribute('aria-expanded','true');openMenu=k;(m.querySelector('[aria-checked=true]')||m.querySelector('.opt')).focus({preventScroll:true});
}
function closeMenu(){if(!openMenu)return;const m=document.getElementById('m-'+openMenu),b=document.getElementById('fb-'+openMenu);m&&m.removeAttribute('data-open');b&&b.setAttribute('aria-expanded','false');openMenu=null}
const empty=document.getElementById('empty');
function apply(){
  store.set('wttn-filters',sel);drawFacets();
  let n=0;cells.forEach(c=>{const m=match(c);n+=m;c.toggleAttribute('data-dim',!m);c.toggleAttribute('data-today',c.dataset.date===today)});
  const active=FACETS.filter(([k])=>sel[k]).map(([k])=>k==='status'?ST[sel[k]]:sel[k]);
  empty.hidden=n>0;
  if(!n)empty.innerHTML=`<span>No project is ${e(active.join(' + '))} yet${sel.status==='shipped'?`. The first goes out ${e(fmt(P[0].out))}`:''}. Try removing one filter.</span><button class="btn" data-clear>Clear filters</button>`;
  document.getElementById('f-count').textContent=active.length?`${n} of 25 match`:'';
}
bar.addEventListener('click',ev=>{const b=ev.target.closest('[data-facet]');if(b){toggleMenu(b.dataset.facet);return}
  if(ev.target.closest('#clear')){sel={sport:'',topic:'',language:'',status:''};apply()}});
bar.addEventListener('keydown',ev=>{if(!openMenu)return;const items=[...document.querySelectorAll(`#m-${openMenu} .opt`)],i=items.indexOf(document.activeElement);
  if(ev.key==='ArrowDown'){ev.preventDefault();items[(i+1)%items.length].focus()}if(ev.key==='ArrowUp'){ev.preventDefault();items[(i-1+items.length)%items.length].focus()}
  if(ev.key==='Escape'){const k=openMenu;closeMenu();document.getElementById('fb-'+k).focus()}});
document.addEventListener('click',ev=>{
  const o=ev.target.closest('[data-set]');if(o){sel[o.dataset.set]=o.dataset.v;closeMenu();apply();document.getElementById('fb-'+o.dataset.set)?.focus({preventScroll:true});return}
  if(ev.target.closest('[data-clear]')){sel={sport:'',topic:'',language:'',status:''};apply();return}
  if(openMenu&&!ev.target.closest('.fwrap'))closeMenu();
});

/* ---------- 3D flip with delayed first hover ---------- */
const canHover=matchMedia('(hover:hover) and (pointer:fine)').matches;let warm=0,timer;
if(canHover&&!RM)cells.forEach(c=>{
  c.addEventListener('pointerenter',()=>{clearTimeout(timer);const go=()=>{c.setAttribute('data-flipped','');warm=Date.now();drawPath(c)};Date.now()-warm<1000?go():timer=setTimeout(go,450)});
  c.addEventListener('pointerleave',()=>{clearTimeout(timer);if(c.hasAttribute('data-flipped'))warm=Date.now();c.removeAttribute('data-flipped');clearPath()});
});
cells.forEach(c=>{c.addEventListener('focus',()=>drawPath(c));c.addEventListener('blur',clearPath)});

/* ---------- click-path reveal: build day -> next day's video marker ---------- */
const cal=document.getElementById('cal'),svg=document.getElementById('paths');let hit=null;
function drawPath(c){
  if(RM||innerWidth<720)return;
  const d=new Date(c.dataset.date+'T12:00:00');d.setDate(d.getDate()+1);
  const t=document.querySelector(`[data-date="${d.toISOString().slice(0,10)}"] .vid`);if(!t)return;
  const R=cal.getBoundingClientRect(),a=c.getBoundingClientRect(),b=t.getBoundingClientRect(),bc=t.closest('.cell').getBoundingClientRect();
  const x1=a.right-R.left-14,y1=a.top-R.top+14,x2=b.left-R.left+b.width/2,y2=b.top-R.top-2;let dPath;
  if(Math.abs(a.top-bc.top)<4){const lift=Math.min(a.top-R.top,26);dPath=`M${x1} ${y1} C${x1+10} ${y1-lift-14},${x2-10} ${y2-lift-10},${x2} ${y2}`}
  else{const gy=a.bottom-R.top+4;dPath=`M${a.left-R.left+a.width/2} ${a.bottom-R.top-6} C${a.left-R.left+a.width/2} ${gy+10},${a.left-R.left} ${gy},${(a.left+b.left)/2-R.left} ${gy} S${x2-40} ${y2-30},${x2} ${y2}`}
  svg.innerHTML=`<defs><marker id="ah" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#ff5a1f" stroke="none"/></marker></defs><path id="pp" d="${dPath}" marker-end="url(#ah)"/>`;
  const p=svg.querySelector('#pp'),L=p.getTotalLength();p.style.strokeDasharray=L;
  p.animate([{strokeDashoffset:L},{strokeDashoffset:0}],{duration:420,easing:'cubic-bezier(.2,.8,.2,1)'}).finished.then(()=>t.classList.add('hit')).catch(()=>{});
  hit=t;
}
function clearPath(){svg.innerHTML='';hit&&hit.classList.remove('hit');hit=null}

/* ---------- drawer with a genie entrance from the clicked day ---------- */
const dlg=document.getElementById('dlg'),body=document.getElementById('dlg-body');let src=null;
function genie(el,rev){
  if(RM||!el||!el.getBoundingClientRect)return Promise.resolve();
  const a=el.getBoundingClientRect(),b=dlg.getBoundingClientRect();
  const dx=(a.left+a.width/2)-(b.left+b.width/2),dy=(a.top+a.height/2)-(b.top+b.height/2),sx=a.width/b.width,sy=a.height/b.height;
  const k=[{transform:`translate(${dx}px,${dy}px) scale(${sx},${sy})`,opacity:.4,borderRadius:'40px'},
           {transform:`translate(${dx*.35}px,${dy*.1}px) scale(${Math.max(sx,.3)},${.85})`,opacity:.9,offset:.45},
           {transform:'none',opacity:1,borderRadius:'0px'}];
  return dlg.animate(rev?k.slice().reverse():k,{duration:rev?300:460,easing:rev?'cubic-bezier(.4,0,.8,.4)':'cubic-bezier(.2,.9,.25,1.05)'}).finished.catch(()=>{});
}
function openDay(day,el){
  const p=P.find(x=>x.day===+day);if(!p)return;src=el||document.querySelector(`.cell[data-open="${p.day}"]`);
  body.innerHTML=`<header><div><p class="meta">Day ${p.day} · ${e(p.sport)} · ${e(fmt(p.build))}</p><h2 id="d-title" style="margin:0">${e(p.title)}</h2></div><button class="x" id="close" aria-label="Close">__X__</button></header>
  ${p.image?`<div class="ph"><img src="${e(p.image)}" alt="${e(p.alt)}"></div>`:''}
  <p>${e(p.summary)}</p>${p.result?`<p class="res">${e(p.result)}</p>`:''}
  <dl class="kv"><dt>Timed for</dt><dd>${e(p.event)}</dd><dt>Built</dt><dd>${e(fmt(p.build))}</dd><dt>Video</dt><dd>“${e(p.video)}”, out ${e(fmt(p.out))}</dd><dt>Status</dt><dd>${e(ST[p.status])}</dd><dt>Topics</dt><dd>${p.topics.map(e).join(', ')}</dd><dt>Languages</dt><dd>${p.languages.map(e).join(', ')}</dd></dl>
  <div>${p.skills.map(s=>`<span class="tag">${e(s)}</span>`).join('')}</div>
  <div class="acts">${p.repo?`<a class="btn primary" href="${e(p.repo)}">__CODE__ Code</a>`:''}<a class="btn" href="${e(p.gcal)}">__CALPLUS__ Add this build day to Google Calendar</a></div>
  ${p.repo?'':'<p class="meta">The code goes public on GitHub when the project ships.</p>'}`;
  body.querySelectorAll('img').forEach(wire);
  body.querySelector('#close').onclick=close;
  if(!dlg.open){dlg.showModal();genie(src)}
  history.replaceState(null,'','#day-'+String(p.day).padStart(2,'0'));
}
let closing=false;
async function close(){if(closing||!dlg.open)return;closing=true;await genie(src,true);dlg.close();closing=false}
dlg.addEventListener('cancel',ev=>{ev.preventDefault();close()});
dlg.addEventListener('close',()=>{if(/^#day-/.test(location.hash))history.replaceState(null,'',location.pathname);src&&src.focus&&src.focus({preventScroll:true})});
dlg.addEventListener('click',ev=>{if(ev.target===dlg)close()});
document.addEventListener('click',ev=>{const o=ev.target.closest('[data-open]');if(o){ev.preventDefault();clearTimeout(timer);openDay(o.dataset.open,o.classList.contains('cell')?o:null)}});

function wire(img){const ph=img.parentElement;const ok=()=>img.classList.add('on');if(img.complete&&img.naturalWidth)ok();else{img.addEventListener('load',ok);img.addEventListener('error',()=>ph.classList.add('err'))}}
document.querySelectorAll('.ph img').forEach(wire);

/* ---------- liquid cursor reveal ---------- */
document.querySelectorAll('.liquid').forEach(box=>{
  const cv=box.querySelector('canvas'),ctx=cv.getContext('2d');let base=new Image(),top=new Image(),loaded=0,W=0,H=0,dpr=1;
  const N=7,pts=Array.from({length:N},()=>({x:0,y:0,vx:0,vy:0}));let tx=0,ty=0,last=0,inView=false,raf=0,started=false;
  const size=()=>{dpr=Math.min(2,devicePixelRatio||1);W=box.clientWidth;H=box.clientHeight;cv.width=W*dpr;cv.height=H*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);if(!started){pts.forEach(p=>{p.x=W*.62;p.y=H*.45});tx=W*.62;ty=H*.45;started=true}};
  const frame=t=>{
    if(Date.now()-last>2200){const s=t/1000;tx=W*(.5+.3*Math.sin(s*.55));ty=H*(.5+.22*Math.sin(s*.9))}
    pts.forEach((p,i)=>{const lead=i?pts[i-1]:{x:tx,y:ty},k=i?.28:.12;p.vx=(p.vx+(lead.x-p.x)*k)*.62;p.vy=(p.vy+(lead.y-p.y)*k)*.62;p.x+=p.vx;p.y+=p.vy});
    ctx.drawImage(base,0,0,W,H);ctx.save();ctx.beginPath();
    pts.forEach((p,i)=>{const r=Math.min(W,H)*(.26-.025*i);ctx.moveTo(p.x+r,p.y);ctx.arc(p.x,p.y,r,0,7)});
    ctx.clip();ctx.drawImage(top,0,0,W,H);ctx.restore();
    if(inView&&!RM)raf=requestAnimationFrame(frame);
  };
  const still=()=>{ctx.drawImage(base,0,0,W,H);ctx.save();ctx.beginPath();ctx.rect(W/2,0,W/2,H);ctx.clip();ctx.drawImage(top,0,0,W,H);ctx.restore();ctx.fillStyle='#ff5a1f';ctx.fillRect(W/2-1.5,0,3,H)};
  const go=()=>{size();cv.classList.add('on');RM?still():(cancelAnimationFrame(raf),raf=requestAnimationFrame(frame))};
  [base,top].forEach((im,i)=>{im.onload=()=>{if(++loaded===2)go()};im.onerror=()=>box.classList.add('err');im.src=box.dataset[i?'top':'base']});
  box.addEventListener('pointermove',ev=>{const r=box.getBoundingClientRect();tx=ev.clientX-r.left;ty=ev.clientY-r.top;last=Date.now();box.classList.add('used')});
  const io=new IntersectionObserver(es=>{inView=es[0].isIntersecting;if(inView&&loaded===2&&!RM){cancelAnimationFrame(raf);raf=requestAnimationFrame(frame)}});io.observe(box);
  const ro=new ResizeObserver(()=>{if(loaded===2){size();RM&&still()}});ro.observe(box);
});

addEventListener('resize',()=>{clearPath();closeMenu()});
const route=()=>{const m=location.hash.match(/^#day-(\d+)$/);if(m)openDay(m[1])};
addEventListener('hashchange',route);
apply();route();
}"""


def index_html():
    built = [p for p in P if p["status"] in ("built", "shipped")]
    jobs = "".join(f"""<div class="job"><h3>{esc(e['role'])}, {esc(e['org'])}</h3><p class="meta">{esc(e['dates'])}</p><ul>{''.join(f'<li>{esc(x)}</li>' for x in e['points'])}</ul></div>""" for e in PERSON["experience"])
    other = "".join(f"""<div class="job"><h3>{esc(w['title'])}</h3><p class="meta">{esc(w['org'])} · {esc(w['dates'])}</p><p>{esc(w['text'])}</p></div>""" for w in PERSON["other_work"])
    ed = PERSON["education"]
    stats = json.loads((OUT / "stats.json").read_text()) if (OUT / "stats.json").exists() else None
    data = json.dumps({"projects": [{**p, "gcal": gcal_add(p)} for p in P], "brand": BRAND, "topics": TOPICS, "stats": stats},
                      separators=(",", ":")).replace("</", "<\\/")
    js = (JS.replace("__X__", ICON["x"]).replace("__CODE__", ICON["code"]).replace("__CALPLUS__", ICON["calplus"])
            .replace("__CHEV__", ICON["chev"]))
    ib = lambda href, icon, label, ext=False: (f'<a class="ib" href="{href}" aria-label="{label}"{" rel=me" if ext else ""}>'
                                                f'{ICON[icon]}<span class="tip" aria-hidden="true">{label}</span></a>')
    return f"""<!DOCTYPE html>
<html lang="en-IE"><head>{HEAD}
<title>Why Trust the Numbers?</title>
<meta name="description" content="{esc(BRAND['tagline'])} 25 sports-analytics projects in December 2026 by {esc(PERSON['name'])}, each built the day before the event it's about. Structured data: {SITE}/projects.json · summary for language models: {SITE}/llms.txt · calendar feed: {SITE}/advent.ics · live stats: {SITE}/stats.json.">
<meta name="author" content="{esc(PERSON['name'])}">
<meta name="robots" content="index,follow">
<link rel="canonical" href="{SITE}/">
<link rel="alternate" type="application/json" href="projects.json" title="All projects, machine-readable">
<link rel="alternate" type="text/plain" href="llms.txt" title="Site summary for language models">
<link rel="alternate" type="text/calendar" href="advent.ics" title="Project calendar (iCalendar)">
<link rel="me" href="{PERSON['github']}"><link rel="me" href="{PERSON['linkedin']}"><link rel="me" href="{BRAND['instagram']}">
<meta property="og:site_name" content="{esc(BRAND['name'])}"><meta property="og:title" content="Why trust the numbers? · 25 sports analytics projects in 25 days"><meta property="og:description" content="{esc(BRAND['tagline'])}"><meta property="og:image" content="{SITE}/assets/flag-seen.jpg"><meta property="og:type" content="website">
<script type="application/ld+json">{json.dumps(jsonld(), separators=(",", ":"))}</script>
<style>{CSS}</style></head><body>
<!-- For agents and scripts: everything on this page is also available as structured data.
     /projects.json  every project (dates, status, sports, topics, languages, skills, links)
     /stats.json     live counters (projects built, Instagram views)
     /llms.txt       plain-text summary of the account, the person and the projects
     /advent.ics     iCalendar feed of build days and video days
     Each project has a permanent anchor: /#day-NN. schema.org JSON-LD is in <head>.
     About the author: see the footer (#about). -->
<header class="site"><div class="wrap"><a class="brand" href="#top" aria-label="{esc(BRAND['name'])}, home">{ICON['mark']}<span class="word">{esc(BRAND['name'])}</span></a>
<nav class="ibar" aria-label="Main">{ib('#calendar','cal','Calendar')}{ib('#built','hammer','Built so far')}{ib(PERSON['github'],'github','GitHub',True)}{ib(BRAND['instagram'],'insta','Videos on Instagram',True)}</nav></div></header>
<main id="top">
<section class="band" id="calendar" aria-labelledby="h1"><div class="wrap">
<div class="top"><h1 id="h1">25 sports analytics projects, one a day, built before the event they're about</h1>
<p class="lede">Every December day gets a project built the day before a real fixture, with its code, a short video and the numbers checked before they're posted. Hence the name.</p>
<div class="stats">
<div class="stat"><span class="num"><span class="odo" id="o-built" data-label="{{}} of 25 projects built">0</span><span class="unit" style="font-size:.42em;color:var(--mute);align-self:flex-end;margin-left:.2em">/ 25</span></span><span class="lbl">projects built</span></div>
<div class="stat live"><span class="num"><span class="odo" id="o-count" data-label="{{}} until the next video">00h00m00s</span></span><span class="lbl" id="l-count">until the next video</span></div>
<div class="stat"><span class="num"><span class="odo" id="o-views" data-label="{{}} Instagram views">–</span></span><span class="lbl" id="l-views">Instagram views</span></div>
</div></div>
<div class="bar"><span class="month">December 2026</span><div class="acts"><a class="btn primary" href="{esc(gcal_subscribe())}">{ICON['calplus']} Subscribe in Google Calendar</a><a class="btn" href="advent.ics">{ICON['dl']} .ics</a></div></div>
<div class="facets" id="facets" role="toolbar" aria-label="Filter projects"></div>
<p class="meta" id="f-count" aria-live="polite" style="margin:-8px 0 var(--s3)"></p>
<div class="empty" id="empty" hidden></div>
{calendar_html()}
<div class="legend"><span><i class="dot"></i>Planned</span><span><i class="dot" style="border-color:var(--acc)"></i>Built, final run pending</span><span><i class="dot" style="background:var(--acc);border-color:var(--acc)"></i>Shipped with results</span><span class="vid">{ICON['play']} Video out that day, {esc(BRAND['release_time'])}</span></div>
</div></section>
<section class="band" id="built" aria-labelledby="h-built"><div class="wrap"><h2 id="h-built">Built so far</h2><div class="feat">{''.join(feature_html(p) for p in built)}</div></div></section>
</main>
<footer class="band" id="contact"><div class="wrap">
<div class="row"><div><h2 style="margin:0">Get in touch</h2><p class="meta" style="margin:var(--s2) 0 0">{esc(PERSON['name'])} · {esc(PERSON['email'])} · {esc(PERSON['location'])} · open to {esc(PERSON['seeking'].lower())}</p></div>
<div class="links"><a class="btn primary" href="mailto:{esc(PERSON['email'])}">{ICON['mail']} Email</a><a class="btn" href="{PERSON['linkedin']}">{ICON['user']} LinkedIn</a><a class="btn" href="{BRAND['instagram']}">{ICON['insta']} Instagram</a></div></div>
<details class="about" id="about"><summary>About me {ICON['chev']}</summary>
<div class="cols"><div><p style="margin-top:0">I'm a UCD Computer Science (Data Science &amp; AI) student and IBM software engineering intern, and I run {esc(BRAND['name'])} on Instagram.</p>{jobs}{other}</div>
<div><h3>Education</h3><p>{esc(ed['degree'])}<br>{esc(ed['school'])} · {esc(ed['dates'])}<br><span class="meta">{esc(ed['notes'])}</span></p>
<h3 style="margin-top:var(--s5)">Off the laptop</h3><p>{esc(PERSON['coaching'])} Coaching taught me how to tell a player one useful number.</p>
<h3 style="margin-top:var(--s5)">Tools</h3><div>{''.join(f'<span class="tag">{esc(s)}</span>' for s in PERSON['skills'])}</div></div></div></details>
<p class="machine">Also as data: <a href="projects.json">projects.json</a> · <a href="stats.json">stats.json</a> · <a href="llms.txt">llms.txt</a> · <a href="advent.ics">advent.ics</a></p>
</div></footer>
<dialog id="dlg" aria-labelledby="d-title"><div class="dlg" id="dlg-body"></div></dialog>
<script type="application/json" id="data">{data}</script>
<script>{js}</script></body></html>"""


NOT_FOUND_JS = r"""{
const c=document.getElementById('warp'),x=c.getContext('2d'),RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
let W,H,dpr,speed=0.6,stars=[];const N=420;
const size=()=>{dpr=Math.min(2,devicePixelRatio||1);W=c.clientWidth;H=c.clientHeight;c.width=W*dpr;c.height=H*dpr;x.setTransform(dpr,0,0,dpr,0,0)};
const spawn=s=>{s.x=(Math.random()-.5)*W;s.y=(Math.random()-.5)*H;s.z=Math.random()*W;s.pz=s.z;return s};
size();for(let i=0;i<N;i++)stars.push(spawn({}));
const ink=getComputedStyle(document.body).color;
function draw(){
  x.fillStyle=getComputedStyle(document.body).backgroundColor;x.fillRect(0,0,W,H);
  for(const s of stars){s.pz=s.z;s.z-=speed*8;if(s.z<1){spawn(s);s.z=s.pz=W}
    const k=W/2,sx=s.x/s.z*k+W/2,sy=s.y/s.z*k+H/2,px=s.x/s.pz*k+W/2,py=s.y/s.pz*k+H/2;
    x.strokeStyle=s.hot?'#ff5a1f':ink;x.globalAlpha=Math.min(1,1.2-s.z/W);x.lineWidth=Math.max(.5,2.2-s.z/W*2);
    x.beginPath();x.moveTo(px,py);x.lineTo(sx,sy);x.stroke()}
  x.globalAlpha=1;if(!RM)requestAnimationFrame(draw)}
stars.forEach((s,i)=>s.hot=i%9===0);draw();addEventListener('resize',size);
document.getElementById('home').addEventListener('click',ev=>{if(RM)return;ev.preventDefault();const t0=performance.now();
  (function boost(t){speed=0.6+((t-t0)/120)**2;if(t-t0<650)requestAnimationFrame(boost);else location.href=ev.currentTarget.href})(t0)});
}"""


def not_found():
    return f"""<!DOCTYPE html><html lang="en-IE"><head>{HEAD}<title>Page not found · Cormac Kehoe</title><meta name="robots" content="noindex">
<style>{CSS}
html,body{{height:100%}}#warp{{position:fixed;inset:0;width:100%;height:100%}}
.nf{{position:relative;min-height:100%;display:grid;align-content:center;gap:var(--s4);pointer-events:none}}.nf a{{pointer-events:auto}}
.nf .num{{font-size:clamp(80px,14vw,160px);color:var(--acc)}}.nf .card{{background:var(--bg);border-radius:var(--r);padding:var(--s5);max-width:560px;display:grid;gap:var(--s3)}}</style></head>
<body><canvas id="warp" aria-hidden="true"></canvas><main class="band nf"><div class="card"><span class="num">404</span><h1>This page isn't on the fixture list</h1>
<p class="lede">The link may be from before a project was renamed. Every project has a permanent anchor such as <code>/#day-03</code>, and the full list is in <a href="/projects.json">projects.json</a>.</p>
<p><a class="btn primary" id="home" href="/">Back to all 25 projects</a></p></div></main><script>{NOT_FOUND_JS}</script></body></html>"""


def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    stats_path = OUT / "stats.json"
    if not stats_path.exists():   # the GitHub Action (scripts/sync_instagram.py) fills in Instagram later
        stats_path.write_text(json.dumps({"instagram": None, "note": "Filled by .github/workflows/instagram-stats.yml"}, indent=2))
    (OUT / "index.html").write_text(index_html())
    (OUT / "404.html").write_text(not_found())
    (OUT / "projects.json").write_text(json.dumps(projects_json(), indent=2))
    (OUT / "llms.txt").write_text(llms_txt())
    (OUT / "advent.ics").write_bytes(advent_ics(stamp).encode())
    (OUT / "favicon.svg").write_text(FAVICON)
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<url><loc>{SITE}/</loc></url><url><loc>{SITE}/projects.json</loc></url><url><loc>{SITE}/llms.txt</loc></url>"
        f"<url><loc>{SITE}/advent.ics</loc></url></urlset>\n")
    print("built:", ", ".join(sorted(p.name for p in OUT.iterdir() if p.is_file())))


if __name__ == "__main__":
    main()
