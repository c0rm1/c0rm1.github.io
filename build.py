"""Build the static site from data.py: index.html, 404.html, projects.json, llms.txt,
robots.txt, sitemap.xml, favicon.svg.  Run: python build.py

The calendar, project titles and statuses are rendered into the HTML at build time,
so agents and scripts that don't run JavaScript still read everything. JS only adds
the interactions (filters, flips, paths, drawer, liquid reveal)."""
import datetime as dt
import html
import json
import os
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
    return f"{SITE}/day-{p['day']:02d}.html" if is_live(p) else None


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
        "description": "Machine-readable index of Cormac Kehoe's December 2026 to New Year's Day sports-analytics project series. "
                       "status: planned = scheduled; built = code complete, final run pending; shipped = public with results. "
                       "Each project is built on `build` and its video goes out on `out` (the day of the real event).",
        "person": {k: PERSON[k] for k in ("name", "headline", "seeking", "email", "github", "linkedin", "location")},
        "modules": MODULES,
        "projects": [{**{k: v for k, v in p.items() if k not in ("image", "image2", "alt", "caption", "reveal", "arch") and not k.startswith("_")},
                      "architecture": f"{SITE}/assets/arch/day-{p['day']:02d}.svg" if p.get("arch") and is_live(p) else None,
                      "url": project_url(p), "live": is_live(p), "opens": f"{p['out']}T{BRAND['release_time']}", "image": f"{SITE}/{p['image']}" if p.get("image") else None,
                      "repo": p.get("repo"), "video_url": p.get("video_url"),
                      "modules": [MODULES[m] for m in p["modules"]]} for p in P],
    }


def llms_txt():
    lines = [f"# {BRAND['name']} ({BRAND['handle']}), by {PERSON['name']}", "", f"> {BRAND['tagline']} {PERSON['headline']} Looking for: {PERSON['seeking']}.", "",
             "This site is a hub for a 31-day sports-analytics project series (1 December 2026 to 1 January 2027). Day N is built on "
             "the day before the real sporting event it is about; its short video goes out on the event day. "
             f"Each project has its own page, {SITE}/day-NN.html, listing its plan, data, architecture diagram, results, demo, video and code in order. "
             f"Structured data: {SITE}/projects.json (each project has sports, topics and languages). Live counters: {SITE}/stats.json. A project's page appears when its video goes out at {BRAND['release_time']} Irish time; until then it is listed here without a link.", "",
             "## Contact", f"- Instagram: {BRAND['instagram']}", f"- Email: {PERSON['email']}", f"- GitHub: {PERSON['github']}", f"- LinkedIn: {PERSON['linkedin']}", "",
             "## Experience",
             *[f"- {e['role']}, {e['org']} ({e['dates']}): " + " ".join(e["points"]) for e in PERSON["experience"]],
             *[f"- {w['title']}, {w['org']} ({w['dates']}): {w['text']}" for w in PERSON["other_work"]],
             f"- Education: {PERSON['education']['degree']}, {PERSON['education']['school']} ({PERSON['education']['dates']})",
             "", "## Projects"]
    lines += [(f"- [{'Project 0 (the site itself)' if p['day'] == 0 else 'Day ' + str(p['day'])}: {p['title']}]({project_url(p)}){' (' + p['subtitle'] + ')' if p.get('subtitle') else ''}: " if is_live(p)
               else f"- Day {p['day']}: {p['title']}{' (' + p['subtitle'] + ')' if p.get('subtitle') else ''} (opens {p['out']} {BRAND['release_time']}): ") + f"{p['sport']}. {p['summary']} "
              f"Status: {p['status']}. Built {p['build']}, video {p['out']}." for p in P]
    lines += ["", "## Optional", f"- [Full data]({SITE}/projects.json)",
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
    return (f"Project 0 · {p['title']}" if p["day"] == 0 else f"Day {p['day']} · {p['sport']} · {p['title']}")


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
                     {"@type": "DigitalDocument", "name": "llms.txt", "url": f"{SITE}/llms.txt", "encodingFormat": "text/plain"}]},
        {"@type": "ItemList", "name": "Sports Analytics Advent 2026", "numberOfItems": len(P), "itemListElement": [
            {"@type": "ListItem", "position": p["day"], "item": {
                "@type": "CreativeWork", "name": p["title"], **({"url": project_url(p)} if is_live(p) else {}), "about": p["sports"],
                "keywords": p["topics"] + p["languages"] + p["skills"],
                "description": p["summary"], "author": {"@id": f"{SITE}/#me"}, "creativeWorkStatus": p["status"],
                "dateCreated": p["build"], "datePublished": p["out"],
                "subjectOf": {"@type": "Event", "name": p["event"]}}} for p in P]}]}


# ---------- pages ----------------------------------------------------------------------
from pages import FAVICON, HEAD, BASE_CSS as CSS, home_html, project_html, arch_svg
from venue_page import venue_html, venue_of


RELEASE = dt.time(*map(int, BRAND["release_time"].split(":")))


def now_dublin():
    """Build time in Irish time (UTC in winter). WTN_NOW=2026-12-05T10:00 previews a later day."""
    from zoneinfo import ZoneInfo
    tz = ZoneInfo("Europe/Dublin")
    o = os.environ.get("WTN_NOW")
    return dt.datetime.fromisoformat(o).replace(tzinfo=tz) if o else dt.datetime.now(tz)


def is_live(p):
    """A project's door opens when its video goes out (out date, release time). Until then it has no page."""
    from zoneinfo import ZoneInfo
    if p.get("page") is False:
        return False
    if os.environ.get("WTN_OPEN"):          # local previews only: open exactly these days, e.g. WTN_OPEN=1,2,4
        return p["day"] in {int(x) for x in os.environ["WTN_OPEN"].split(",")}
    return dt.datetime.combine(dt.date.fromisoformat(p["out"]), RELEASE, ZoneInfo("Europe/Dublin")) <= NOW


def page_name(p):
    return f"day-{p['day']:02d}.html" if is_live(p) else None


def ctx():
    stats = json.loads((OUT / "stats.json").read_text()) if (OUT / "stats.json").exists() else None
    return {"P": P, "PERSON": PERSON, "BRAND": BRAND, "TOPICS": TOPICS, "SITE": SITE, "jsonld": jsonld(),
            "subscribe": gcal_subscribe(), "href": page_name, "url": project_url, "fmt": fmt, "stats": stats,
            "arch_href": lambda p: f"assets/arch/day-{p['day']:02d}.svg" if p.get("arch") else None}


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
<p class="lede">Project pages such as <code>/day-03.html</code> appear when that day's video goes out at 09:00, so this one may not be open yet. The full list is in <a href="/projects.json">projects.json</a>.</p>
<p><a class="btn primary" id="home" href="/">Back to all 31 projects</a></p></div></main><script>{NOT_FOUND_JS}</script></body></html>"""


NOW = now_dublin()


def main():
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    stats_path = OUT / "stats.json"
    if not stats_path.exists():   # the GitHub Action (scripts/sync_instagram.py) fills in Instagram later
        stats_path.write_text(json.dumps({"instagram": None, "note": "Filled by .github/workflows/instagram-stats.yml"}, indent=2))
    c = ctx()
    (OUT / "index.html").write_text(home_html(c))
    (OUT / "assets" / "arch").mkdir(parents=True, exist_ok=True)
    for p in P:
        page = OUT / f"day-{p['day']:02d}.html"
        if not is_live(p):   # not out yet: make sure no page is published
            page.unlink(missing_ok=True)
            continue
        page.write_text(venue_html(p, c) if venue_of(p) else project_html(p, c))
        if p.get("arch"):
            (OUT / "assets" / "arch" / f"day-{p['day']:02d}.svg").write_text(arch_svg(p))
    (OUT / "404.html").write_text(not_found())
    (OUT / "projects.json").write_text(json.dumps(projects_json(), indent=2))
    (OUT / "llms.txt").write_text(llms_txt())
    (OUT / "advent.ics").unlink(missing_ok=True)
    (OUT / "favicon.svg").write_text(FAVICON)
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<url><loc>{SITE}/</loc></url><url><loc>{SITE}/projects.json</loc></url><url><loc>{SITE}/llms.txt</loc></url>"
        + "".join(f"<url><loc>{project_url(p)}</loc></url>" for p in P if is_live(p)) + "</urlset>\n")
    print("built:", ", ".join(sorted(p.name for p in OUT.iterdir() if p.is_file())))


if __name__ == "__main__":
    main()
