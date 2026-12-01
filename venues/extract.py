"""Turn the logo-artifact sport animations (*.dc.html) into venues.json for the site builder.
Each venue: spec (size, camera path, zoom), the venue SVG with its intro keyframes, the riding ball,
landmark names along the path, and the 100x100 ball used on the calendar doors."""
import json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

SRC = Path(sys.argv[1]); OUT = Path(__file__).with_name("venues.json")
FILES = {"soccer": "Football.html", "basket": "Basketball.html", "baseball": "Baseball.html", "cricket": "Cricket.html",
         "dart": "Darts.html", "wheel": "Formula_1.html", "gaelic": "Gaelic_games.html", "rugby": "Rugby.html"}
ACC = "#ff5a1f"
ET.register_namespace("", "http://www.w3.org/2000/svg")


def block(s, start):
    """Return the balanced <div ...>...</div> starting at index start."""
    i, depth = start, 0
    for m in re.finditer(r"<(/?)div\b", s[start:]):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            end = s.index(">", start + m.end()) + 1
            return s[start:end]
    raise ValueError


out = {}
for key, fn in FILES.items():
    s = (SRC / fn).read_text()
    sp = json.loads(re.search(r"spec\(\) \{\s*return (\{.*?\});\s*\}", s, re.S).group(1))
    css = re.search(r"<style>(.*?)</style>", s, re.S).group(1)
    css = "\n".join(l for l in css.splitlines() if not re.match(r"\s*(body|\.wm|\.card|\.scroller|\.rise|@keyframes rise)", l))
    cam_at = s.index("transform: {{cam}}")
    cam_div_start = s.rindex("<div", 0, cam_at)
    cam_div = block(s, cam_div_start)
    box_w = float(re.search(r"width: ([\d.]+)px", s[cam_div_start:cam_at]).group(1))
    inner = cam_div[cam_div.index(">") + 1: cam_div.rindex("</div>")]
    inner = re.sub(r"<sc-for\b.*?</sc-for>", "", inner, flags=re.S)
    inner = inner.replace("{{accent}}", ACC)
    inner = re.sub(r'(\w[\w-]*)="\{\{(\w+)\}\}"', r'data-b-\1="\2"', inner)
    inner = re.sub(r"font-size: ([\d.]+)px", r"font-size: calc(\1 * var(--u))", inner)
    assert "{{" not in inner, (key, re.findall(r"\{\{\w+\}\}", inner))
    # riding ball (screen-space, follows the camera)
    rider = None
    m = re.search(r'<div style="position: absolute;[^"]*opacity: \{\{ball\}\};[^"]*">(<svg.*?</svg>)</div>', s, re.S)
    if m:
        rider = m.group(1).replace("{{accent}}", ACC)
        rider = re.sub(r'\swidth="[\d.]+" height="[\d.]+"', "", rider, count=1)
        rsize = float(re.search(r"width: ([\d.]+)px", m.group(0)).group(1))
    # door ball: the 100x100 drawing inside .bi
    svg = re.search(r"<svg.*?</svg>", inner, re.S).group(0)
    bi = re.search(r'<g class="bi">\s*<g transform="[^"]*">(.*?)</g>\s*</g>\s*</g>', svg, re.S)
    door = bi.group(1) if bi else None
    stem = re.search(r'<line class="stem" x1="[\d.]+" x2="[\d.]+" y1="([\d.]+)" y2="([\d.]+)"', inner)
    sy = float(re.search(r"@keyframes stem\{from\{transform:[^}]*?scaleY\(([\d.]+)\)", css).group(1))
    mark_len = (float(stem.group(2)) - float(stem.group(1))) * sy      # stem length at the start, venue units
    out[key] = {k: sp[k] for k in ("W", "H", "mode", "path", "S", "S2", "introLap", "I")} | {
        "wheres": [[st["t"], st["where"]] for st in sp["stops"]], "css": css, "venue": inner, "rider": rider,
        "rider_px": rsize if rider else None, "design_box_w": box_w, "mark_len": mark_len, "door": door}
    print(key, sp["mode"], "rider" if rider else "-", "door" if door else "NO DOOR", round(mark_len, 1), box_w)
OUT.write_text(json.dumps(out))
print(OUT, OUT.stat().st_size)
