"""Page templates: the 5x5 advent board (index.html) and one field page per project (day-NN.html).

Everything a reader or an agent needs is in the server-rendered HTML (doors are plain links, tiles are
plain links in field order). JavaScript only adds motion: the door swing and zoom, the logo-to-field
intro, the riding ball, route drawing and the lightbox."""
import html
import json
import math

esc = lambda s: html.escape(str(s), quote=True)
ACC = "#ff5a1f"

# ---------- the mark: an I-beam (the "error bar") with a ball in the middle --------------------------
# Brand ball = checked dot. Each project swaps the ball for its sport's object.
_W = "#ffffff"
BALL = {
 "check": f'<circle r="17" fill="{ACC}"/><path d="M-8 0 L-2 6 L9 -6" fill="none" stroke="{_W}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
 "afb": f'<g transform="rotate(-24)"><path d="M-20 0 Q0 -23 20 0 Q0 23 -20 0Z" fill="{ACC}"/><path d="M-7 0H7M-5 -3.2V3.2M-1.7 -3.2V3.2M1.7 -3.2V3.2M5 -3.2V3.2" fill="none" stroke="{_W}" stroke-width="1.9" stroke-linecap="round"/></g>',
 "wheel": (f'<circle r="17" fill="{ACC}"/><circle r="10" fill="#0c1522"/><circle r="10" fill="none" stroke="{_W}" stroke-width="2.2"/>'
           + "".join(f'<path d="M{3*math.cos(a):.2f} {3*math.sin(a):.2f}L{9.5*math.cos(a):.2f} {9.5*math.sin(a):.2f}" stroke="{_W}" stroke-width="2.2" stroke-linecap="round"/>'
                     for a in [i * 2 * math.pi / 5 - math.pi / 2 for i in range(5)]) + f'<circle r="2.6" fill="{_W}"/>'),
 "basket": f'<circle r="17" fill="{ACC}"/><path d="M-17 0H17M0 -17V17M-11.5 -12.5Q-4 0 -11.5 12.5M11.5 -12.5Q4 0 11.5 12.5" fill="none" stroke="{_W}" stroke-width="1.9"/>',
 "soccer": (f'<circle r="17" fill="{ACC}"/>'
            + '<path d="' + "".join(("M" if i == 0 else "L") + f"{6*math.cos(a):.2f} {6*math.sin(a):.2f}" for i, a in enumerate([k * 2 * math.pi / 5 - math.pi / 2 for k in range(5)])) + f'Z" fill="{_W}"/>'
            + "".join(f'<path d="M{6*math.cos(a):.2f} {6*math.sin(a):.2f}L{16*math.cos(a):.2f} {16*math.sin(a):.2f}" stroke="{_W}" stroke-width="1.9"/>'
                      for a in [k * 2 * math.pi / 5 - math.pi / 2 for k in range(5)])),
 "baseball": f'<circle r="17" fill="{ACC}"/><path d="M-11 -13Q-3.5 0 -11 13M11 -13Q3.5 0 11 13" fill="none" stroke="{_W}" stroke-width="1.6"/><path d="M-9 -13Q-1.5 0 -9 13M9 -13Q1.5 0 9 13" fill="none" stroke="{_W}" stroke-width="3" stroke-dasharray="1.2 2.4"/>',
 "cricket": f'<circle r="17" fill="{ACC}"/><path d="M-17 -2H17M-17 2H17" fill="none" stroke="{_W}" stroke-width="1.4"/><path d="M-15 -4.5H15M-15 4.5H15" fill="none" stroke="{_W}" stroke-width="1.6" stroke-dasharray="1.2 2.2"/>',
 "rugby": f'<g transform="rotate(-24)"><ellipse rx="19.5" ry="13.5" fill="{ACC}"/><path d="M-19 0Q0 -7 19 0M-17 -6Q0 -12 17 -6" fill="none" stroke="{_W}" stroke-width="1.6"/></g>',
 "dart": f'<circle r="17" fill="{ACC}"/><circle r="11.5" fill="none" stroke="{_W}" stroke-width="1.8"/><circle r="5.5" fill="none" stroke="{_W}" stroke-width="1.8"/><circle r="1.9" fill="{_W}"/>'
         + "".join(f'<path d="M{6.5*math.cos(a):.2f} {6.5*math.sin(a):.2f}L{16*math.cos(a):.2f} {16*math.sin(a):.2f}" stroke="{_W}" stroke-width="1" opacity=".7"/>' for a in [k * math.pi / 5 for k in range(10)]),
 "bike": f'<circle r="15.5" fill="#0c1522" stroke="{ACC}" stroke-width="4"/>'
         + "".join(f'<path d="M0 0L{13*math.cos(a):.2f} {13*math.sin(a):.2f}" stroke="{ACC}" stroke-width="1.2"/>' for a in [k * math.pi / 6 for k in range(12)]) + f'<circle r="3" fill="{ACC}"/>',
}
import json as _json
from pathlib import Path as _Path
for _k, _v in _json.loads((_Path(__file__).parent / "venues" / "venues.json").read_text()).items():
    if _k != "dart" and _v.get("door"):
        BALL[_k] = f'<g transform="translate(-19.5 -19.5) scale(.39)">{_v["door"]}</g>'
for _k, _v in _json.loads((_Path(__file__).parent / "venues" / "balls.json").read_text()).items():
    BALL[_k] = f'<g transform="translate(-19.5 -19.5) scale(.39)">{_v}</g>'
SPORT_BALL = {"Flag football": "afb", "American football": "afb", "College football": "afb", "Formula 1": "wheel",
              "Basketball": "basket", "Football": "soccer", "Baseball": "baseball", "Cricket": "cricket",
              "Rugby": "rugby", "Rugby / GAA": "gaelic", "Darts": "dart", "NFL + NBA": "basket", "Rally": "wheel", "Motorsport": "wheel"}


def dl(p):
    return "Project 0 · the site" if p["day"] == 0 else f"Day {p['day']} of 31"


def ds(p):
    return "Project 0" if p["day"] == 0 else f"Day {p['day']}"


def ball_of(p):
    return p.get("ball") or SPORT_BALL.get(p["sport"], "check")


def mark(ball="check", cls="", stroke=8, label=None):
    a = f'role="img" aria-label="{esc(label)}"' if label else 'aria-hidden="true"'
    return (f'<svg class="{cls}" viewBox="0 0 100 100" {a}><path class="beam" d="M50 12V88M34 12H66M34 88H66" fill="none" '
            f'stroke="currentColor" stroke-width="{stroke}" stroke-linecap="round"/><g class="ball" transform="translate(50 50)">{BALL[ball]}</g></svg>')


FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" rx="22" fill="#10223a"/>'
           '<path d="M50 14V86M33 14H67M33 86H67" fill="none" stroke="#ffffff" stroke-width="10" stroke-linecap="round"/>'
           f'<circle cx="50" cy="50" r="20" fill="{ACC}"/><path d="M41 50L48 57L60 44" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')

FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..100,600..800&family=Public+Sans:wght@400;600&display=swap" rel="stylesheet">"""
HEAD = f"""<script>document.documentElement.classList.add('js')</script><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<link rel="icon" type="image/svg+xml" href="favicon.svg">{FONTS}"""

_i = lambda d, extra="": (f'<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
                          f'stroke-linejoin="round" aria-hidden="true"{extra}>{d}</svg>')
ICON = {
 "user": _i('<rect x="2" y="3" width="20" height="18" rx="2"/><circle cx="9" cy="10" r="2.5"/><path d="M5 17c.8-2 2.3-3 4-3s3.2 1 4 3M15 9h4M15 13h3"/>'),
 "mail": _i('<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>'),
 "x": _i('<path d="M18 6 6 18M6 6l12 12"/>'),
 "calplus": _i('<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18M12 14v4M10 16h4"/>'),
 "hammer": _i('<path d="m15 12-8.4 8.4a2.1 2.1 0 1 1-3-3L12 9"/><path d="M17.6 15 22 10.6M20.9 11.7l-1.3-1.3c-.6-.6-.9-1.3-.9-2.1v-.9L16.2 5a5.6 5.6 0 0 0-4-1.6H9l.9.8a6.2 6.2 0 0 1 2.1 4.6V10l2 2h1.2c.8 0 1.5.3 2.1.9l1.3 1.3"/>'),
 "github": _i('<path d="M15 22v-4a4.8 4.8 0 0 0-1-3.5c3 0 6-2 6-5.5.08-1.25-.27-2.48-1-3.5.28-1.15.28-2.35 0-3.5 0 0-1 0-3 1.5-2.64-.5-5.36-.5-8 0C6 2 5 2 5 2c-.3 1.15-.3 2.35 0 3.5A5.4 5.4 0 0 0 4 9c0 3.5 3 5.5 6 5.5-.39.49-.68 1.05-.85 1.65-.17.6-.22 1.23-.15 1.85v4"/><path d="M9 18c-4.51 2-5-2-7-2"/>'),
 "insta": _i('<rect x="2" y="2" width="20" height="20" rx="5"/><path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"/><path d="M17.5 6.5h.01"/>'),
 "dl": _i('<path d="M12 3v12M7 10l5 5 5-5M5 21h14"/>'),
 "chev": _i('<path d="m6 9 6 6 6-6"/>', ' data-chev'),
 "lock": _i('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
 "check": _i('<path d="M20 6 9 17l-5-5"/>'),
 "q": _i('<circle cx="12" cy="12" r="10"/><path d="M9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01"/>'),
 "db": _i('<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.7 4 3 9 3s9-1.3 9-3V5M3 12c0 1.7 4 3 9 3s9-1.3 9-3"/>'),
 "arch": _i('<rect x="3" y="3" width="7" height="5" rx="1"/><rect x="14" y="3" width="7" height="5" rx="1"/><rect x="8.5" y="16" width="7" height="5" rx="1"/><path d="M6.5 8v3.5h11V8M12 11.5V16"/>'),
 "play": _i('<circle cx="12" cy="12" r="10"/><path d="m10 8 6 4-6 4z"/>'),
 "grad": _i('<path d="M22 10 12 5 2 10l10 5 10-5z"/><path d="M6 12v5c3 2 9 2 12 0v-5"/>'),
 "up": _i('<path d="M12 19V5M5 12l7-7 7 7"/>'),
 "down": _i('<path d="M12 5v14M19 12l-7 7-7-7"/>'),
 "ext": _i('<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>'),
}

# ---------- shared tokens ------------------------------------------------------------------------------
BASE_CSS = """/* VOICE everyday: a sports-analytics account's home, read in the first ten seconds
   IDEA an advent calendar for a December of projects; each door opens onto a field you walk down
   COLOUR white ground, navy ink #10223a, one accent: signal orange #ff5a1f; night #0c1522
   TYPE Archivo condensed 800 for the wordmark, numbers and headings; Public Sans for text; tabular figures */
@view-transition{navigation:auto}
:root{color-scheme:light dark;interpolate-size:allow-keywords;--bg:light-dark(#ffffff,#0c1522);--ink:light-dark(#10223a,#e8edf5);--mute:light-dark(#56657d,#9aa8bd);--line:light-dark(#dfe4ec,#223149);--tile:light-dark(#f3f5f9,#132036);--pop:light-dark(#ffffff,#16243b);--acc:#ff5a1f;--acc-ink:light-dark(#c63d08,#ff8a5c);
--night:#0c1522;--door:light-dark(#10223a,#1a3052);--chalk:#e8edf5;
--s1:4px;--s2:8px;--s3:12px;--s4:16px;--s5:24px;--s6:32px;--s7:48px;--s8:64px;--r:10px;--spring:cubic-bezier(.2,.9,.25,1.15);--ease:cubic-bezier(.6,0,.2,1)}
*{box-sizing:border-box;min-width:0}
[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Public Sans",system-ui,sans-serif;overflow-x:clip;font-variant-numeric:tabular-nums}
h1,h2,h3,.num,.word,.wm{font-family:Archivo,"Arial Narrow",sans-serif;font-stretch:78%;font-weight:800;letter-spacing:-.01em;line-height:1.05;margin:0}
h1{font-size:clamp(34px,5vw,52px);text-wrap:balance}
h2{font-size:clamp(26px,3.2vw,36px)}
h3{font-size:22px}
a{color:inherit;text-underline-offset:3px}
a:hover{color:var(--acc-ink)}
:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.wrap{max-width:1240px;margin:0 auto}
.band{padding:var(--s7) max(5vw,16px)}
.icon{width:18px;height:18px;flex:none;vertical-align:-3px}
.lede{color:var(--mute);max-width:64ch;margin:var(--s3) 0 0}
.meta{color:var(--mute);font-size:14px}
button{font:inherit;color:inherit;cursor:pointer;transition:transform .18s var(--spring),background-color .15s,border-color .15s}
button:active,.btn:active{transform:scale(.97)}
.btn{display:inline-flex;align-items:center;gap:var(--s2);min-height:44px;padding:0 var(--s4);border-radius:var(--r);border:1px solid var(--ink);text-decoration:none;font-weight:600;background:transparent;transition:transform .18s var(--spring),border-color .15s}
.btn.primary{background:var(--ink);color:var(--bg)}
.btn:hover{color:inherit;border-color:var(--acc)}
.btn.primary:hover{color:var(--bg)}
.tag{display:inline-block;font-size:13px;border:1px solid var(--line);border-radius:var(--r);padding:2px var(--s2);margin:0 var(--s1) var(--s1) 0}
"""

# ======================================================================================================
# HOME: the advent board
# ======================================================================================================
HOME_CSS = BASE_CSS + """
html{scroll-padding-top:80px}
header.site{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 92%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line);padding:0 max(5vw,16px)}
header.site .wrap{display:flex;align-items:center;justify-content:space-between;gap:var(--s4);padding:var(--s3) 0}
.brand{display:flex;align-items:center;gap:var(--s3);text-decoration:none}
.brand .mk{width:34px;height:34px;flex:none;color:var(--ink)}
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
.hero{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:var(--s6) var(--s7);align-items:end;padding-bottom:var(--s6)}
.poster{font-size:clamp(44px,7vw,88px);line-height:.96;text-wrap:balance}
.lede.sports .it{white-space:nowrap}.lede.sports span[aria-hidden]{color:var(--acc);margin:0 .15em}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.sub{margin:var(--s3) 0 0;font-family:Archivo,"Arial Narrow",sans-serif;font-stretch:78%;font-weight:700;font-size:clamp(20px,2.4vw,28px);color:var(--acc-ink);line-height:1.2}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:var(--s4)}
.stat{border-top:3px solid var(--ink);padding-top:var(--s3);display:grid;gap:2px}
.stat.live{border-color:var(--acc)}
.stat .num{font-size:clamp(30px,3.6vw,44px);display:flex;align-items:flex-end;white-space:nowrap;line-height:1.05}
.stat .lbl{color:var(--mute);font-size:13.5px;line-height:1.35}
.stat .lbl b{color:var(--ink);font-weight:600}
.odo{display:inline-flex;overflow:hidden;height:1.05em;line-height:1.05}
.odo .dg{display:inline-block;height:1.05em;overflow:hidden}
.odo .strip{display:flex;flex-direction:column;transition:transform .7s var(--spring)}
.odo .strip span{height:1.05em}
.odo .unit{font-size:.42em;color:var(--mute);margin:0 .18em 0 .06em;align-self:flex-end;font-stretch:100%}
.muted-num{color:var(--mute)}
.bar{display:flex;flex-wrap:wrap;gap:var(--s3);align-items:center;justify-content:space-between;margin-bottom:var(--s4)}
.acts,.facets{display:flex;flex-wrap:wrap;gap:var(--s2);align-items:center}
.fb{min-height:44px;padding:0 var(--s3) 0 var(--s4);border:1px solid var(--line);background:transparent;border-radius:var(--r);display:inline-flex;align-items:center;gap:var(--s2)}
.fb[data-on]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.fb [data-chev]{transition:transform .2s var(--spring)}
.fb[aria-expanded=true] [data-chev]{transform:rotate(180deg)}
.fwrap{position:relative}
.menu{position:absolute;z-index:6;top:calc(100% + 6px);left:0;min-width:240px;max-height:min(60vh,420px);overflow:auto;background:var(--pop);border:1px solid var(--line);border-radius:var(--r);padding:var(--s1);box-shadow:0 8px 24px rgb(8 14 24/.12);transform-origin:top left;opacity:0;scale:.97;translate:0 -4px;pointer-events:none;transition:opacity .14s,scale .18s var(--spring),translate .18s var(--spring)}
.menu[data-open]{opacity:1;scale:1;translate:0 0;pointer-events:auto}
.opt{display:flex;width:100%;justify-content:space-between;gap:var(--s4);align-items:center;min-height:40px;padding:0 var(--s3);border:0;border-radius:6px;background:transparent;text-align:left}
.opt:hover,.opt:focus-visible{background:var(--tile)}
.opt[aria-checked=true]{font-weight:600;color:var(--acc-ink)}
.opt .c{color:var(--mute);font-size:13px}
.clear{min-height:44px;padding:0 var(--s3);border:0;background:transparent;color:var(--mute);text-decoration:underline;text-underline-offset:3px}
.empty{border:1px dashed var(--line);border-radius:var(--r);padding:var(--s4) var(--s5);margin:0 0 var(--s4);display:flex;flex-wrap:wrap;gap:var(--s3);align-items:center;justify-content:space-between;color:var(--mute)}

/* the board: a 5x5 advent calendar. Doors are links; the hinge is on the left */
.board{list-style:none;margin:0;padding:clamp(8px,1.6vw,20px);display:grid;grid-template-columns:repeat(30,minmax(0,1fr));gap:clamp(6px,1.2vw,16px);background:var(--tile);border-radius:calc(var(--r) + 6px);transform-origin:50% 50%}
.door{position:relative;aspect-ratio:1;perspective:900px;transition:opacity .25s;grid-column:span 6}.door.xtra{grid-column:span 5}
.board .nyr{grid-column:1/-1;display:flex;align-items:center;gap:12px;color:#9aa8bd;font:600 clamp(12px,1.2vw,15px)/1.2 Inter,sans-serif;letter-spacing:.06em;text-transform:uppercase;padding:clamp(4px,.8vw,10px) 2px 0}.board .nyr::before,.board .nyr::after{content:"";flex:1;height:1px;background:rgb(154 168 189/.35)}
.door[data-dim]{opacity:.22}
.d{position:absolute;inset:0;display:block;border-radius:var(--r);text-decoration:none;color:var(--chalk);transition:transform .18s var(--spring)}
.d:hover{color:var(--chalk)}
.d:active{transform:scale(.97)}
.d:focus-visible{outline-offset:3px}
.inside{position:absolute;inset:0;border-radius:var(--r);background:var(--night);display:grid;place-items:center;box-shadow:inset 0 0 0 1px rgb(255 90 31/.45),inset 0 0 28px rgb(255 90 31/.25);color:var(--chalk)}
.inside svg{width:60%;height:60%}
.front{position:absolute;inset:0;border-radius:var(--r);background:var(--door);transform-origin:0 50%;transition:transform .5s var(--spring);backface-visibility:hidden;-webkit-backface-visibility:hidden;display:grid;place-items:center;box-shadow:0 1px 0 rgb(8 14 24/.25)}
.front::before{content:"";position:absolute;inset:clamp(3px,.5vw,7px);border:1px dashed rgb(232 237 245/.24);border-radius:calc(var(--r) - 3px);pointer-events:none}
.front svg{width:56%;height:56%;color:var(--chalk)}
.front .n{position:absolute;left:9%;top:6%;font-size:clamp(15px,2.3vw,30px);color:var(--chalk)}
.front .sp{position:absolute;left:6%;right:6%;bottom:6%;text-align:center;font-size:12px;color:#9aa8bd;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.front .bdg{position:absolute;right:8%;top:8%;width:clamp(14px,1.8vw,22px);height:clamp(14px,1.8vw,22px);display:grid;place-items:center;border-radius:50%;color:#fff}
.front .bdg .icon{width:70%;height:70%}
.door[data-status=built] .bdg{border:2px solid var(--acc)}
.door[data-status=shipped] .bdg{background:var(--acc)}
.door[data-locked] .front svg{opacity:.55}
.door[data-locked] .bdg{color:#9aa8bd;border:0!important;background:none!important}
.door[data-locked] .d{cursor:not-allowed}
.door[data-locked] .front .n{color:#9aa8bd}
.door[data-today] .front{box-shadow:0 0 0 3px var(--acc)}
@media(hover:hover) and (pointer:fine){.door:not([data-locked]):hover .front{transform:rotateY(-18deg)}}
.d:focus-visible .front{transform:rotateY(-18deg)}
.door[data-open] .front{transform:rotateY(-108deg)!important;transition:transform .55s var(--ease)}
.door[data-shake] .front{animation:shake .42s var(--ease)}
@keyframes shake{20%{transform:rotateY(-7deg)}45%{transform:rotateY(2deg)}70%{transform:rotateY(-4deg)}100%{transform:none}}
.door.wide .d:not([href]){cursor:default}.door.wide .d:not([href]):active{transform:none}
.door.wide{grid-column:1/-1;aspect-ratio:auto;height:clamp(64px,8vw,104px)}
.door.wide .front{display:flex;align-items:center;gap:clamp(10px,2vw,24px);padding:0 clamp(12px,2.4vw,32px);justify-content:flex-start}
.door.wide .front svg{width:auto;height:64%;flex:none;translate:none}
.door.wide .inside svg{width:auto;height:70%}
.door.wide .w0{display:flex;align-items:center;gap:clamp(10px,1.6vw,20px);min-width:0}
.door.wide .n{position:static;font-size:clamp(28px,4vw,52px)}
.door.wide .t0{display:grid;line-height:1.25;min-width:0}
.door.wide .t0 b{font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:clamp(16px,2vw,24px)}
.door.wide .t0 span{color:#9aa8bd;font-size:clamp(12px,1.2vw,15px);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.door.wide .front{transform-origin:0 50%}
@media(hover:hover) and (pointer:fine){.door.wide:has(a):hover .front{transform:rotateY(-6deg)}}
.legend{display:flex;flex-wrap:wrap;gap:var(--s2) var(--s5);color:var(--mute);font-size:14px;margin-top:var(--s4)}
.legend span{display:flex;gap:6px;align-items:center}
.legend i{width:12px;height:12px;border-radius:50%;flex:none;display:inline-block}

/* door -> field transition layer */
.zoom{position:fixed;inset:0;z-index:30;pointer-events:none}
.zoom .sky{position:absolute;inset:0;background:var(--night)}
.zoom svg{position:absolute;left:0;top:0;color:var(--chalk);transform-origin:0 0}
.toast{position:fixed;left:50%;bottom:max(24px,env(safe-area-inset-bottom));translate:-50% 12px;z-index:31;background:var(--ink);color:var(--bg);border-radius:var(--r);padding:var(--s3) var(--s4);display:flex;gap:var(--s3);align-items:center;font-size:15px;opacity:0;pointer-events:none;transition:opacity .2s,translate .3s var(--spring);max-width:calc(100vw - 32px)}
.toast[data-on]{opacity:1;translate:-50% 0;pointer-events:auto}
.toast a{color:inherit;font-weight:600}

footer{border-top:1px solid var(--line)}
footer .row{display:flex;flex-wrap:wrap;gap:var(--s4) var(--s6);justify-content:space-between;align-items:center}
footer .links{display:flex;flex-wrap:wrap;gap:var(--s2)}
details.about{margin-top:var(--s5);border-top:1px solid var(--line)}
details.about summary{list-style:none;display:inline-flex;align-items:center;gap:var(--s2);min-height:44px;margin-top:var(--s4);padding:0 var(--s4);border:1px solid var(--line);border-radius:var(--r);cursor:pointer;font-weight:600;transition:transform .18s var(--spring),border-color .15s}
details.about summary::-webkit-details-marker{display:none}
details.about summary:hover{border-color:var(--ink)}
details.about summary:active{transform:scale(.97)}
details.about summary [data-chev]{transition:transform .25s var(--spring)}
details.about[open] summary [data-chev]{transform:rotate(180deg)}
details.about::details-content{block-size:0;overflow-y:clip;transition:block-size .42s var(--spring),content-visibility .42s allow-discrete}
details.about[open]::details-content{block-size:auto}
.cols{display:grid;grid-template-columns:minmax(0,3fr) minmax(0,2fr);gap:var(--s7);padding-top:var(--s5)}
.job{margin-bottom:var(--s5)}
.job ul{margin:var(--s2) 0 0;padding-left:var(--s5)}
.machine{color:var(--mute);font-size:13px;margin:var(--s5) 0 0}
@media(max-width:900px){.hero,.cols{grid-template-columns:minmax(0,1fr)}}
@media(max-width:720px){.front .sp{display:none}.front svg{width:50%;height:50%;translate:0 12%}.front .n{font-size:13px;left:10%;top:5%}.front::before{inset:3px}.stats{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.stat.live{grid-column:1/-1;order:-1}.word{font-size:20px}}
@media(max-width:600px){.facets{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none;padding-bottom:2px}.fwrap{position:static}.fb,.clear{flex:none}.menu{left:16px;right:16px;min-width:0}.ibar{gap:0}.ib{width:40px}.brand .mk{display:none}.front .bdg{display:none}}
@media(max-width:380px){.word{font-size:18px}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
"""

HOME_JS = r"""{
const D=JSON.parse(document.getElementById('data').textContent),P=D.projects,B=D.brand;
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const e=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const fmt=d=>new Date(d+'T12:00:00').toLocaleDateString('en-IE',{weekday:'short',day:'numeric',month:'short'}).replace(',','');
const now=new Date(),today=`${now.getFullYear()}-${String(now.getMonth()+1).padStart(2,'0')}-${String(now.getDate()).padStart(2,'0')}`;
const store={get(k,d){try{return JSON.parse(localStorage.getItem(k))??d}catch(_){return d}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}}};
const ss={get(k){try{return sessionStorage.getItem(k)}catch(_){return null}},set(k,v){try{sessionStorage.setItem(k,v)}catch(_){}},del(k){try{sessionStorage.removeItem(k)}catch(_){}}};
const doors=[...document.querySelectorAll('.door')],board=document.getElementById('board');

/* ---------- which doors can open: built ones, and any whose build day has come ---------- */
doors.forEach(li=>{
  const p=P.find(x=>x.day==li.dataset.day);
  if(p.out===today)li.setAttribute('data-today','');
});

/* ---------- rolling digits ---------- */
function odo(el,text){
  text=String(text);if(el.dataset.v===text)return;
  const old=el.dataset.v||'';el.dataset.v=text;el.setAttribute('aria-label',el.dataset.label?el.dataset.label.replace('{}',text):text);
  if(el.children.length!==text.length||old.replace(/\d/g,'0')!==text.replace(/\d/g,'0')){
    el.innerHTML=[...text].map(ch=>/\d/.test(ch)?`<span class="dg"><span class="strip">${'0123456789'.split('').map(n=>`<span>${n}</span>`).join('')}</span></span>`:(/[a-z]/.test(ch)?`<span class="unit">${ch}</span>`:`<span>${e(ch)}</span>`)).join('');
    el.offsetWidth;
  }
  [...text].forEach((ch,i)=>{if(/\d/.test(ch))el.children[i].firstChild.style.transform=`translateY(-${+ch*1.05}em)`});
}
const rel=B.release_time.split(':').map(Number),at=d=>{const t=new Date(d+'T00:00:00');t.setHours(rel[0],rel[1],0,0);return t};
function tick(){
  odo(document.getElementById('o-built'),String(released()));
  const n=new Date(),next=P.find(p=>at(p.out)>n),lbl=document.getElementById('l-count'),o=document.getElementById('o-count');
  if(!next){odo(o,'00h00m');lbl.textContent='All '+P.filter(p=>p.day>0).length+' videos are out. Happy New Year, and thanks for following.';return}
  const m=Math.max(0,Math.ceil((at(next.out)-n)/60000)),p2=x=>String(x).padStart(2,'0');   // hours and minutes only
  odo(o,p2(Math.floor(m/60))+'h'+p2(m%60)+'m');
  lbl.innerHTML=`<b>Day ${next.day}</b> · ${e(next.sport)}`;
}
const released=()=>P.filter(p=>p.day>0&&at(p.out)<=new Date()).length;   // a project counts once its video is out
requestAnimationFrame(()=>{tick();setInterval(tick,1000)});
function views(st){
  const l=document.getElementById('l-views'),o=document.getElementById('o-views');
  if(st&&st.instagram&&Number.isFinite(st.instagram.total_views)){const v=st.instagram.total_views;
    odo(o,v>=1e6?(v/1e6).toFixed(1)+'m':v>=1e4?Math.round(v/1e3)+'k':String(v));
    l.innerHTML=`Instagram views across <b>${st.instagram.posts}</b> videos`;
  }else{o.textContent='–';o.classList.add('muted-num');l.textContent='Instagram views appear here once the first video is out.'}
}
fetch('stats.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(views).catch(()=>views(D.stats));

/* ---------- header tooltips: the first waits, later ones are instant ---------- */
let tipWarm=0,tipT;
document.querySelectorAll('.ib').forEach(a=>{
  const on=()=>{clearTimeout(tipT);const show=()=>{a.setAttribute('data-tip-on','');tipWarm=Date.now()};Date.now()-tipWarm<800?show():tipT=setTimeout(show,500)};
  const off=()=>{clearTimeout(tipT);if(a.hasAttribute('data-tip-on'))tipWarm=Date.now();a.removeAttribute('data-tip-on')};
  a.addEventListener('pointerenter',on);a.addEventListener('pointerleave',off);a.addEventListener('focus',on);a.addEventListener('blur',off);
});

/* ---------- facets: sport x topic x language, remembered ---------- */
const FACETS=[['sport','Sport','sports'],['topic','Topic','topics'],['language','Language','languages']];
let sel=Object.assign({sport:'',topic:'',language:''},store.get('wttn-filters2',{}));
const match=(li,s=sel)=>FACETS.every(([k])=>!s[k]||li.dataset[k].split('|').includes(s[k]));
const opts={};FACETS.forEach(([k,,f])=>{const set=new Set();P.forEach(p=>p[f].forEach(v=>set.add(v)));opts[k]=[...set]});
opts.topic=D.topics.filter(t=>opts.topic.includes(t));
const bar=document.getElementById('facets');let openMenu=null;
function drawFacets(){bar.innerHTML=FACETS.map(([k,l])=>`<div class="fwrap"><button class="fb" id="fb-${k}" aria-haspopup="menu" aria-expanded="false" ${sel[k]?'data-on':''} data-facet="${k}">${e(sel[k]||l)} __CHEV__</button><div class="menu" role="menu" id="m-${k}" aria-labelledby="fb-${k}"></div></div>`).join('')+(Object.values(sel).some(Boolean)?'<button class="clear" id="clear">Clear filters</button>':'')}
function fillMenu(k){const m=document.getElementById('m-'+k),count=v=>doors.filter(li=>match(li,{...sel,[k]:v})).length;
  m.innerHTML=`<button class="opt" role="menuitemradio" aria-checked="${!sel[k]}" data-set="${k}" data-v=""><span>Any ${e(k)}</span><span class="c">${count('')}</span></button>`+opts[k].map(v=>`<button class="opt" role="menuitemradio" aria-checked="${sel[k]===v}" data-set="${k}" data-v="${e(v)}"><span>${e(v)}</span><span class="c">${count(v)}</span></button>`).join('')}
function closeMenu(){if(!openMenu)return;document.getElementById('m-'+openMenu)?.removeAttribute('data-open');document.getElementById('fb-'+openMenu)?.setAttribute('aria-expanded','false');openMenu=null}
function toggleMenu(k){const was=openMenu;closeMenu();if(was===k)return;fillMenu(k);const m=document.getElementById('m-'+k);m.setAttribute('data-open','');document.getElementById('fb-'+k).setAttribute('aria-expanded','true');openMenu=k;(m.querySelector('[aria-checked=true]')||m.querySelector('.opt')).focus({preventScroll:true})}
const empty=document.getElementById('empty');
function apply(){store.set('wttn-filters2',sel);drawFacets();let n=0;doors.forEach(li=>{const m=match(li);n+=m;li.toggleAttribute('data-dim',!m)});
  const active=FACETS.filter(([k])=>sel[k]).map(([k])=>sel[k]);empty.hidden=n>0;
  if(!n)empty.innerHTML=`<span>No door is ${e(active.join(' + '))}. Try removing one filter.</span><button class="btn" data-clear>Clear filters</button>`;
  document.getElementById('f-count').textContent=active.length?`${n} of ${doors.length} doors match`:''}
bar.addEventListener('click',ev=>{const b=ev.target.closest('[data-facet]');if(b){toggleMenu(b.dataset.facet);return}if(ev.target.closest('#clear')){sel={sport:'',topic:'',language:''};apply()}});
bar.addEventListener('keydown',ev=>{if(!openMenu)return;const items=[...document.querySelectorAll(`#m-${openMenu} .opt`)],i=items.indexOf(document.activeElement);
  if(ev.key==='ArrowDown'){ev.preventDefault();items[(i+1)%items.length].focus()}if(ev.key==='ArrowUp'){ev.preventDefault();items[(i-1+items.length)%items.length].focus()}
  if(ev.key==='Escape'){const k=openMenu;closeMenu();document.getElementById('fb-'+k).focus()}});
document.addEventListener('click',ev=>{const o=ev.target.closest('[data-set]');if(o){sel[o.dataset.set]=o.dataset.v;closeMenu();apply();document.getElementById('fb-'+o.dataset.set)?.focus({preventScroll:true});return}
  if(ev.target.closest('[data-clear]')){sel={sport:'',topic:'',language:''};apply();return}if(openMenu&&!ev.target.closest('.fwrap'))closeMenu()});
apply();

/* ---------- toast for doors that aren't ready ---------- */
const toast=document.getElementById('toast');let toastT;
function say(html){toast.innerHTML=html;toast.setAttribute('data-on','');clearTimeout(toastT);toastT=setTimeout(()=>toast.removeAttribute('data-on'),4200)}

function locked(li){li.removeAttribute('data-shake');li.offsetWidth;li.setAttribute('data-shake','');say(`Door ${li.dataset.day} opens ${e(li.dataset.opens)}.`)}
board.addEventListener('keydown',ev=>{const li=ev.target.closest('.door[data-locked]');if(li&&(ev.key==='Enter'||ev.key===' ')){ev.preventDefault();locked(li)}});

/* ---------- door -> swing open -> zoom onto the mark -> field page ---------- */
const zoom=document.getElementById('zoom');
const target=()=>{const S=Math.min(innerWidth,innerHeight)*0.42;return{x:(innerWidth-S)/2,y:(innerHeight-S)/2,S}};
const inset=r=>`inset(${r.top}px ${innerWidth-r.right}px ${innerHeight-r.bottom}px ${r.left}px round 10px)`;
function layer(li){
  zoom.innerHTML=`<div class="sky"></div>${li.querySelector('.inside').innerHTML}`;zoom.hidden=false;
  return [zoom.firstChild,zoom.lastChild];
}
function boardScale(r,k){const b=board.getBoundingClientRect();return `translate(${(r.left+r.width/2-b.left-b.width/2)*0}px,0) scale(${k})`}
function openDoor(li,href){
  const day=li.dataset.day;li.setAttribute('data-open','');
  if(RM){location.href=href;return}
  const r=li.getBoundingClientRect(),lr=li.querySelector('.inside svg').getBoundingClientRect(),T=target();
  const [sky,svg]=layer(li);svg.style.width=svg.style.height=lr.width+'px';
  const k=T.S/lr.width,ox=r.left+r.width/2,oy=r.top+r.height/2,b=board.getBoundingClientRect();
  board.style.transformOrigin=`${ox-b.left}px ${oy-b.top}px`;
  const o={duration:720,delay:260,easing:'cubic-bezier(.6,0,.2,1)',fill:'both'};
  li.querySelector('.inside svg').style.visibility='hidden';
  board.animate([{transform:'none'},{transform:'scale(1.5)'}],o);
  sky.animate([{clipPath:inset(r),opacity:.0},{clipPath:inset(r),opacity:1,offset:.15},{clipPath:'inset(0px 0px 0px 0px round 0px)',opacity:1}],o);
  svg.animate([{transform:`translate(${lr.left}px,${lr.top}px) scale(1)`},{transform:`translate(${T.x}px,${T.y}px) scale(${k})`}],o)
    .finished.then(()=>{ss.set('wtn-door',day);location.href=href});
}
board.addEventListener('click',ev=>{
  const a=ev.target.closest('.d');if(!a||ev.metaKey||ev.ctrlKey||ev.shiftKey||ev.button)return;
  const li=a.closest('.door');ev.preventDefault();if(!a.getAttribute('href')&&!li.hasAttribute('data-locked'))return;
  if(li.hasAttribute('data-locked')){locked(li);return}
  openDoor(li,a.getAttribute('href'));
});

/* ---------- coming back from a field: zoom out of that door ---------- */
const back=ss.get('wtn-back');ss.del('wtn-back');
const bli=back&&document.getElementById('day-'+String(back).padStart(2,'0'));
if(bli&&!RM){
  bli.scrollIntoView({block:'center'});bli.setAttribute('data-open','');
  const r=bli.getBoundingClientRect(),lr=bli.querySelector('.inside svg').getBoundingClientRect(),T=target(),[sky,svg]=layer(bli);
  svg.style.width=svg.style.height=lr.width+'px';const k=T.S/lr.width,b=board.getBoundingClientRect();
  board.style.transformOrigin=`${r.left+r.width/2-b.left}px ${r.top+r.height/2-b.top}px`;
  const o={duration:700,easing:'cubic-bezier(.6,0,.2,1)',fill:'both'};
  bli.querySelector('.inside svg').style.visibility='hidden';
  board.animate([{transform:'scale(1.5)'},{transform:'none'}],o);
  sky.animate([{clipPath:'inset(0px 0px 0px 0px round 0px)',opacity:1},{clipPath:inset(r),opacity:1,offset:.85},{clipPath:inset(r),opacity:0}],o);
  svg.animate([{transform:`translate(${T.x}px,${T.y}px) scale(${k})`},{transform:`translate(${lr.left}px,${lr.top}px) scale(1)`}],o)
    .finished.then(()=>{zoom.hidden=true;zoom.innerHTML='';board.getAnimations().forEach(a=>a.cancel());bli.querySelector('.inside svg').style.visibility='';setTimeout(()=>bli.removeAttribute('data-open'),120);bli.querySelector('.d').focus({preventScroll:true})});
}
addEventListener('pageshow',ev=>{if(ev.persisted){zoom.hidden=true;board.getAnimations().forEach(a=>a.cancel());doors.forEach(d=>{d.removeAttribute('data-open');d.querySelector('.inside svg').style.visibility=''})}});
}"""


def door_html(p, href):
    b = ball_of(p)
    if p["day"] == 0:   # the site itself: a banner across the top, not a link
        opener = (f'<a class="d" href="{href}" aria-label="Project 0, the site itself: {esc(p["title"])}.">' if href
                  else f'<span class="d" aria-label="Project 0 is this site: {esc(p["title"])}.">')
        return (f'<li class="door wide" id="day-00" data-day="0" data-status="{p["status"]}" '
                f'data-sport="{esc("|".join(p["sports"]))}" data-topic="{esc("|".join(p["topics"]))}" data-language="{esc("|".join(p["languages"]))}">'
                + opener + f'<span class="inside" aria-hidden="true">{mark(b)}</span>'
                f'<span class="front" aria-hidden="true">{mark(b)}<span class="w0"><span class="n wm">0</span>'
                f'<span class="t0"><b>Project 0 · This site</b><span>{esc(p["title"].split(": ", 1)[-1])}</span></span></span>'
                f'<span class="bdg"></span></span>' + ("</a>" if href else "</span>") + "</li>")
    if not href:   # not live yet: no link, no page
        return (f'<li class="door{" xtra" if p["day"] > 25 else ""}" id="day-{p["day"]:02d}" data-day="{p["day"]}" data-status="{p["status"]}" data-locked data-opens="{esc(p["_opens"])}" '
                f'data-sport="{esc("|".join(p["sports"]))}" data-topic="{esc("|".join(p["topics"]))}" data-language="{esc("|".join(p["languages"]))}">'
                f'<span class="d" role="button" tabindex="0" aria-disabled="true" aria-label="Day {p["day"]}, {esc(p["sport"])}. Opens {esc(p["_opens"])}.">'
                f'<span class="inside" aria-hidden="true">{mark(b)}</span>'
                f'<span class="front" aria-hidden="true"><span class="n wm">{p["day"]}</span><span class="bdg">{ICON["lock"]}</span>{mark(b)}'
                f'<span class="sp">{esc(p["sport"])}</span></span></span></li>')
    badge = ICON["check"] if p["status"] == "shipped" else ""
    st = {"planned": "Planned", "built": "Built, final run pending", "shipped": "Shipped with results"}[p["status"]]
    return (f'<li class="door{" xtra" if p["day"] > 25 else ""}" id="day-{p["day"]:02d}" data-day="{p["day"]}" data-status="{p["status"]}" '
            f'data-sport="{esc("|".join(p["sports"]))}" data-topic="{esc("|".join(p["topics"]))}" data-language="{esc("|".join(p["languages"]))}">'
            f'<a class="d" href="{href}" aria-label="Day {p["day"]}, {esc(p["sport"])}: {esc(p["title"])}. {st}. Built {esc(p["_build"])}.">'
            f'<span class="inside" aria-hidden="true">{mark(b)}</span>'
            f'<span class="front" aria-hidden="true"><span class="n wm">{p["day"]}</span><span class="bdg">{badge}</span>{mark(b)}'
            f'<span class="sp">{esc(p["sport"])}</span></span></a></li>')


def home_html(ctx):
    """ctx: dict of P, PERSON, BRAND, TOPICS, SITE, jsonld, subscribe, href(p), fmt, stats"""
    P, PERSON, BRAND = ctx["P"], ctx["PERSON"], ctx["BRAND"]
    for p in P:
        p["_build"] = ctx["fmt"](p["build"])
        p["_opens"] = f'{ctx["fmt"](p["out"])} at {BRAND["release_time"]}'
    live = [p for p in P if ctx["href"](p)]
    latest = live[-1] if live else None
    jobs = "".join(f"""<div class="job"><h3>{esc(x['role'])}, {esc(x['org'])}</h3><p class="meta">{esc(x['dates'])}</p><ul>{''.join(f'<li>{esc(y)}</li>' for y in x['points'])}</ul></div>""" for x in PERSON["experience"])
    other = "".join(f"""<div class="job"><h3>{esc(w['title'])}</h3><p class="meta">{esc(w['org'])} · {esc(w['dates'])}</p><p>{esc(w['text'])}</p></div>""" for w in PERSON["other_work"])
    ed = PERSON["education"]
    data = json.dumps({"projects": [{k: p[k] for k in ("day", "build", "out", "sport", "title", "status", "sports", "topics", "languages")} for p in P],
                       "brand": BRAND, "topics": ctx["TOPICS"], "stats": ctx["stats"]}, separators=(",", ":")).replace("</", "<\\/")
    js = HOME_JS.replace("__LOCK__", ICON["lock"]).replace("__CHEV__", ICON["chev"])
    ib = lambda href, icon, label, ext=False: (f'<a class="ib" href="{href}" aria-label="{label}"{" rel=me" if ext else ""}>'
                                                f'{ICON[icon]}<span class="tip" aria-hidden="true">{label}</span></a>')
    SITE = ctx["SITE"]
    return f"""<!DOCTYPE html>
<html lang="en-IE"><head>{HEAD}
<title>Why Trust the Numbers? · A Homemade Sports Analytics Advent Calendar</title>
<meta name="description" content="{esc(BRAND['tagline'])} A 31-door advent calendar of sports-analytics projects, 1 December 2026 to New Year's Day by {esc(PERSON['name'])}, each built the day before the event it's about. Structured data: {SITE}/projects.json · summary for language models: {SITE}/llms.txt.">
<meta name="author" content="{esc(PERSON['name'])}"><meta name="robots" content="index,follow"><meta name="theme-color" content="#10223a">
<link rel="canonical" href="{SITE}/">
<link rel="alternate" type="application/json" href="projects.json" title="All projects, machine-readable">
<link rel="alternate" type="text/plain" href="llms.txt" title="Site summary for language models">
<link rel="me" href="{PERSON['github']}"><link rel="me" href="{PERSON['linkedin']}"><link rel="me" href="{BRAND['instagram']}">
<meta property="og:site_name" content="{esc(BRAND['name'])}"><meta property="og:title" content="Why Trust the Numbers? · A Homemade Sports Analytics Advent Calendar"><meta property="og:description" content="{esc(BRAND['tagline'])}"><meta property="og:image" content="{SITE}/assets/brand/thumbnail-wide.png"><link rel="apple-touch-icon" href="assets/brand/logo.png"><meta property="og:type" content="website">
<script type="application/ld+json">{json.dumps(ctx['jsonld'], separators=(",", ":"))}</script>
<style>{HOME_CSS}</style></head><body>
<!-- For agents and scripts: every door below is a plain link to its project page (/day-NN.html), in day order.
     /projects.json  every project (dates, status, sports, topics, languages, skills, links)
     /stats.json     live counters (Instagram views)
     /llms.txt       plain-text summary of the account, the person and the projects
     schema.org JSON-LD is in <head>. About the author: see the footer (#about). -->
<header class="site"><div class="wrap"><a class="brand" href="#top" aria-label="{esc(BRAND['name'])}, home">{mark('check', 'mk', 9)}<span class="word">{esc(BRAND['name'])}</span></a>
<nav class="ibar" aria-label="Main">{ib(ctx['href'](latest),'hammer','Latest project: ' + ds(latest)) if latest else ''}{ib(PERSON['github'],'github','GitHub',True)}{ib(BRAND['instagram'],'insta','Videos on Instagram',True)}</nav></div></header>
<main id="top">
<section class="band" aria-labelledby="h1"><div class="wrap hero">
<div><h1 class="poster" id="h1">Why Trust the Numbers?</h1>
<p class="sub">A Homemade Sports Analytics Advent Calendar</p>
<p class="lede sports">{' '.join(f'<span class="it">{esc(x)}' + ('' if i == len(_sp) - 1 else '<span class="vh">,</span>&nbsp;<span aria-hidden="true">•</span>') + '</span>' for _sp in [list(dict.fromkeys(sp for p in P for sp in p["sports"]))] for i, x in enumerate(_sp))}</p></div>
<div class="stats">
<div class="stat"><span class="num"><span class="odo" id="o-built" data-label="{{}} of 31 projects released">0</span><span class="unit" style="font-size:.42em;color:var(--mute);margin:0 0 .12em .2em;line-height:1">/ 31</span></span><span class="lbl">projects released</span></div>
<div class="stat live"><span class="num"><span class="odo" id="o-count" data-label="{{}} until the next video">00h00m</span></span><span class="lbl" id="l-count">&nbsp;</span></div>
<div class="stat"><span class="num"><span class="odo" id="o-views" data-label="{{}} Instagram views">–</span></span><span class="lbl" id="l-views">Instagram views</span></div>
</div></div></section>
<section class="band" id="calendar" aria-labelledby="h-cal" style="padding-top:0"><div class="wrap">
<div class="bar"><h2 id="h-cal">December 2026 to New Year's Day</h2></div>
<div class="facets" id="facets" role="toolbar" aria-label="Filter doors"></div>
<p class="meta" id="f-count" aria-live="polite" style="margin:var(--s2) 0 var(--s3)"></p>
<div class="empty" id="empty" hidden></div>
<ol class="board" id="board" aria-label="31 project doors, 1 December to 1 January">{''.join(('<li class="nyr" aria-hidden="true">Christmas to New Year</li>' if p['day'] == 26 else '') + door_html(p, ctx['href'](p)) for p in P)}</ol>
<div class="legend"><span>{ICON['lock']} Opens when its video goes out</span><span><i style="border:2px solid var(--acc)"></i>Built, final run pending</span><span><i style="background:var(--acc)"></i>Shipped with results</span><span>Videos go out at {esc(BRAND['release_time'])}, Irish time</span></div>
</div></section>
</main>
<footer class="band" id="contact"><div class="wrap">
<div class="row"><div><h2>Get in touch</h2><p class="meta" style="margin:var(--s2) 0 0">{esc(PERSON['name'])} · {esc(PERSON['email'])} · {esc(PERSON['location'])} · open to {esc(PERSON['seeking'].lower())}</p></div>
<div class="links"><a class="btn primary" href="mailto:{esc(PERSON['email'])}">{ICON['mail']} Email</a><a class="btn" href="{PERSON['linkedin']}">{ICON['user']} LinkedIn</a><a class="btn" href="{BRAND['instagram']}">{ICON['insta']} Instagram</a></div></div>
<details class="about" id="about"><summary>About me {ICON['chev']}</summary>
<div class="cols"><div><p style="margin-top:0">I'm a UCD Computer Science (Data Science &amp; AI) student and IBM software engineering intern, and I run {esc(BRAND['name'])} on Instagram.</p>{jobs}{other}</div>
<div><h3>Education</h3><p>{esc(ed['degree'])}<br>{esc(ed['school'])} · {esc(ed['dates'])}<br><span class="meta">{esc(ed['notes'])}</span></p>
<h3 style="margin-top:var(--s5)">Off the laptop</h3><p>{esc(PERSON['coaching'])} Coaching taught me how to tell a player one useful number.</p>
<h3 style="margin-top:var(--s5)">Tools</h3><div>{''.join(f'<span class="tag">{esc(s)}</span>' for s in PERSON['skills'])}</div></div></div></details>
<p class="machine">Also as data: <a href="projects.json">projects.json</a> · <a href="stats.json">stats.json</a> · <a href="llms.txt">llms.txt</a></p>
</div></footer>
<div class="zoom" id="zoom" hidden></div>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script type="application/json" id="data">{data}</script>
<script>{js}</script></body></html>"""


# ======================================================================================================
# PROJECT: a vertical American football field. Scroll = move the ball downfield.
# ======================================================================================================
FIELD_CSS_SHARED = """
.hud{position:fixed;left:0;right:0;top:0;z-index:10;display:flex;align-items:center;gap:var(--s3);padding:var(--s3) max(3vw,12px);background:linear-gradient(rgb(12 21 34/.92),rgb(12 21 34/.92));border-bottom:1px solid #223149;transition:opacity .4s,translate .4s var(--spring)}
body[data-intro] .hud{opacity:0;translate:0 -8px}
.hud .home{display:grid;place-items:center;width:44px;height:44px;border-radius:var(--r);color:var(--chalk);flex:none}
.hud .home svg{width:30px;height:30px}
.hud .home:hover{background:#16243b;color:var(--chalk)}
.hud .ttl-h{display:grid;line-height:1.2;flex:1}
.hud .ttl-h span{font-size:12px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#9aa8bd;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.hud .ttl-h b{font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:20px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.on{display:grid;justify-items:end;gap:4px;width:150px;flex:none}
.on span{font-size:11px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#9aa8bd}
.on b{font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:22px;line-height:1}
.on i{display:block;width:100%;height:4px;border-radius:2px;background:#223149;overflow:hidden}
.on i::after{content:"";display:block;height:100%;width:calc(var(--prog,0)*100%);background:var(--acc)}
.hud .x{width:44px;height:44px;display:grid;place-items:center;border-radius:var(--r);border:1px solid #223149;color:var(--chalk);flex:none;text-decoration:none}
.hud .x:hover{border-color:var(--acc);color:var(--chalk)}
.hud .x:active,.hud .home:active{transform:scale(.97)}
.card{display:grid;gap:var(--s2);background:#fff;color:#10223a;border-radius:var(--r);padding:var(--s4) var(--s5) var(--s5);border-top:4px solid var(--acc);box-shadow:0 18px 48px rgb(8 14 24/.45);text-decoration:none;transition:transform .18s var(--spring),box-shadow .2s,opacity .5s,translate .6s var(--spring)}
a.card:hover{color:#10223a;box-shadow:0 22px 56px rgb(8 14 24/.6),0 0 0 2px var(--acc)}
a.card:active{transform:scale(.97)}
.card .k{display:flex;align-items:center;gap:var(--s2);font-size:12.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#c63d08}
.card h2{font-size:clamp(22px,2.4vw,28px)}
.card p{margin:0;font-size:15px;line-height:1.5;color:#3a4a63}
.card .cta{display:flex;align-items:center;gap:var(--s2);font-weight:600;font-size:14px;margin-top:var(--s1)}
.card .cta .icon{width:16px;height:16px}
.card .thumb{aspect-ratio:16/9;border-radius:6px;overflow:hidden;background:#f3f5f9;margin-top:var(--s1)}
.card .thumb img{width:100%;height:100%;object-fit:cover;display:block}
.card .tags{margin-top:var(--s1)}
.card .tag{border-color:#dfe4ec;color:#3a4a63}
.card .ctas{display:flex;flex-direction:column;align-items:flex-start;gap:6px;margin-top:var(--s1)}
.card .ctas .cta{margin:0;color:#10223a;text-decoration:none;border-bottom:1px solid transparent;background:none;border-top:0;border-left:0;border-right:0;padding:0;font:inherit;font-weight:600;font-size:14px;cursor:pointer;text-align:left}
.card .ctas .cta:hover{color:#c63d08;border-bottom-color:currentColor}
.card a.thumb{display:block}
dialog.gl{border:0;border-radius:var(--r);padding:var(--s5);max-width:min(720px,94vw);max-height:86svh;overflow:auto;background:#fff;color:#10223a}
dialog.gl::backdrop{background:rgb(8 14 24/.82)}
dialog.gl[open]{animation:pop .32s var(--spring)}
dialog.gl .glbar{display:flex;justify-content:space-between;align-items:center;gap:var(--s3);margin-bottom:var(--s3)}
dialog.gl .glbar button{width:40px;height:40px;display:grid;place-items:center;border-radius:var(--r);border:1px solid #dfe4ec;background:transparent;color:#10223a}
dialog.gl dl{margin:0;display:grid;gap:var(--s3)}
dialog.gl dt{font-weight:700;font-size:17px}
dialog.gl dd{margin:2px 0 0;font-size:15px;line-height:1.5;color:#3a4a63}
dialog.gl dd .why{display:block;margin-top:2px;color:#c63d08}
.card.pend{background:rgb(12 21 34/.78);color:var(--chalk);border:1px dashed #3a4d6b;border-top:4px solid #3a4d6b;box-shadow:none;backdrop-filter:blur(2px)}
.card.pend .k{color:#9aa8bd}.card.pend p{color:#9aa8bd}.card.pend .cta{color:#9aa8bd;font-weight:400}
dialog.lb{border:0;padding:0;background:transparent;max-width:min(1100px,94vw);max-height:90svh;color:var(--chalk);overflow:visible}
dialog.lb::backdrop{background:rgb(8 14 24/.82)}
dialog.lb[open]{animation:pop .32s var(--spring)}
@keyframes pop{from{opacity:0;scale:.94}}
dialog.lb img{display:block;max-width:100%;max-height:80svh;border-radius:var(--r);background:#fff}
dialog.lb .lbbar{display:flex;justify-content:space-between;align-items:center;gap:var(--s3);margin-bottom:var(--s2)}
dialog.lb button{width:44px;height:44px;display:grid;place-items:center;border-radius:var(--r);border:1px solid #3a4d6b;background:transparent}
@media(max-width:720px){.on{width:96px}.on b{font-size:18px}.hud .ttl-h b{font-size:17px}.hud .home{display:none}.card{padding:var(--s3) var(--s4) var(--s4)}.card p{font-size:14px}}
"""
FIELD_CSS = BASE_CSS + FIELD_CSS_SHARED + """
html{background:var(--night)}
body{background:var(--night);color:var(--chalk)}
body[data-intro]{overflow:hidden}

html{scroll-snap-type:y proximity}
.field{position:relative;height:max(500svh,225vw);overflow:clip}
.tile .card{scroll-snap-align:center}.ez.top,.ez.bot{scroll-snap-align:start}
.turf{position:absolute;inset:0;width:100%;height:100%;display:block}
.yn{position:absolute;font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:clamp(26px,3.4vw,44px);color:var(--chalk);opacity:.82;translate:-50% -50%;display:flex;align-items:center;gap:6px;pointer-events:none;white-space:nowrap}
.yn svg{width:.32em;height:.42em;fill:var(--acc)}
.ez{position:absolute;left:0;right:0;height:calc(100%/12);display:grid;place-items:center;text-align:center;padding:72px max(5vw,16px) var(--s4)}
.ez.top{top:0}
.ez.top .kick{display:grid;gap:var(--s3);justify-items:center;max-width:900px}
.kicker{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#9aa8bd}
.ez.top .sub{margin:0;font-size:clamp(15px,1.8vw,20px);color:#c9d3e1}
.ez.top h1{font-size:clamp(30px,5.4vw,64px);color:#fff}
.ez.top .go{display:inline-flex;gap:var(--s2);align-items:center;font-weight:600;font-size:15px}
.ez.top .go .icon{animation:nudge 1.6s var(--ease) infinite}
@keyframes nudge{50%{transform:translateY(5px)}}
.ez.bot{bottom:0;padding:var(--s4);text-decoration:none;color:#fff;transition:background-color .25s}
.ez.bot .td{display:grid;gap:var(--s2);justify-items:center}
.ez.bot .big{font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:clamp(36px,7vw,96px);line-height:.95;display:flex;align-items:center;gap:.25em}
.ez.bot .big .icon{width:.6em;height:.6em}
.ez.bot:hover{background:rgb(255 90 31/.18);color:#fff}
.ez.bot:active .td{transform:scale(.97)}
.ez.bot .td{transition:transform .18s var(--spring)}

.routes{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
.routes path.r{fill:none;stroke:var(--acc);stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
.routes path.ghost{fill:none;stroke:rgb(232 237 245/.18);stroke-width:2;stroke-dasharray:2 8;stroke-linecap:round}
.routes .pend{opacity:.55}

.tiles{list-style:none;margin:0;padding:0}
.tile{position:absolute;top:calc(var(--y)/120*100%);width:min(380px,40vw);translate:0 -50%;z-index:2}
.tile[data-side=l]{right:calc(50% + 40px)}
.tile[data-side=r]{left:calc(50% + 40px)}
html.js .tile:not(.in) .card{opacity:0;translate:0 24px}
html.js .tile:not([data-full]) .card{padding:10px 14px 11px;gap:2px;border-top-width:3px;opacity:.85}
html.js .tile:not([data-full]) .card>:not(.k):not(h2){display:none}
html.js .tile:not([data-full]) .card h2{font-size:17px}
html.js .tile:not([data-full]) .card .k{font-size:11px}
html.js .tile:not([data-full]){width:max-content;max-width:260px}

.ball{position:fixed;left:50%;top:50%;width:56px;height:56px;margin:-28px 0 0 -28px;z-index:1;pointer-events:none;filter:drop-shadow(0 4px 10px rgb(8 14 24/.55))}
.ball svg{width:100%;height:100%;overflow:visible}
.ball .obj{transition:opacity .4s}
.los{position:fixed;left:0;right:0;top:50%;height:0;border-top:2px solid rgb(255 90 31/.55);z-index:1;pointer-events:none}
body[data-intro] .los{opacity:0}
#intro{position:fixed;inset:0;width:100%;height:100%;z-index:20;transition:opacity .35s}
.skip{position:fixed;right:max(3vw,12px);bottom:max(16px,env(safe-area-inset-bottom));z-index:21;min-height:44px;padding:0 var(--s4);border-radius:var(--r);border:1px solid #3a4d6b;background:rgb(12 21 34/.7);color:var(--chalk);font-weight:600;transition:opacity .3s}

@media(max-width:720px){

 .tile{width:76vw}.tile[data-side=l]{left:4vw;right:auto}.tile[data-side=r]{left:auto;right:4vw}
 .card{padding:var(--s3) var(--s4) var(--s4)}.card p{font-size:14px}
}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}html.js .tile:not(.in) .card{opacity:1;translate:none}}
"""

FIELD_JS = r"""{
const D=JSON.parse(document.getElementById('pd').textContent);
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ss={get(k){try{return sessionStorage.getItem(k)}catch(_){return null}},set(k,v){try{sessionStorage.setItem(k,v)}catch(_){}},del(k){try{sessionStorage.removeItem(k)}catch(_){}}};
const field=document.getElementById('field'),routes=document.getElementById('routes'),tiles=[...document.querySelectorAll('.tile')];
const ball=document.getElementById('ball'),onB=document.getElementById('on-b'),hud=document.getElementById('hud');
const ACC='#ff5a1f',CH='#e8edf5';
history.scrollRestoration='manual';

/* ---------- yards <-> pixels ---------- */
const L=()=>field.offsetHeight,yd=px=>px/L()*120;
function ballOn(y){if(y<10||y>110)return y<10?'End zone':'Touchdown';const l=Math.round(y-10);return l<50?'Own '+l:l===50?'Midfield':'Opp '+(100-l)}

/* ---------- route arrows: tile to tile, like a play diagram; drawn as the ball passes ---------- */
let R=[];
function layoutRoutes(){
  const f=field.getBoundingClientRect(),W=f.width,H=f.height,pts=[];
  const top=document.querySelector('.ez.top .go').getBoundingClientRect();
  pts.push({x:W/2,y:top.bottom-f.top+10,pend:false});
  // anchor each route on the tile's inner edge at its yard line, so it stays put when a tile opens or folds
  tiles.forEach(t=>{const y=parseFloat(t.style.getPropertyValue('--y'))/120*H,l=t.dataset.side==='l',m=innerWidth<=720;
    const x=m?(l?W*.04+W*.76*.5:W*.96-W*.76*.5):(l?W/2-40:W/2+40);pts.push({x,top:y,bot:y,pend:t.dataset.pend==='1'})});
  pts.push({x:W/2,y:H-H/12-6,pend:false});
  let svg=`<defs><marker id="ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10z" fill="${ACC}"/></marker></defs>`;R=[];
  for(let i=0;i<pts.length-1;i++){
    const a=pts[i],b=pts[i+1],y1=a.bot??a.y,y2=(b.top??b.y)-8,g=y2-y1,x1=a.x,x2=b.x;
    // a route: release straight downfield, make the break, then run to the next spot
    const d=`M${x1} ${y1}V${y1+g*.34}L${x2} ${y1+g*.72}V${y2}`;
    svg+=`<path class="ghost" d="${d}"/><path class="r${b.pend?' pend':''}" d="${d}" marker-end="url(#ah)" data-y1="${y1}" data-y2="${y2}"/>`;
  }
  routes.setAttribute('viewBox',`0 0 ${W} ${H}`);routes.innerHTML=svg;
  R=[...routes.querySelectorAll('path.r')].map(p=>{const len=p.getTotalLength();p.style.strokeDasharray=len;p.style.strokeDashoffset=RM?0:len;return{p,len,y1:+p.dataset.y1,y2:+p.dataset.y2}});
  onScroll();
}

/* ---------- the ball rides at the centre of the screen; HUD says where it is ---------- */
let raf=0;
function onScroll(){if(raf)return;raf=requestAnimationFrame(()=>{raf=0;
  const H=L(),by=scrollY+innerHeight/2,y=yd(by);
  onB.textContent=ballOn(y);hud.style.setProperty('--prog',Math.min(1,Math.max(0,scrollY/(H-innerHeight))).toFixed(3));
  ball.firstElementChild.style.transform=`rotate(${(scrollY*.35)%360}deg)`;
  // only the tile the ball is at opens fully; the rest show their title
  let near=0,nd=1e9;tiles.forEach((t,i)=>{const r=t.getBoundingClientRect(),d=Math.abs(r.top+r.height/2-innerHeight/2);if(d<nd){nd=d;near=i}});
  tiles.forEach((t,i)=>t.toggleAttribute('data-full',i===near));
  if(!RM)R.forEach(r=>{const t=Math.min(1,Math.max(0,(by-r.y1)/(r.y2-r.y1)));r.p.style.strokeDashoffset=(r.len*(1-t)).toFixed(1)});
})}
addEventListener('scroll',onScroll,{passive:true});
let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(layoutRoutes,120)});

/* ---------- tiles arrive as you approach ---------- */
document.documentElement.classList.add('js');
const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}}),{rootMargin:'0px 0px -12% 0px'});
tiles.forEach(t=>io.observe(t));

/* ---------- lightbox for diagrams and images ---------- */
const lb=document.getElementById('lb');
document.addEventListener('click',ev=>{const a=ev.target.closest('[data-lb]');if(!a||ev.metaKey||ev.ctrlKey)return;ev.preventDefault();
  lb.querySelector('img').src=a.getAttribute('href');lb.querySelector('img').alt=a.dataset.alt||'';lb.querySelector('.lbt').textContent=a.dataset.lb;lb.showModal()});
lb.addEventListener('click',ev=>{if(ev.target===lb||ev.target.closest('[data-close]'))lb.close()});

/* ---------- back to the calendar (end zone, X, Esc) ---------- */
function back(ev){if(ev){if(ev.metaKey||ev.ctrlKey)return;ev.preventDefault()}ss.set('wtn-back',D.day);location.href=D.home}
document.querySelectorAll('[data-back]').forEach(a=>a.addEventListener('click',back));
addEventListener('keydown',ev=>{if(ev.key==='Escape'&&!document.querySelector('dialog[open]')&&!document.body.hasAttribute('data-intro'))back()});

/* ---------- intro: the mark pops out into the field ---------- */
// I-beam stem turns 90 degrees into the 50-yard line, the caps swing out into the sidelines,
// the sport's ball spins into a football, lines grow out from midfield, then the camera drops to your own end zone.
const cv=document.getElementById('intro'),skipB=document.getElementById('skip');
const ez=t=>t<.5?4*t*t*t:1-Math.pow(-2*t+2,3)/2,cl=t=>Math.min(1,Math.max(0,t)),lerp=(a,b,t)=>a+(b-a)*t;
function intro(){
  const fromDoor=ss.get('wtn-door')===String(D.day);ss.del('wtn-door');
  scrollTo(0,0);
  if(RM){finish(true);return}
  document.body.setAttribute('data-intro','');
  const x=cv.getContext('2d'),dpr=Math.min(2,devicePixelRatio||1);let W,Hs,Lf;
  const size=()=>{W=innerWidth;Hs=innerHeight;Lf=L();cv.width=W*dpr;cv.height=Hs*dpr;x.setTransform(dpr,0,0,dpr,0,0)};size();
  const S=Math.min(W,Hs)*.42,u=S/100,cx=W/2,cy=Hs/2,s0=Hs/Lf,W0=W*s0;
  const objEl=ball.querySelector('.obj'),fbEl=ball.querySelector('.fb');
  // timeline (ms): 0-300 hold, 300-1400 morph, 1100-2300 grow, 2300-3300 zoom
  const T0=performance.now()-(fromDoor?150:0),DUR=3300;let done=false;
  ball.style.transition='none';
  function line(xc,yc,ang,half,w,col,a=1){x.globalAlpha=a;x.strokeStyle=col;x.lineWidth=w;x.lineCap='round';const c=Math.cos(ang)*half,s=Math.sin(ang)*half;x.beginPath();x.moveTo(xc-c,yc-s);x.lineTo(xc+c,yc+s);x.stroke();x.globalAlpha=1}
  function drawField(s,g){ // s: camera scale (s0..1), g: 0..1 how much of the field has grown in
    const fw=W*s,fl=Lf*s,fx=(W-fw)/2,Y=v=>v/120*fl,X=v=>fx+v/53.3*fw;
    x.fillStyle='#0c1522';x.fillRect(0,0,W,Hs);
    x.globalAlpha=cl(g*2);x.fillStyle='#11243f';x.fillRect(fx,0,fw,fl);
    x.fillStyle='#142a49';for(let k=10;k<110;k+=20)x.fillRect(fx,Y(k),fw,Y(10));
    x.globalAlpha=cl(g*2-1);x.fillStyle='#0e1d33';x.fillRect(fx,0,fw,Y(10));x.fillRect(fx,Y(110),fw,Y(10));x.globalAlpha=1;
    for(let k=0;k<=120;k+=5){if(k===60||k===5||k===115)continue;
      const dist=Math.abs(k-60)/60,gk=cl((g-dist*.55)/.45);if(gk<=0)continue;
      const w=(k===10||k===110||k===0||k===120)?Math.max(1.5,4*s):Math.max(1,2.6*s);
      line(fx+fw/2,Y(k),0,fw/2*ez(gk),w,CH,.92)}
    const gh=cl(g*1.6-.6);if(gh>0){x.strokeStyle=CH;x.globalAlpha=.8*gh;x.lineWidth=Math.max(.8,1.8*s);x.beginPath();
      for(let k=11;k<110;k++){if(k%5===0)continue;const yy=Y(k);for(const [a,b] of [[.3,1.1],[22.8,23.8],[29.5,30.5],[52.2,53]]){x.moveTo(X(a),yy);x.lineTo(X(b),yy)}}x.stroke();x.globalAlpha=1}
    return {fx,fw,fl};
  }
  function frame(now){
    if(done)return;const t=now-T0;
    const m=ez(cl((t-300)/1100)),g=cl((t-1100)/1200),z=ez(cl((t-2300)/1000));
    const s=lerp(s0,1,z),F=drawField(s,g);
    // the mark: rotate 90deg clockwise, stem -> 50 yd line, caps -> sidelines
    const th=m*Math.PI/2,Rr=lerp(38*u,W0/2,m);
    const midY=60/120*F.fl,sw=lerp(8*u,Math.max(2,4*s),m);
    const stemHalf=lerp(38*u,W0/2,m);
    if(z<=0){
      line(cx,cy,Math.PI/2+th,stemHalf,sw,CH);
      const capHalf=lerp(16*u,Hs/2,m);
      line(cx+Rr*Math.sin(th),cy-Rr*Math.cos(th),th,capHalf,sw,CH);
      line(cx-Rr*Math.sin(th),cy+Rr*Math.cos(th),th,capHalf,sw,CH);
    }else{ // carried by the camera from here
      line(F.fx+F.fw/2,midY,0,F.fw/2,Math.max(2,4*s),CH);
      line(F.fx,F.fl/2,Math.PI/2,F.fl/2,Math.max(2,4*s),CH);line(F.fx+F.fw,F.fl/2,Math.PI/2,F.fl/2,Math.max(2,4*s),CH);
    }
    // ball: the sport's ball spins twice and becomes a football, then settles at the line of scrimmage
    const bs=lerp(u,1,m);
    ball.style.transform=`scale(${bs.toFixed(3)}) rotate(${(m*720).toFixed(1)}deg)`;
    objEl.style.opacity=String(1-cl((m-.35)/.4));fbEl.style.opacity=String(cl((m-.4)/.4));
    if(t<DUR)requestAnimationFrame(frame);else finish(false);
  }
  requestAnimationFrame(frame);
  const skip=()=>{if(!done)finish(false)};
  skipB.hidden=false;skipB.onclick=skip;addEventListener('wheel',skip,{once:true,passive:true});addEventListener('touchmove',skip,{once:true,passive:true});addEventListener('keydown',skip,{once:true});
  function finish(){done=true;fin()}
}
function fin(){
  document.body.removeAttribute('data-intro');skipB.hidden=true;ball.style.zIndex='';
  ball.style.transform='';ball.querySelector('.obj').style.opacity='0';ball.querySelector('.fb').style.opacity='1';
  cv.style.opacity='0';setTimeout(()=>cv.remove(),400);layoutRoutes();
}
ball.style.zIndex='22';   // above the intro canvas until the hand-off
(document.fonts?document.fonts.ready:Promise.resolve()).then(()=>{layoutRoutes();intro()});
addEventListener('pageshow',ev=>{if(ev.persisted){document.body.removeAttribute('data-intro');cv.remove?.()}});
}"""


def yard_label(y):
    if y <= 10:
        return "Kickoff"
    if y >= 110:
        return "Touchdown"
    l = round(y - 10)
    return f"Own {l}" if l < 50 else "Midfield" if l == 50 else f"Opp {100 - l}"


def tiles_for(p, fmt, arch_href, repo_base):
    built = p["status"] != "planned"
    T = []
    T.append(dict(icon="q", kind="The event", title=p.get("event_name") or p["event"], body=p["summary"]))
    srcs = p.get("sources") or ([p["source"]] if p.get("source") else [])
    T.append(dict(icon="db", kind="The data", title="Data sources" if len(srcs) != 1 else srcs[0]["label"],
                  body="", links=[dict(label=s["label"], href=s["url"], ext=True) for s in srcs],
                  pend_body="Sources are linked when the project is built."))
    T.append(dict(icon="arch", kind="Architecture", title="How the system fits together",
                  body="From the data source to the numbers in the video, as one flow chart." if arch_href else f"The diagram lands with the build, {fmt(p['build'])}.",
                  href=arch_href, cta="Open the diagram", lb="Architecture", alt=f"Architecture diagram for {ds(p)}: {p['title']}"))
    T.append(dict(icon="check", kind="Checked", title="Why trust these numbers?",
                  body=p.get("result") or f"Results and the validation behind them land {fmt(p['build'])}.",
                  href=p.get("image") if built and p.get("image") else None, img=p.get("image") if built else None,
                  cta="See the output", lb="Output", alt=p.get("alt", ""), terms=bool(p.get("glossary"))))
    demos = p.get("demos") or ([dict(label="Watch the demo", url=p["demo_url"])] if p.get("demo_url") else [])
    T.append(dict(icon="play", kind="Demo", title="Demo video", body="The project explained in under a minute: the data, the method and what it found.",
                  links=[dict(label=d["label"], href=d["url"], ext=True) for d in demos],
                  pend_body=f"Released with the project, {fmt(p['out'])} at 09:00." if built else f"Made on build day, {fmt(p['build'])}."))
    T.append(dict(icon="insta", kind="Instagram", title=p["video"], body="The short for the account, timed for the event.",
                  href=p.get("video_url"), cta="Watch on Instagram", ext=True,
                  pend_body=f"Goes out {fmt(p['out'])} at 09:00, the day of the event."))
    T.append(dict(icon="github", kind="Code", title="The repo", body="Code, README and a Dockerfile to rerun it.",
                  href=p.get("repo"), cta="Open on GitHub", ext=True, pend_body="Goes public with the video."))
    T.append(dict(icon="grad", kind="Course skills", title=" · ".join(p["topics"][:3]),
                  body="What this project practises from Data Mining, Machine Learning and Cloud Computing.",
                  tags=p["skills"]))
    n = len(T)
    for i, t in enumerate(T):
        t["y"] = 15 + round(90 * i / (n - 1) / 5) * 5 if n > 1 else 60
        t["side"] = "l" if i % 2 == 0 else "r"
    return T


def tile_html(t):
    pend = not t.get("href") and ("pend_body" in t or t.get("cta"))
    return f'<li class="tile" style="--y:{t["y"]}" data-side="{t["side"]}" data-pend="{1 if pend else 0}">{card_html(t, yard_label(t["y"]))}</li>'


def card_html(t, label):
    links = t.get("links")
    multi = links is not None or t.get("terms")
    linked = bool(t.get("href")) or bool(links)
    pend = not linked and ("pend_body" in t or t.get("cta") or links is not None)
    body = t["body"] if linked or "pend_body" not in t else t["pend_body"]
    k = f'<span class="k">{ICON[t["icon"]]}{esc(label)} · {esc(t["kind"])}</span>'
    inner = k + f'<h2>{esc(t["title"])}</h2>' + (f'<p>{esc(body)}</p>' if body else "")
    lbattrs = (f' data-lb="{esc(t["lb"])}" data-alt="{esc(t.get("alt", ""))}"' if t.get("lb") else "") + \
              (' target="_blank" rel="noopener"' if t.get("ext") else "")
    if t.get("img"):
        img = f'<img src="{esc(t["img"])}" alt="{esc(t.get("alt", ""))}" loading="lazy">'
        inner += (f'<a class="thumb" href="{esc(t["href"])}"{lbattrs}>{img}</a>' if multi and t.get("href")
                  else f'<span class="thumb">{img}</span>')
    if t.get("tags"):
        inner += '<span class="tags">' + "".join(f'<span class="tag">{esc(s)}</span>' for s in t["tags"]) + "</span>"
    if multi and not pend:
        row = []
        if t.get("href") and not links:
            row.append(f'<a class="cta" href="{esc(t["href"])}"{lbattrs}>{esc(t["cta"])} {ICON["ext"] if t.get("ext") else "→"}</a>')
        for l in links or []:
            row.append(f'<a class="cta" href="{esc(l["href"])}"' + (' target="_blank" rel="noopener"' if l.get("ext") else "") +
                       f'>{esc(l["label"])} {ICON["ext"] if l.get("ext") else "→"}</a>')
        if t.get("terms"):
            row.append(f'<button type="button" class="cta gl-open" data-gl>{ICON["q"]} What the terms mean</button>')
        inner += '<span class="ctas">' + "".join(row) + "</span>"
        card = f'<div class="card">{inner}</div>'
    elif linked:
        inner += f'<span class="cta">{esc(t["cta"])} {ICON["ext"] if t.get("ext") else "→"}</span>'
        card = f'<a class="card" href="{esc(t["href"])}"{lbattrs}>{inner}</a>'
    elif pend:
        inner += f'<span class="cta">{ICON["lock"]} Not out yet</span>'
        card = f'<div class="card pend">{inner}</div>'
    else:
        card = f'<div class="card">{inner}</div>'
    return card


def turf_svg():
    """Vertical field in yards*10 (533 wide x 1200 long), stretched to the page; strokes stay crisp."""
    o = ['<svg class="turf" viewBox="0 0 533 1200" preserveAspectRatio="none" aria-hidden="true">',
         '<rect width="533" height="1200" fill="#11243f"/>']
    o += [f'<rect x="0" y="{k*10}" width="533" height="100" fill="#142a49"/>' for k in range(10, 110, 20)]
    o.insert(1, f'<defs><pattern id="ezp" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="14" height="14" fill="#0e1d33"/><rect width="2" height="14" fill="{ACC}" opacity=".22"/></pattern></defs>')
    o += [f'<rect x="0" y="{y}" width="533" height="100" fill="url(#ezp)"/>' for y in (0, 1100)]
    for k in range(0, 121, 5):
        if k in (5, 115):
            continue
        w = 4 if k in (0, 10, 110, 120, 60) else 2.6
        o.append(f'<path d="M0 {k*10}H533" stroke="#e8edf5" stroke-width="{w}" opacity=".92" vector-effect="non-scaling-stroke"/>')
    h = []
    for k in range(11, 110):
        if k % 5:
            for a, b in ((3, 11), (228, 238), (295, 305), (522, 530)):
                h.append(f"M{a} {k*10}H{b}")
    o.append(f'<path d="{"".join(h)}" stroke="#e8edf5" stroke-width="1.8" opacity=".8" vector-effect="non-scaling-stroke"/>')
    o.append('<path d="M0 0V1200M533 0V1200" stroke="#e8edf5" stroke-width="4" vector-effect="non-scaling-stroke"/>')
    o.append("</svg>")
    return "".join(o)


def yard_numbers():
    """Numbers face their sideline; the arrow beside each points at the nearer goal line."""
    left = '<svg viewBox="0 0 13 13" aria-hidden="true"><path d="M0 6.5L13 0V13Z"/></svg>'
    right = '<svg viewBox="0 0 13 13" aria-hidden="true"><path d="M13 6.5L0 0V13Z"/></svg>'
    out = []
    for k in range(1, 10):
        y = 10 + k * 10
        lab = str((k if k <= 5 else 10 - k) * 10)
        up = k < 5
        for x, rot in ((11, 90), (89, -90)):
            # rotated +90deg, local left is screen up; rotated -90deg, local right is screen up
            if k == 5:
                body = lab
            elif (rot == 90) == up:
                body = left + lab
            else:
                body = lab + right
            out.append(f'<span class="yn" style="left:{x}%;top:{y/1.2:.3f}%;rotate:{rot}deg" aria-hidden="true">{body}</span>')
    return "".join(out)


def football_svg(obj):
    return (f'<svg viewBox="-28 -28 56 56" aria-hidden="true"><g class="obj" style="opacity:0">{BALL[obj]}</g>'
            f'<g class="fb"><path d="M-24 0 Q0 -26 24 0 Q0 26 -24 0Z" fill="{ACC}"/>'
            f'<path d="M-8 0H8M-6 -3.5V3.5M-2 -3.5V3.5M2 -3.5V3.5M6 -3.5V3.5" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g></svg>')


def project_html(p, ctx):
    SITE, BRAND, PERSON, fmt = ctx["SITE"], ctx["BRAND"], ctx["PERSON"], ctx["fmt"]
    home = f"index.html#day-{p['day']:02d}"
    T = tiles_for(p, fmt, ctx["arch_href"](p), PERSON["github"])
    url = ctx["url"](p)
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "@id": url, "url": url, "name": p["title"],
          "description": p["summary"], "about": p["sports"], "keywords": p["topics"] + p["languages"] + p["skills"],
          "author": {"@type": "Person", "name": PERSON["name"], "url": SITE}, "creativeWorkStatus": p["status"],
          "dateCreated": p["build"], "datePublished": p["out"], "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": BRAND["name"]},
          "position": p["day"], "subjectOf": {"@type": "Event", "name": p["event"]},
          "hasPart": [{"@type": "CreativeWork", "name": t["kind"] + ": " + t["title"], **({"url": t["href"]} if t.get("href") else {})} for t in T]}
    pd = json.dumps({"day": p["day"], "home": home}).replace("</", "<\\/")
    st = {"planned": "Planned", "built": "Built, final run pending", "shipped": "Shipped"}[p["status"]]
    prev_next = []
    return f"""<!DOCTYPE html>
<html lang="en-IE"><head>{HEAD}
<title>{ds(p)} · {esc(p['title'])} · Why Trust the Numbers?</title>
<meta name="description" content="{dl(p)} ({esc(p['sport'])}): {esc(p['summary'])}">
<meta name="theme-color" content="#0c1522"><link rel="canonical" href="{url}">
<link rel="alternate" type="application/json" href="projects.json" title="All projects, machine-readable">
<meta property="og:title" content="{ds(p)}: {esc(p['title'])}"><meta property="og:description" content="{esc(p['summary'])}">
{f'<meta property="og:image" content="{SITE}/{p["image"]}">' if p.get("image") else ''}
<script type="application/ld+json">{json.dumps(ld, separators=(",", ":"))}</script>
<style>{FIELD_CSS}</style></head><body data-intro>
<!-- For agents: this page is {dl(p)}. Each tile below is one stop on the field, in order: the plan,
     the data, the architecture diagram, the checked results, the demo video, the Instagram video, the code and
     the course skills. Tiles marked "Not out yet" have no link until they ship. All projects: /projects.json -->
<header class="hud" id="hud"><a class="home" href="{home}" data-back aria-label="Back to the calendar">{mark(ball_of(p), '', 9)}</a>
<div class="ttl-h"><span>{dl(p)} · {esc(p['sport'])}</span><b>{esc(p['title'])}</b></div>
<div class="on" aria-hidden="true"><span>Ball on</span><b id="on-b">End zone</b><i></i></div>
<a class="x" href="{home}" data-back aria-label="Back to the calendar">{ICON['x']}</a></header>
<main class="field" id="field">
{turf_svg()}{yard_numbers()}
<section class="ez top" aria-labelledby="h1"><div class="kick"><span class="kicker">{dl(p)} · {esc(p['sport'])} · {'Built' if p['status'] != 'planned' else 'Build day'} {esc(fmt(p['build']))} · Video {esc(fmt(p['out']))}</span>
<h1 id="h1">{esc(p['title'])}</h1>{f'<p class="sub">{esc(p["subtitle"])}</p>' if p.get('subtitle') else ''}<span class="go">Scroll to kick off {ICON['down']}</span></div></section>
<svg class="routes" id="routes" aria-hidden="true"></svg>
<ol class="tiles" aria-label="Stops down the field">{''.join(tile_html(t) for t in T)}</ol>
<a class="ez bot" href="{home}" data-back><span class="td"><span class="kicker">Touchdown · {ds(p)} complete</span><span class="big">{ICON['up']} Back to the calendar</span></span></a>
</main>
<div class="los" aria-hidden="true"></div>
<div class="ball" id="ball" aria-hidden="true">{football_svg(ball_of(p))}</div>
<canvas id="intro" aria-hidden="true"></canvas><button class="skip" id="skip" hidden>Skip intro</button>
<dialog class="lb" id="lb" aria-label="Enlarged image"><div class="lbbar"><b class="lbt wm" style="font-size:22px"></b><button data-close aria-label="Close">{ICON['x']}</button></div><img alt=""></dialog>
{gl_dialog(p)}
<script type="application/json" id="pd">{pd}</script>
<script>{FIELD_JS}</script></body></html>"""


# ---------- architecture diagram (standalone SVG, opens in the lightbox) ----------------------------------
def gl_dialog(p):
    """The glossary behind 'Why trust these numbers?': every term, what it means and why it matters."""
    G = p.get("glossary")
    if not G:
        return ""
    items = "".join(f'<dt>{esc(g["term"])}</dt><dd>{esc(g["means"])}<span class="why">Why it matters: {esc(g["why"])}</span></dd>' for g in G)
    return (f'<dialog class="gl" id="gl" aria-labelledby="glh"><div class="glbar"><b class="wm" id="glh" style="font-size:22px">'
            f'What the terms mean</b><button data-glclose aria-label="Close">{ICON["x"]}</button></div><dl>{items}</dl></dialog>'
            '<script>(()=>{const g=document.getElementById("gl");'
            'document.addEventListener("click",e=>{if(e.target.closest("[data-gl]")){e.preventDefault();g.showModal()}});'
            'g.addEventListener("click",e=>{if(e.target===g||e.target.closest("[data-glclose]"))g.close()})})()</script>')


def arch_svg(p):
    A = p["arch"]
    bw, bh, gx, gy, pad = 210, 68, 70, 56, 32
    cols = max(n[1] for n in A["nodes"]) + 1
    rows = max(n[2] for n in A["nodes"]) + 1
    W, H = pad * 2 + cols * bw + (cols - 1) * gx, pad * 2 + 56 + rows * bh + (rows - 1) * gy
    pos = {n[0]: (pad + n[1] * (bw + gx), pad + 56 + n[2] * (bh + gy)) for n in A["nodes"]}
    F = 'font-family="Archivo Narrow,Arial Narrow,Helvetica,sans-serif"'
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
         f'<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="{ACC}"/></marker></defs>',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{pad}" y="{pad + 22}" {F} font-weight="700" font-size="24" fill="#10223a">{ds(p)} · {esc(p["title"])}</text>']
    for a, b, lab in A["edges"]:
        (x1, y1), (x2, y2) = pos[a], pos[b]
        if y1 == y2:
            sx, ex = (x1 + bw, x2) if x2 > x1 else (x1, x2 + bw)
            d, lx, ly = f"M{sx} {y1 + bh/2}H{ex}", (sx + ex) / 2, y1 + bh / 2 - 8
        elif x1 == x2:
            sy, ey = (y1 + bh, y2) if y2 > y1 else (y1, y2 + bh)
            d, lx, ly = f"M{x1 + bw/2} {sy}V{ey}", x1 + bw / 2 + 8, (sy + ey) / 2 + 4
        else:
            my = (y1 + bh + y2) / 2
            d, lx, ly = f"M{x1 + bw/2} {y1 + bh}V{my}H{x2 + bw/2}V{y2}", (x1 + x2) / 2 + bw / 2, my - 8
        o.append(f'<path d="{d}" fill="none" stroke="{ACC}" stroke-width="2.5" marker-end="url(#a)"/>')
        if lab:
            anchor = "start" if x1 == x2 else "middle"
            o.append(f'<text x="{lx}" y="{ly}" {F} font-size="14" fill="#c63d08" text-anchor="{anchor}">{esc(lab)}</text>')
    for nid, c, r, t, s in A["nodes"]:
        x, y = pos[nid]
        o.append(f'<rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="10" fill="#10223a"/>'
                 f'<text x="{x + 14}" y="{y + 29}" {F} font-weight="700" font-size="19" fill="#ffffff">{esc(t)}</text>'
                 f'<text x="{x + 14}" y="{y + 51}" font-family="Helvetica,Arial,sans-serif" font-size="13.5" fill="#9aa8bd">{esc(s)}</text>')
    o.append("</svg>")
    return "".join(o)
