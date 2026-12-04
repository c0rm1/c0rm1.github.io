"""Project pages for every sport except American football: the sport's venue, drawn out of the mark
(animations from the logo artifact, see venues/extract.py), with the camera moving along it as you scroll.
The project's tiles sit on the route, joined by a line that draws as the ball travels."""
import json
from pathlib import Path

from pages import gl_dialog, dl, ds, BASE_CSS, HEAD, ICON, ball_of, esc, mark, tiles_for, card_html, FIELD_CSS_SHARED

VENUES = json.loads((Path(__file__).parent / "venues" / "venues.json").read_text())
# hand-drawn balls (100x100) that replace the design's: a white match ball for football, a sliotar for GAA
for _k, _b in json.loads((Path(__file__).parent / "venues" / "balls.json").read_text()).items():
    _v = VENUES[_k]
    if _v.get("door"):
        _v["venue"] = _v["venue"].replace(_v["door"], _b)
    _v["door"] = _b
    if _v.get("rider"):
        _v["rider"] = f'<svg viewBox="0 0 100 100" aria-hidden="true">{_b}</svg>'
SPORT_VENUE = {"Football": "soccer", "Basketball": "basket", "NFL + NBA": "basket", "Baseball": "baseball",
               "Cricket": "cricket", "Darts": "dart", "Formula 1": "wheel", "Rally": "wheel", "Motorsport": "wheel", "Rugby": "rugby", "Rugby / GAA": "gaelic"}
WORD = {"soccer": "Ball at", "basket": "Ball at", "baseball": "Ball at", "cricket": "Ball at", "dart": "Aiming at",
        "wheel": "Car at", "rugby": "Ball at", "gaelic": "Ball at"}


# How the ball moves on each venue (coordinates are the venue's own, from the logo animations).
# orient: degrees the venue turns during the intro so play runs top to bottom (baseball: home at the bottom).
# cam linear: the camera scrolls evenly down the pitch while the ball travels its own way between the tiles.
# cam follow: the camera rides with the ball. curve: passes bend (fraction of the pass length).
MOTION = {
    "soccer": {"orient": 90, "cam": "linear", "stops": "waypoints", "curve": .3,
               "play": [[40, 340], [161, 170], [306, 505], [452, 250], [598, 560], [743, 160], [889, 420], [1045, 340]]},
    "basket": {"orient": 90, "cam": "linear", "stops": "waypoints",
               "play": [[52.5, 250], [153, 110], [281, 400], [409, 180], [536, 395], [664, 95], [792, 330], [887.5, 250]]},
    # long pass out to the touchline, up the wing, across the field, then in for the try
    "rugby": {"orient": 90, "cam": "linear", "stops": "waypoints",
              "play": [[130, 350], [330, 40], [520, 40], [660, 660], [820, 610], [960, 300], [1060, 360], [1140, 350]]},
    "gaelic": {"orient": 90},
    "cricket": {"orient": 90},
    # from the mound to the plate, round every base, then the camera pulls back as it goes over the wall
    "baseball": {"orient": -90, "cam": "follow", "stops": "waypoints", "hideStem": True, "zoomOutFrom": 5,
                 "play": [[120.5, 350], [60, 350], [123.6, 413.6], [187.3, 350], [123.6, 286.4], [60, 350], [235, 350], [388, 350]],
                 "names": ["Pitcher's mound", "Home plate", "First base", "Second base", "Third base", "Home plate", "Deep centre", "Over the wall"]},
    # 301 checkout, clockwise round the board, finishing on the bull (a double). radius: treble 309, outer single 400, double 498
    "dart": {"cam": "rotate", "zoomIn": 2.4, "start": 301,
             # intro: the mark's upright tilts 9 degrees onto the wire between the 20 and the 1, the board spins
             # fast and settles with the 20 on top, then the upright fades so no line crosses the bull
             "introSpin": {"start": 2.0, "dur": 1.5, "turns": 5}, "hideStem": True, "hideStemAt": 3.7,
             "throws": [["T20", 20, 3], ["T18", 18, 3], ["T13", 13, 3], ["T10", 10, 3], ["T17", 17, 3], ["3", 3, 1], ["14", 14, 1], ["Bull", 25, 2]]},
    "wheel": {"hold": .18, "snap": False},
}
DART_ORDER = [20, 1, 18, 4, 13, 6, 10, 15, 2, 17, 3, 19, 7, 16, 8, 11, 14, 9, 12, 5]
DART_R = {1: 400, 2: 498, 3: 309}


# darts: the upright ends on a real wire (segment boundaries sit at 9 + 18k degrees)
DART_CSS = ("@keyframes stemw{from{transform:translateY(0) scaleY(.2846) rotate(0deg);stroke-width:30.48px;stroke:#e8edf5}"
            "to{transform:rotate(9deg);stroke-width:2.5px;stroke:#9aa8bd}}.stem{animation-name:stemw}")


def darts(m):
    """Angle (degrees clockwise from the top, unwrapped so the board only turns one way), radius and score per throw.
    The bull (25, double = 50) sits at the centre, so it keeps the previous angle and the board doesn't spin for it."""
    out, prev, left = [], None, m["start"]
    for lab, num, mult in m["throws"]:
        if num == 25:
            a, r = (prev if prev is not None else 0), 0
            name = "Bullseye" if mult == 2 else "Outer bull"
        else:
            a = DART_ORDER.index(num) * 18
            while prev is not None and a < prev:
                a += 360
            r = DART_R[mult]
            name = {1: "Single", 2: "Double", 3: "Treble"}[mult] + f" {num}"
        prev = a
        left -= num * mult
        out.append({"label": lab, "a": a, "r": r, "pts": num * mult, "left": left, "name": name})
    assert out[-1]["left"] == 0 and m["throws"][-1][2] == 2, "the last dart must check out on a double (the bull counts)"
    return out


def _poly(P):
    import math
    L = [0]
    for i in range(1, len(P)):
        L.append(L[-1] + math.dist(P[i], P[i - 1]))

    def at(t):
        d = max(0, min(1, t)) * L[-1]
        i = 1
        while i < len(L) - 1 and L[i] < d:
            i += 1
        k = (d - L[i - 1]) / ((L[i] - L[i - 1]) or 1)
        return (P[i - 1][0] + (P[i][0] - P[i - 1][0]) * k, P[i - 1][1] + (P[i][1] - P[i - 1][1]) * k)
    return at, [x / L[-1] for x in L]


def play_path(m):
    """The ball's route; curved passes are sampled into a polyline. Returns (points, index of each waypoint)."""
    P = m.get("play")
    if not P:
        return None, None
    if not m.get("curve"):
        return P, list(range(len(P)))
    pts, idx = [P[0]], [0]
    for i in range(1, len(P)):
        (x0, y0), (x1, y1) = P[i - 1], P[i]
        dx, dy = x1 - x0, y1 - y0
        side = 1 if i % 2 else -1                       # passes bend alternately left and right
        cx, cy = (x0 + x1) / 2 - dy * m["curve"] * side, (y0 + y1) / 2 + dx * m["curve"] * side
        for k in range(1, 17):
            t = k / 16
            pts.append([round((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1, 2),
                        round((1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1, 2)])
        idx.append(len(pts) - 1)
    return pts, idx


def stop_ts(key, v, n):
    m = MOTION.get(key, {})
    if m.get("stops") == "waypoints":
        pts, idx = play_path(m)
        cum = _poly(pts)[1]
        return [round(cum[i], 5) for i in idx]
    return [round(i / (n - 1), 4) for i in range(n)]


def venue_of(p):
    return SPORT_VENUE.get(p["sport"])


VENUE_CSS = BASE_CSS + FIELD_CSS_SHARED + """
html{scroll-snap-type:y proximity}
.track{position:relative;height:900svh}
.snap{position:absolute;left:0;width:1px;height:1px;scroll-snap-align:start;pointer-events:none}
.stage{position:sticky;top:0;height:100svh;overflow:hidden}
.zw{position:absolute;inset:0;transform-origin:50% 50%}
.box{position:absolute;transform-origin:50% 50%;will-change:transform}
html,body{background:var(--night);color:var(--chalk)}
.box>div:first-child{position:absolute;inset:0}.box>div:first-child>svg{width:100%!important;height:100%!important}
.route{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none}
.route .r{fill:none;stroke:var(--acc);stroke-linecap:round;stroke-linejoin:round}
.route .g{fill:none;stroke:rgb(232 237 245/.2);stroke-linecap:round;stroke-dasharray:.004 .012}
.route circle{fill:var(--night);stroke:var(--chalk);transition:fill .3s,stroke .3s}
.route circle.hit{fill:var(--acc);stroke:var(--acc)}
.route{opacity:0;transition:opacity .6s}
body[data-live] .route{opacity:1}
.rider{position:absolute;left:0;top:0;pointer-events:none;filter:drop-shadow(0 4px 10px rgb(8 14 24/.55));opacity:0;transition:opacity .3s}
.rider svg{width:100%;height:100%;display:block;overflow:visible}
.ttl{position:absolute;left:max(4vw,16px);right:max(4vw,16px);top:92px;display:grid;gap:var(--s2);transition:opacity .3s;pointer-events:none}
.ttl h1{font-size:clamp(28px,4vw,48px);color:#fff;max-width:20ch}
.ttl .sub{margin:0;font-size:clamp(15px,1.6vw,19px);color:#c9d3e1;max-width:40ch}
.ttl .kicker{font-size:13px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#9aa8bd}
.ttl,.go{animation:rise .7s 2.6s ease both}
@keyframes rise{from{opacity:0;transform:translateY(14px)}}
.go{position:absolute;left:0;right:0;bottom:max(28px,env(safe-area-inset-bottom));display:flex;justify-content:center;align-items:center;gap:var(--s2);font-weight:600;font-size:15px;transition:opacity .3s;pointer-events:none}
body[data-scrolled] .ttl,body[data-scrolled] .go{opacity:0}
.stops{list-style:none;margin:0;padding:0}
html.js .stop{position:absolute;left:0;top:0;width:min(360px,calc(100vw - 32px));z-index:3;transition:opacity .3s}
html.js .stop .card{transition:transform .18s var(--spring),box-shadow .2s}
html.js .stop[data-off]{opacity:0;pointer-events:none}
html.js .stop{opacity:0}
html.js .stops[data-mode=single] .stop:not([data-off]){opacity:1}
html.js .stops[data-mode=single] .stop{left:max(3vw,16px);top:auto;bottom:max(24px,env(safe-area-inset-bottom));transform:none!important;transition:opacity .3s,translate .35s var(--spring)}
html.js .stops[data-mode=single] .stop[data-off]{translate:0 16px}
html:not(.js) .track{height:auto}
html:not(.js) .stage{position:relative;height:100svh}
html:not(.js) .stops{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:var(--s4);padding:var(--s6) max(4vw,16px)}
.ft{position:absolute;left:50%;bottom:max(28px,env(safe-area-inset-bottom));translate:-50% 0;z-index:4;display:inline-flex;align-items:center;gap:var(--s3);min-height:56px;padding:0 var(--s5);border-radius:var(--r);background:var(--acc);color:#fff;text-decoration:none;font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:clamp(22px,3vw,32px);opacity:0;pointer-events:none;transition:opacity .35s,translate .35s var(--spring),transform .18s var(--spring);white-space:nowrap}
.ft span{font-family:"Public Sans",sans-serif;font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;opacity:.85}
body[data-end] .ft{opacity:1;pointer-events:auto}
.ft:hover{color:#fff}.ft:active{transform:scale(.97)}
html.js .stop:not([data-full]) .card{padding:10px 14px 11px;gap:2px;border-top-width:3px}
html.js .stop:not([data-full]) .card>:not(.k):not(h2){display:none}
html.js .stop:not([data-full]) .card h2{font-size:17px}
html.js .stop:not([data-full]) .card .k{font-size:11px}
html.js .stops[data-mode=along] .stop:not([data-full]){width:max-content;max-width:250px}
body[data-nostem] .box .stem{opacity:0;transition:opacity .6s}
.hitm circle{fill:var(--night);stroke:var(--chalk);transition:fill .3s}
.hitm path{stroke:#fff;stroke-linecap:round;opacity:0;transition:opacity .3s}
.hitm.hit circle{fill:var(--acc);stroke:var(--acc)}.hitm.hit path{opacity:1}
body[data-live] .route.dart{opacity:1}
.co{position:absolute;right:max(3vw,16px);top:96px;width:250px;background:rgb(12 21 34/.88);border:1px solid #223149;border-radius:var(--r);padding:var(--s4);z-index:3;display:grid;gap:var(--s2);animation:rise .7s 2.6s ease both}
.co .kicker{font-size:12px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#9aa8bd}
.co .left{font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:60px;line-height:1;color:#fff;transition:color .3s}
.co .left[data-out]{color:var(--acc)}
.co ol{list-style:none;margin:0;padding:0;display:grid;gap:2px}
.co li{position:relative;display:grid;grid-template-columns:48px 1fr auto;gap:var(--s2);align-items:center;font-size:14px;color:#9aa8bd;padding:5px 8px;border-radius:6px;transition:background-color .2s,color .2s}
.co li b{font-family:Archivo,sans-serif;font-stretch:78%;font-weight:800;font-size:17px;color:var(--chalk)}
.co li i{font-style:normal;font-size:13px}
.co li[data-now]{background:#16243b;color:var(--chalk)}
.co li[data-done]{color:#5d6b82}.co li[data-done] b{color:#5d6b82}
.co li::after{content:"";position:absolute;left:6px;right:6px;top:50%;border-top:2px solid var(--acc);transform:scaleX(0) rotate(-3deg);transform-origin:left;transition:transform .35s var(--ease)}
.co li[data-done]::after{transform:scaleX(1) rotate(-3deg)}
@media(max-width:760px){.co{top:84px;right:10px;width:auto;padding:var(--s2) var(--s3);gap:0}.co ol{display:none}.co .left{font-size:34px}}
body[data-door] .bo{display:none}body[data-door] .bi{animation:none}
@media(max-width:720px){.ttl{top:84px}.stage:has(.co) .ttl{right:132px}}
@media(prefers-reduced-motion:reduce){.box *{animation-duration:1ms!important;animation-delay:0s!important}}
"""

VENUE_JS = r"""{
const V=JSON.parse(document.getElementById('vd').textContent),SP=V.spec;
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ss={get(k){try{return sessionStorage.getItem(k)}catch(_){return null}},set(k,v){try{sessionStorage.setItem(k,v)}catch(_){}},del(k){try{sessionStorage.removeItem(k)}catch(_){}}};
document.documentElement.classList.add('js');history.scrollRestoration='manual';
const $=id=>document.getElementById(id),box=$('box'),zw=$('zw'),rider=$('rider'),hud=$('hud'),stopsEl=$('stops');
const stops=[...document.querySelectorAll('.stop')],marks=[...document.querySelectorAll('.route circle')],routeP=document.querySelector('.route .r');
const binds=[...box.querySelectorAll('*')].flatMap(el=>[...el.attributes].filter(a=>a.name.startsWith('data-b-')).map(a=>({el,attr:a.name.slice(7),key:a.value})));
const fromDoor=ss.get('wtn-door')===String(V.day);ss.del('wtn-door');if(fromDoor)document.body.setAttribute('data-door','');
const ease=t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,c01=v=>Math.max(0,Math.min(1,v));
const mid=[SP.W/2,SP.H/2],home=SP.I||mid,pts=SP.path||[],M=V.motion,N=V.t.length,DA=M.darts;
const poly=P=>{const L=[0];for(let i=1;i<P.length;i++)L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));
  return v=>{if(!P.length)return mid;const d=c01(v)*L[L.length-1];let i=1;while(i<L.length-1&&L[i]<d)i++;const k=c01((d-L[i-1])/((L[i]-L[i-1])||1));return[P[i-1][0]+(P[i][0]-P[i-1][0])*k,P[i-1][1]+(P[i][1]-P[i-1][1])*k]}};
const at=poly(pts),play=M.play?poly(M.play):null;
const LEN=(()=>{let l=0;for(let i=1;i<pts.length;i++)l+=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]);return l})();
const ORI=M.orient||0;
// darts: angle and radius between throws, interpolated in tile space
const lerpArr=(arr,pos)=>{const k=c01(pos)*(N-1),i=Math.min(N-2,Math.floor(k)),u=k-i;return arr[i]+(arr[i+1]-arr[i])*u};
const dartPt=(a,r)=>{const t=a*Math.PI/180;return[mid[0]+r*Math.sin(t),mid[1]-r*Math.cos(t)]};
const ballAt=t=>DA?dartPt(lerpArr(DA.map(d=>d.a),t),lerpArr(DA.map(d=>d.r),t)):play?play(t):at(t);

/* ---------- resistance: every tile gets the same stretch of scroll, and the ball holds at it ---------- */
const HOLD=M.hold??.42,smooth=u=>u*u*u*(u*(u*6-15)+10);
function dwell(q){
  const k=c01(q)*(N-1),i=Math.min(N-2,Math.floor(k)),u=k-i,e=smooth(c01((u-HOLD/2)/(1-HOLD)));
  return{pos:V.t[i]+(V.t[i+1]-V.t[i])*e,travel:Math.sin(Math.PI*e)};
}

/* ---------- size the venue to the screen (fitted for the final, turned orientation) ---------- */
let W,H,fit,bw,bh,cx,cy,mode='along';const track=$('track');
function size(){
  W=innerWidth;H=innerHeight;const side=Math.abs(ORI)===90,vw=side?SP.H:SP.W,vh=side?SP.W:SP.H;
  // keep the venue clear of the title: it sits in the space between the title and the 'scroll' hint
  const tt=document.querySelector('.ttl'),top=tt?tt.offsetTop+tt.offsetHeight+14:75,bot=H-74;
  const aw=DA&&W>760?W-300:W;fit=Math.min(aw*.92/vw,(bot-top)/vh);bw=SP.W*fit;bh=SP.H*fit;cx=DA&&W>760?(W-300)/2+12:W/2;cy=(top+bot)/2;
  Object.assign(box.style,{width:bw+'px',height:bh+'px',left:(cx-bw/2)+'px',top:(cy-bh/2)+'px'});
  box.style.setProperty('--u',(bw/V.designBoxW).toFixed(4));
  const rp=V.riderPx*(bw/V.designBoxW);Object.assign(rider.style,{width:rp+'px',height:rp+'px',margin:`${-rp/2}px 0 0 ${-rp/2}px`,left:0,top:0});
  const zs=DA?M.zoomIn:Math.max(SP.S,SP.S2||1);
  const sw=3/(fit*zs);routeP.style.strokeWidth=sw;document.querySelector('.route .g').style.strokeWidth=sw*.8;
  marks.forEach(m=>{m.setAttribute('r',7/(fit*zs));m.style.strokeWidth=2.5/(fit*zs)});
  document.querySelectorAll('.hitm path').forEach(x=>x.style.strokeWidth=3/(fit*zs));
  mode=(!DA&&W>760)?'along':'single';stopsEl.dataset.mode=mode;
  document.querySelectorAll('.snap').forEach(x=>x.remove());
  if(M.snap!==false){const span=track.offsetHeight-H;
    V.t.forEach((_,i)=>{const q=i/(N-1),pp=SP.introLap?q:.08+.92*q,d=document.createElement('i');d.className='snap';d.style.top=(pp*span).toFixed(0)+'px';track.appendChild(d)})}
  draw();
}

/* ---------- camera ---------- */
let p=0,it=0,skipLap=!SP.introLap;const T0c=performance.now();
function cam(){
  const scrolled=p>.0005,clock=(performance.now()-T0c)/1000;
  let qq=0,tgt=mid,s=1,spin=0,pos=0,live=false,ballOn=0,fieldBall=1,trackOff=1,flag=0,ballRot=0,ball=null;
  if(SP.introLap&&!skipLap){   // F1: the design's opening lap, time-driven
    const T0=3.2,ZI=.8,LAP=8,OUT=1.6,zin=ease(c01((it-T0)/ZI)),lu=c01((it-T0-ZI)/LAP),wout=ease(c01((it-T0-ZI-LAP)/OUT));
    const c=at(lu);tgt=[home[0]+(c[0]-home[0])*zin,home[1]+(c[1]-home[1])*zin];s=1+(SP.S-1)*zin;s=s+(1-s)*wout;ball=c;
    trackOff=it<T0+ZI?1:1-lu;flag=wout;ballOn=it>T0?1:0;fieldBall=it>T0?0:1;ballRot=lu*LEN*2.2;
    if(it>=T0+ZI+LAP+OUT)skipLap=true;
  }
  if(!SP.introLap||skipLap){
    const lap=SP.introLap,z=lap?ease(c01(p/.05)):ease(Math.min(1,p/.08)),q=lap?p:c01((p-.08)/.92),D=dwell(q);
    pos=D.pos;qq=q;live=scrolled&&z>.98;ball=ballAt(pos);
    if(lap){tgt=ball;s=1+(SP.S2-1)*z;trackOff=0;flag=1;ballOn=1;fieldBall=0;ballRot=(1+pos)*LEN*2.2;live=scrolled}
    else if(DA){   // darts: turn the board so the next target is at the top, lean in on it, ease back out between darts
      spin=-lerpArr(DA.map(d=>d.a),pos);const settle=ease(1-D.travel);
      tgt=[mid[0]+(ball[0]-mid[0])*settle*z,mid[1]+(ball[1]-mid[1])*settle*z];s=1+(SP.S-1)*z+(M.zoomIn-SP.S)*settle*z;
    }else{
      let c=ball;
      if(M.cam==='linear'){const a=pts[0],b=pts[pts.length-1];c=[a[0]+(b[0]-a[0])*q,mid[1]+.55*(ball[1]-mid[1])]}   // camera even, ball free
      tgt=[mid[0]+(c[0]-mid[0])*z,mid[1]+(c[1]-mid[1])*z];s=1+(SP.S-1)*z;
      if(M.zoomOutFrom!=null){const t0=V.t[M.zoomOutFrom],u=ease(c01((pos-t0)/(1-t0)));s=s+(1-s)*u;tgt=[tgt[0]+(mid[0]-tgt[0])*u,tgt[1]+(mid[1]-tgt[1])*u]}
      ballOn=scrolled?1:0;fieldBall=scrolled?0:1;ballRot=pos*(M.cam==='linear'?1080:720);
    }
  }
  // the venue turns from the upright mark into its playing direction, in step with the stem
  if(M.introSpin&&!RM){const S=M.introSpin,u=c01((clock-S.start)/S.dur);spin+=360*S.turns*(1-Math.pow(1-u,4))-(u>0?360*S.turns:0)}
  const ori=RM?ORI:ORI*ease(c01((clock-.6)/1));
  const rot=ori+spin,ra=rot*Math.PI/180,ca=Math.cos(ra),sa=Math.sin(ra);
  const vx=(tgt[0]-mid[0])*fit,vy=(tgt[1]-mid[1])*fit;
  return{q:qq,s,rot,pos,live,ballOn,fieldBall,trackOff,flag,ballRot,ball,clock,Tx:-(vx*ca-vy*sa),Ty:-(vx*sa+vy*ca),ca,sa};
}
const proj=(pt,c)=>{const vx=(pt[0]-mid[0])*fit,vy=(pt[1]-mid[1])*fit;return[cx+c.s*(vx*c.ca-vy*c.sa+c.Tx),cy+c.s*(vx*c.sa+vy*c.ca+c.Ty)]};
function whereAt(c){
  const near=V.t.reduce((b,t,i)=>Math.abs(t-c.pos)<Math.abs(V.t[b]-c.pos)?i:b,0);
  if(DA)return DA[near].name;
  if(M.names&&c.ball){let b=0,bd=1e9;M.play.forEach((w,i)=>{const d=Math.hypot(w[0]-c.ball[0],w[1]-c.ball[1]);if(d<bd){bd=d;b=i}});return M.names[Math.min(b,M.names.length-1)]}
  let f=c.pos;if(play&&c.ball){const a=pts[0],b=pts[pts.length-1];f=c01((c.ball[0]-a[0])/((b[0]-a[0])||1))}
  let best=0,bd=9;V.wheres.forEach((w,i)=>{const d=Math.abs(w[0]-f);if(d<bd){bd=d;best=i}});return V.wheres[best][1];
}
const coRows=[...document.querySelectorAll('#co li')],coLeft=$('co-left');

let lastWhere='';
function draw(){
  const c=cam();
  box.style.transform=`translate(${c.Tx*c.s}px,${c.Ty*c.s}px) scale(${c.s.toFixed(4)}) rotate(${c.rot.toFixed(2)}deg)`;
  const st={fieldBall:c.fieldBall,trackOff:c.trackOff.toFixed(4),flag:c.flag.toFixed(3)};
  binds.forEach(b=>{if(b.key in st)b.el.setAttribute(b.attr,st[b.key])});
  if(c.ball){const [bx,by]=proj(c.ball,c);rider.style.transform=`translate(${bx.toFixed(1)}px,${by.toFixed(1)}px)`}
  rider.style.opacity=c.ballOn;if(rider.firstElementChild)rider.firstElementChild.style.transform=`rotate(${c.ballRot.toFixed(1)}deg)`;
  document.body.toggleAttribute('data-live',c.live);document.body.toggleAttribute('data-scrolled',p>.0005);
  document.body.toggleAttribute('data-end',c.live&&c.q>.985);
  if(M.hideStem)document.body.toggleAttribute('data-nostem',c.clock>(M.hideStemAt??2.2));
  routeP.style.strokeDashoffset=(1-c.pos).toFixed(4);
  marks.forEach((m,i)=>m.classList.toggle('hit',c.live&&c.pos>=V.t[i]-.004));
  document.querySelectorAll('.hitm').forEach((m,i)=>m.classList.toggle('hit',c.live&&c.pos>=V.t[i]-.004));
  const where=whereAt(c);if(where!==lastWhere){$('on-b').textContent=where;lastWhere=where}
  hud.style.setProperty('--prog',c.q.toFixed(3));
  let near=0,nd=9;V.t.forEach((t,i)=>{const d=Math.abs(t-c.pos);if(d<nd){nd=d;near=i}});
  if(DA){let left=M.start;coRows.forEach((r,i)=>{const done=c.live&&c.pos>=V.t[i]-.004;r.toggleAttribute('data-done',done);r.toggleAttribute('data-now',c.live&&i===near);if(done)left=DA[i].left});
    coLeft.textContent=left;coLeft.toggleAttribute('data-out',left===0)}
  const side=Math.abs(ORI)===90;
  stops.forEach((el,i)=>{
    const full=c.live&&i===near;el.toggleAttribute('data-full',full);
    if(mode==='single'){el.toggleAttribute('data-off',!(full&&c.q<.985));el.style.transform='';el.style.opacity='';return}
    // the tile you're at opens fully; the ones either side only show their title
    const k=Math.abs(i-near),o=!c.live?0:k===0?1:k<=2?.9-.25*k:0;el.style.opacity=o.toFixed(2);el.toggleAttribute('data-off',o<.3);
    const [sx,sy]=proj(ballAt(V.t[i]),c),cw=el.offsetWidth,ch=el.offsetHeight,alt=i%2===0;
    let x,y;
    if(side){x=alt?sx-cw-36:sx+36;y=sy-ch/2}else{x=sx-cw/2;y=alt?sy-ch-28:sy+28}
    x=Math.max(12,Math.min(W-cw-12,x));y=Math.max(84,Math.min(H-ch-12,y));
    el.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
  });
}

/* ---------- scroll, the intro clock (orientation turn) and the F1 opening lap ---------- */
let raf=0;const req=()=>{if(!raf)raf=requestAnimationFrame(()=>{raf=0;draw()})};
addEventListener('scroll',()=>{p=c01(scrollY/Math.max(1,track.offsetHeight-innerHeight));if(SP.introLap&&!skipLap&&p>0)skipLap=true;req()},{passive:true});
let rt;addEventListener('resize',()=>{clearTimeout(rt);rt=setTimeout(size,100)});
scrollTo(0,0);size();if(document.fonts)document.fonts.ready.then(size);
if(!RM){const t0=performance.now();(function tick(now){it=(now-t0)/1000;draw();if(it<(M.introSpin?M.introSpin.start+M.introSpin.dur+.1:2.6)||(SP.introLap&&!skipLap))requestAnimationFrame(tick)})(t0)}else skipLap=true;

if(!RM){zw.style.transformOrigin=`${cx}px ${cy}px`;const k0=Math.min(4,Math.max(.25,(Math.min(W,H)*.42*.76)/(V.markLen*fit)));
  zw.animate([{transform:`scale(${k0})`},{transform:`scale(${k0})`,offset:.375},{transform:'scale(1)'}],{duration:1600,easing:'cubic-bezier(.6,0,.2,1)'})}

/* ---------- lightbox + back ---------- */
const lb=$('lb');
document.addEventListener('click',ev=>{const a=ev.target.closest('[data-lb]');if(!a||ev.metaKey||ev.ctrlKey)return;ev.preventDefault();
  lb.querySelector('img').src=a.getAttribute('href');lb.querySelector('img').alt=a.dataset.alt||'';lb.querySelector('.lbt').textContent=a.dataset.lb;lb.showModal()});
lb.addEventListener('click',ev=>{if(ev.target===lb||ev.target.closest('[data-close]'))lb.close()});
function back(ev){if(ev){if(ev.metaKey||ev.ctrlKey)return;ev.preventDefault()}ss.set('wtn-back',V.day);location.href=V.home}
document.querySelectorAll('[data-back]').forEach(a=>a.addEventListener('click',back));
addEventListener('keydown',ev=>{if(ev.key==='Escape'&&!document.querySelector('dialog[open]'))back()});
}"""


def route_svg(v, ts, key):
    W, H = v["W"], v["H"]
    m = MOTION.get(key, {})
    if key == "dart":   # no line on the board: the hits are marked where each dart lands
        import math
        D = darts(m)
        pts = [(W / 2 + d["r"] * math.sin(math.radians(d["a"])), H / 2 - d["r"] * math.cos(math.radians(d["a"]))) for d in D]
        return (f'<svg class="route dart" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">'
                f'<path class="g" d="M0 0" pathLength="1"/><path class="r" d="M0 0" pathLength="1"/>'
                + "".join(f'<g class="hitm" transform="translate({x:.1f} {y:.1f})"><circle r="8"/><path d="M-12 -12L12 12M12 -12L-12 12"/></g>' for x, y in pts) + "</svg>")
    P = play_path(m)[0] or v["path"]
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in P)
    at = _poly(P)[0]
    pts = [at(t) for t in ts]
    return (f'<svg class="route" viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">'
            f'<path class="g" d="{d}" pathLength="1"/><path class="r" d="{d}" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1"/>'
            + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8"/>' for x, y in pts) + "</svg>")


def venue_html(p, ctx):
    key = venue_of(p)
    v = VENUES[key]
    SITE, BRAND, PERSON, fmt = ctx["SITE"], ctx["BRAND"], ctx["PERSON"], ctx["fmt"]
    home = f"index.html#day-{p['day']:02d}"
    T = tiles_for(p, fmt, ctx["arch_href"](p), PERSON["github"])
    ts = stop_ts(key, v, len(T))
    m = MOTION.get(key, {})
    P = play_path(m)[0]
    D = darts(m) if key == "dart" else None
    for i, (t, tt) in enumerate(zip(T, ts)):
        t["t"] = tt
        if D:
            t["where"] = D[i]["name"]
        elif m.get("names"):
            t["where"] = m["names"][i]
        else:
            fx = tt
            if P:
                a0, b0 = v["path"][0], v["path"][-1]
                fx = (_poly(P)[0](tt)[0] - a0[0]) / (b0[0] - a0[0])
            t["where"] = min(v["wheres"], key=lambda w: abs(w[0] - fx))[1]
    url = ctx["url"](p)
    ld = {"@context": "https://schema.org", "@type": "CreativeWork", "@id": url, "url": url, "name": p["title"],
          "description": p["summary"], "about": p["sports"], "keywords": p["topics"] + p["languages"] + p["skills"],
          "author": {"@type": "Person", "name": PERSON["name"], "url": SITE}, "creativeWorkStatus": p["status"],
          "dateCreated": p["build"], "datePublished": p["out"], "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": BRAND["name"]},
          "position": p["day"], "subjectOf": {"@type": "Event", "name": p["event"]},
          "hasPart": [{"@type": "CreativeWork", "name": t["kind"] + ": " + t["title"], **({"url": t["href"]} if t.get("href") else {})} for t in T]}
    vd = json.dumps({"day": p["day"], "home": home, "t": ts, "wheres": v["wheres"], "designBoxW": v["design_box_w"],
                     "riderPx": v["rider_px"] or 0, "markLen": v["mark_len"], "motion": {**MOTION.get(key, {}), "play": P, "darts": D},
                     "spec": {k: v[k] for k in ("W", "H", "mode", "path", "S", "S2", "introLap", "I")}},
                    separators=(",", ":")).replace("</", "<\\/")
    rider = v["rider"] or ""
    co_html = ""
    if D:
        rows = "".join(f'<li><b>{esc(d["label"])}</b><span>{d["pts"]} pts</span><i>{d["left"]} left</i></li>' for d in D)
        co_html = (f'<aside class="co" id="co" aria-label="Checkout tracker"><span class="kicker">{m["start"]} checkout</span>'
                   f'<b class="left" id="co-left" aria-live="polite">{m["start"]}</b><ol>{rows}</ol></aside>')
    kick = f"{dl(p)} · {esc(p['sport'])} · {'Built' if p['status'] != 'planned' else 'Build day'} {esc(fmt(p['build']))} · Video {esc(fmt(p['out']))}"
    return f"""<!DOCTYPE html>
<html lang="en-IE"><head>{HEAD}
<title>{ds(p)} · {esc(p['title'])} · Why Trust the Numbers?</title>
<meta name="description" content="{dl(p)} ({esc(p['sport'])}): {esc(p['summary'])}">
<meta name="theme-color" content="#0c1522"><link rel="canonical" href="{url}">
<link rel="alternate" type="application/json" href="projects.json" title="All projects, machine-readable">
<meta property="og:title" content="{ds(p)}: {esc(p['title'])}"><meta property="og:description" content="{esc(p['summary'])}">
{f'<meta property="og:image" content="{SITE}/{p["image"]}">' if p.get("image") else ''}
<script type="application/ld+json">{json.dumps(ld, separators=(",", ":"))}</script>
<style>{VENUE_CSS}{v['css']}{DART_CSS if key == 'dart' else ''}</style></head><body>
<!-- For agents: this page is {dl(p)}. The stops below are in order: the plan, the data, the architecture
     diagram, the checked results, the demo video, the Instagram video, the code and the course skills. Stops marked
     "Not out yet" have no link until they ship. All projects: /projects.json -->
<header class="hud" id="hud"><a class="home" href="{home}" data-back aria-label="Back to the calendar">{mark(ball_of(p), '', 9)}</a>
<div class="ttl-h"><span>{dl(p)} · {esc(p['sport'])}</span><b>{esc(p['title'])}</b></div>
<div class="on" aria-hidden="true"><span>{WORD[key]}</span><b id="on-b">{esc(v['wheres'][0][1])}</b><i></i></div>
<a class="x" href="{home}" data-back aria-label="Back to the calendar">{ICON['x']}</a></header>
<main class="track" id="track"><div class="stage">
<div class="zw" id="zw"><div class="box" id="box">{v['venue']}{route_svg(v, ts, key)}</div>
<div class="rider" id="rider" aria-hidden="true">{rider}</div></div>
<div class="ttl"><span class="kicker">{kick}</span><h1>{esc(p['title'])}</h1>{f'<p class="sub">{esc(p["subtitle"])}</p>' if p.get('subtitle') else ''}</div>
<span class="go" aria-hidden="true">Scroll to start {ICON['down']}</span>
{co_html}<ol class="stops" id="stops" aria-label="Stops along the {esc(p['sport'].lower())} route">{''.join(f'<li class="stop">{card_html(t, t["where"])}</li>' for t in T)}</ol>
<a class="ft" href="{home}" data-back><span>Full time</span>{ICON['up']} Back to the calendar</a>
</div></main>
<dialog class="lb" id="lb" aria-label="Enlarged image"><div class="lbbar"><b class="lbt wm" style="font-size:22px"></b><button data-close aria-label="Close">{ICON['x']}</button></div><img alt=""></dialog>
{gl_dialog(p)}
<script type="application/json" id="vd">{vd}</script>
<script>{VENUE_JS}</script></body></html>"""
