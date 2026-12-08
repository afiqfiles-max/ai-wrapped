#!/usr/bin/env python3
"""ai-wrapped generator: data/wrapped.json + copy/<lang>.json + assets/music.json -> index.html + compositions/*.html

Usage (from the repo root):  python3 build/gen.py [--data data/wrapped.json] [--music assets/music.json]

Every scene is written on its ORIGINAL timeline (the 46.96 s Claude Wrapped cut, 92.9 BPM).
Scenes without data are dropped; the rest are re-laid on the bars of the chosen song and their
internal times are mapped with kit.scene(tbase=..., tk=...). Numbers only come from the data file.
"""
import os, sys, json, math, re, datetime as dt, glob, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ap = argparse.ArgumentParser()
ap.add_argument('--data', default=os.path.join(ROOT, 'data/wrapped.json'))
ap.add_argument('--music', default=os.path.join(ROOT, 'assets/music.json'))
ap.add_argument('--full', action='store_true', help='engine motion blur on (slower render)')
ARGS = ap.parse_args()

# ------------------------------------------------------------------ data + validation
from validate import load_and_check  # noqa: E402
D = load_and_check(ARGS.data, ROOT)
M = json.load(open(ARGS.music))
LANG = D['lang']
C = json.load(open(os.path.join(ROOT, f'copy/{LANG}.json')))
AI = D['ai']['name']
ACC = D['ai'].get('accent') or '#D97757'

INK, PAPER, LAV, LAV2 = '#121018', '#F3F0EA', '#B9B0F4', '#6E5CE6'
CL = ACC

# original timeline: scene i starts at OB[i]; s0 = pickup + 1 bar, s1-s9 = 1 bar, s10-s13 = 2 bars
OB = [0, 3.02, 5.60, 8.19, 10.77, 13.36, 15.94, 18.53, 21.11, 23.70, 26.28, 31.45, 36.62, 41.79, 46.96]
BAR = 4 * 60.0 / M['bpm']
PICKUP = M['first_downbeat']          # seconds from clip start to the first downbeat
NBARS = [None, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 2, 2]


def shade(hexc, f):
    h = hexc.lstrip('#')
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return '#%02X%02X%02X' % (int(r * f), int(g * f), int(b * f))


def T(key, **k):
    k.setdefault('ai', AI)
    return C[key].format(**k)


def NUM(v):
    return f'{v:,}'.replace(',', C['thousands'])


def esc(s):
    return (str(s).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))


def censor(name):
    """2 stars in the middle of every word longer than 3 letters (rule from the original video)."""
    def w(m):
        x = m.group(0)
        if len(x) <= 3:
            return x
        a = math.ceil((len(x) - 2) / 2)
        return x[:a] + '**' + x[a + 2:]
    return re.sub(r'[^\W_]+', w, name)


def date_txt(iso):
    d = dt.date.fromisoformat(iso[:10])
    return C['date'].format(d=d.day, m=C['months'][d.month - 1])


def hhmm(s):
    return s.replace(':', C['time_sep'])


# ------------------------------------------------------------------ which scenes have data
W = D.get('word_duel')
HAS = {
    0: True, 1: True, 2: bool(D.get('first_message')), 3: True, 4: bool(D.get('actions')),
    5: len(D.get('top_tools') or []) >= 3, 6: len(D.get('top_words') or []) >= 3, 7: bool(W),
    8: bool(D.get('hours')) and sum(D['hours']) > 0, 9: bool(D.get('night')), 10: len(D.get('projects') or []) >= 2,
    11: True, 12: bool(D.get('quote')), 13: True,
}
ORDER = [i for i in range(14) if HAS[i]]
NB, START, LEN = {}, {}, {}
t = 0.0
for i in ORDER:
    START[i] = round(t, 3)
    LEN[i] = round(PICKUP + BAR if i == 0 else NBARS[i] * BAR, 3)
    t += LEN[i]
TOTAL = round(t, 3)
TK = {i: LEN[i] / (OB[i + 1] - OB[i]) for i in ORDER}
ROUGH = D.get('source') == 'self'

K.init(os.path.join(ROOT, 'build/gen.py'), brand='custom', total=TOTAL, pal=dict(
    BG=PAPER, INK=INK, B1=LAV2, B2=LAV, PILL=LAV, GREY='#E6E2D8', DARK=INK, YEL=CL, RED='#E5484D', GREEN='#16A34A',
    G0=LAV2, G1='#8E80F0', G2=LAV, logo=None))
from kit import *  # noqa: E402,F401,F403

K.FONTS.append(('Archivo Black', 'ArchivoBlack.ttf', 400, 'normal', 'truetype'))
K.FONTS.append(('Caveat', 'Caveat-VF.ttf', '400 700', 'normal', 'truetype'))
AF = 'ArchivoBlack.ttf'
CAV = 'Caveat-VF.ttf'


def FIT(text, maxw, maxsize, fn=AF):
    return fit(re.sub(r'<[^>]+>', '', text).replace('&times;', 'x').replace('&middot;', '.'), maxw, maxsize, font(fn))


# ------------------------------------------------------------------ worlds
TEXP = 'url(assets/tex/paper.jpg) center/cover'
TEXL = 'url(assets/tex/plaster.jpg) center/cover'
K.WORLDS.update({
    'ink': ('radial-gradient(ellipse 95% 50% at 50% 104%, rgba(110,92,230,.42) 0%, rgba(110,92,230,0) 70%), '
            'radial-gradient(ellipse 80% 60% at 50% 38%, #221D33 0%, #121018 58%, #08070B 100%)', 'dk'),
    'paper': ('radial-gradient(ellipse 85% 60% at 50% 42%, #FCFAF5 0%, #F3F0EA 55%, #D9D3C6 100%)', ''),
    'lav': ('radial-gradient(ellipse 80% 55% at 50% 45%, #D6D0FB 0%, #B9B0F4 50%, #8C7DEA 100%)', ''),
    'room': ('radial-gradient(ellipse 70% 38% at 50% 44%, #241F3D 0%, #0D0B14 60%, #040406 100%)', 'dk'),
    'none': ('transparent', ''),
})
WORLD = {0: 'room', 1: 'ink', 2: 'lav', 3: 'paper', 4: 'ink', 5: 'paper', 6: 'ink', 7: 'paper', 8: 'lav', 9: 'ink',
         10: 'room', 11: 'ink', 12: 'paper', 13: 'ink'}
LIGHT = {i for i, w in WORLD.items() if w in ('paper', 'lav')}


def TEX(kind='paper', op=.22):
    src, mode = (TEXP, 'multiply') if kind == 'paper' else (TEXL, 'soft-light')
    return (f'<div class="bgx" data-qc-ignore style="background:{src};mix-blend-mode:{mode};opacity:{op}"></div>'
            f'<div class="bgx" data-qc-ignore style="background:radial-gradient(ellipse 75% 60% at 50% 48%, rgba(0,0,0,0) 55%, rgba(0,0,0,.28) 100%)"></div>')


A1, A2, A3 = shade(CL, .78), shade(CL, .65), shade(CL, .53)
XCSS = """
.SC .bgx { position:absolute; left:0; top:0; width:1080px; height:1920px; pointer-events:none; }
.SC .ab { font-family:'Archivo Black', sans-serif; font-weight:400; letter-spacing:-.04em; line-height:.9; }
.SC .hand { font-family:Caveat, cursive; font-weight:700; line-height:1; }
.SC .lb { font-family:Inter, sans-serif; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
.SC .sub { font-family:Inter, sans-serif; font-weight:600; letter-spacing:-.01em; }
.SC .cx { position:absolute; left:0; width:1080px; text-align:center; white-space:nowrap; }
.SC .cnt { display:inline-grid; }
.SC .cnt > .cv { grid-area:1/1; justify-self:center; opacity:0; visibility:hidden; }
.SC .tc { display:none; }
.SC .caret { display:inline-block; width:.09em; height:.95em; margin-left:.05em; vertical-align:-.1em; background:currentColor; }
.SC .pill { position:absolute; left:290px; width:500px; height:84px; border-radius:999px; text-align:center; line-height:84px;
  font-family:Inter, sans-serif; font-weight:800; font-size:31px; letter-spacing:-.01em; white-space:nowrap; }
.SC .row { position:absolute; left:0; height:120px; white-space:nowrap; }
.SC .row .n { position:absolute; left:70px; top:14px; font-family:'Archivo Black'; font-size:64px; line-height:1; }
.SC .row .bk { position:absolute; left:140px; top:0; height:112px; padding:0 30px; line-height:116px; font-family:'Archivo Black';
  letter-spacing:-.03em; white-space:nowrap; }
.SC .row .c { position:absolute; top:34px; font-family:Inter; font-weight:800; font-size:36px; letter-spacing:-.01em; }
.SC .ext { text-shadow: 1px 1px 0 #4B3BC4, 2px 2px 0 #4B3BC4, 3px 3px 0 #4B3BC4, 4px 4px 0 #4B3BC4, 5px 5px 0 #4B3BC4, 6px 6px 0 #4B3BC4,
  7px 7px 0 #3A2DA0, 8px 8px 0 #3A2DA0, 9px 9px 0 #3A2DA0, 10px 10px 0 #3A2DA0, 11px 11px 0 #2B2178, 12px 12px 0 #2B2178, 20px 26px 30px rgba(0,0,0,.5); }
.SC .ext2 { text-shadow: 1px 1px 0 @A1@, 2px 2px 0 @A1@, 3px 3px 0 @A1@, 4px 4px 0 @A1@, 5px 5px 0 @A2@, 6px 6px 0 @A2@,
  7px 7px 0 @A2@, 8px 8px 0 @A3@, 9px 9px 0 @A3@, 10px 10px 0 @A3@, 18px 24px 30px rgba(0,0,0,.45); }
.SC .rough { position:absolute; left:0; width:1080px; text-align:center; top:1640px; font-family:Inter; font-weight:800; font-size:24px;
  letter-spacing:.14em; text-transform:uppercase; opacity:.7; }
""".replace('@A1@', A1).replace('@A2@', A2).replace('@A3@', A3)

XJS = """
q(".cv").forEach((e) => { gsap.set(e, { autoAlpha: 0 }); tl.set(e, { autoAlpha: 0 }, 0); tl.set(e, { autoAlpha: 1 }, L(+e.dataset.t)); if (e.dataset.e) tl.set(e, { autoAlpha: 0 }, L(+e.dataset.e)); });
q(".tc").forEach((e) => { tl.set(e, { display: "none" }, 0); tl.set(e, { display: "inline" }, L(+e.dataset.t)); });
q(".caret").forEach((c) => { tl.to(c, { opacity: 0, duration: 0.18, repeat: 40, yoyo: true, ease: "steps(1)" }, 0); });
q(".wp").forEach((e) => { gsap.set(e, { clipPath: "inset(-20% 100% -20% -5%)" }); tl.to(e, { clipPath: "inset(-20% -5% -20% -5%)", duration: +(e.dataset.d || 0.5), ease: "power2.out" }, L(+e.dataset.t)); });
q(".fi").forEach((e) => { gsap.set(e, { autoAlpha: 0, y: 46 }); tl.to(e, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power3.out" }, L(+e.dataset.t)); });
q(".ex").forEach((e) => { tl.to(e, { autoAlpha: 0, filter: "blur(16px)", y: -24, duration: 0.2, ease: "power2.in" }, L(+e.dataset.x)); });
"""


def CX(html, y, t=None, cls='', size=None, color=None, extra='', ex=None, fx='mk'):
    st = f'top:{y}px;' + (f'font-size:{size}px;' if size else '') + (f'color:{color};' if color else '') + extra
    exa = f' ex" data-x="{ex}' if ex is not None else ''
    if fx == 'mk' and t is not None:
        return f'<div class="cx {cls}{exa}" style="{st}">{MK(html, t)}</div>'
    if fx in ('fi', 'wp') and t is not None:
        return f'<div class="cx {cls}{exa}" style="{st}"><span class="{fx}" data-t="{t}" style="display:inline-block">{html}</span></div>'
    return f'<div class="cx {cls}{exa}" style="{st}">{html}</div>'


def HANDC(text, y, t, size, color, rot=-4, maxw=960):
    size = min(size, FIT(text, maxw, size, CAV))
    return (f'<div class="cx hand" style="top:{y}px;font-size:{size}px;color:{color};transform:rotate({rot}deg)">'
            f'<span class="wp" data-t="{t}" style="display:inline-block">{text}</span></div>')


def COUNT(v, t0, dur, fn=NUM):
    n = max(2, int(dur * 24))
    vals = []
    for i in range(n + 1):
        p = i / n
        x = round(v * (1 - (1 - p) ** 3))
        if vals and vals[-1][0] == x:
            continue
        vals.append((x, round(t0 + i / 24, 3)))
    out = ''
    for k, (x, tt) in enumerate(vals):
        e = f' data-e="{vals[k + 1][1]}"' if k + 1 < len(vals) else ''
        out += f'<span class="cv" data-t="{tt}"{e}>{fn(x)}</span>'
    return f'<span class="cnt">{out}</span>'


def TYPEW(text, t0, cps, hl=None):
    out, tt, per = '', t0, 1.0 / cps
    for i, c in enumerate(text):
        ch = '&nbsp;' if c == ' ' else esc(c)
        s = f'<span class="tc" data-t="{round(tt, 3)}">{ch}</span>'
        if hl and i == hl[0]:
            out += '<span class="hq">'
        out += s
        if hl and i == hl[1] - 1:
            out += '</span>'
        if c == ' ':
            out += '<wbr>'
        tt += per
    return out, tt


def HALO(sid, x, y, d, op=.9, blur=60):
    g = 'conic-gradient(from 0deg,#FF6B6B,#FFB347,#FFE66D,#7BE495,#56CCF2,#7C6CF0,#E66BD8,#FF6B6B)'
    return ORN(sid, x, y, d, d, f'<div class="spin" style="width:100%;height:100%;border-radius:50%;background:{g};filter:blur({blur}px);opacity:{op}"></div>', drift=14)


def RINGS(sid, cx, cy, rmax, step, color, op=1, drift=0, n0=1):
    c = ''.join(f'<circle cx="{rmax}" cy="{rmax}" r="{r}" fill="none" stroke="{color}" stroke-width="{step / 2}"/>' for r in range(step * n0, rmax, step))
    return ORN(sid, cx - rmax, cy - rmax, rmax * 2, rmax * 2, f'<svg width="100%" height="100%" viewBox="0 0 {rmax * 2} {rmax * 2}" style="opacity:{op}">{c}</svg>', drift=drift)


def STRIPES(sid, x, y, w, h, color, period=56, ang=90, op=1, extra=''):
    return ORN(sid, x, y, w, h, f'<div style="width:100%;height:100%;opacity:{op};background:repeating-linear-gradient({ang}deg,{color} 0 {period // 2}px,rgba(0,0,0,0) {period // 2}px {period}px);{extra}"></div>', drift=0)


def DOTS(sid, x, y, w, h, color, r=34, period=110, op=1):
    return ORN(sid, x, y, w, h, f'<div style="width:100%;height:100%;opacity:{op};background:radial-gradient(circle,{color} {r}px,rgba(0,0,0,0) {r + 1}px) 0 0/{period}px {period}px"></div>', drift=0)


def SCRIB(sid, x, y, w, h, d, t, color, sw=5, dur=0.7):
    return (f'<svg class="orn" data-qc-ignore data-amp="0" style="left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<path class="draw" data-t="{t}" data-d="{dur}" d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def PILL(y, t, dark=False):
    st = f'background:{INK};color:#fff;' if dark else f'background:#fff;color:{INK};box-shadow:0 14px 30px rgba(0,0,0,.25);'
    return f'<div class="pill pop" data-t="{t}" style="top:{y}px;{st}">{C["pill"]}</div>'


def ROUGHTAG(color):
    return f'<div class="rough" style="color:{color}">{C["rough"]}</div>' if ROUGH else ''


# ------------------------------------------------------------------ AI logo: user file (img) or monogram
LOGO_FILE = D['ai'].get('logo')


def LOGO(color=CL):
    if LOGO_FILE:
        p = os.path.join(ROOT, LOGO_FILE)
        if LOGO_FILE.lower().endswith('.svg'):
            s = open(p).read()
            s = re.sub(r'<\?xml[^>]*>', '', s)
            s = re.sub(r'(<svg\b[^>]*?)\s(width|height)="[^"]*"', r'\1', s)
            s = re.sub(r'(<svg\b[^>]*?)\s(width|height)="[^"]*"', r'\1', s)
            s = s.replace('<svg', '<svg width="100%" height="100%"', 1)
            return f'<div style="width:100%;height:100%">{s}</div>'
        return f'<img src="{LOGO_FILE}" style="width:100%;height:100%;object-fit:contain">'
    ch = esc(AI.strip()[:1].upper())
    return (f'<div style="width:100%;height:100%;border-radius:50%;border:0.09em solid {color};color:{color};display:flex;align-items:center;'
            f'justify-content:center;font-family:\'Archivo Black\';container-type:size"><span style="font-size:60cqh;line-height:1">{ch}</span></div>')


def ROWS(sid, items, y0, gap, t0, step, blk, txt, num_col, cnt_col, size=84, below=False):
    out = ''
    for i, (name, c) in enumerate(items):
        y = y0 + i * gap
        sz = min(size, FIT(name, 780, size))
        w = textw(re.sub(r'<[^>]+>', '', name), sz, AF) + 60
        cx = 140 + w + 26
        cw = textw(re.sub(r'<[^>]+>|&[a-z]+;', 'x', c), 36, 'Inter-ExtraBold.otf')
        cpos = f'left:{cx}px;' if not below and (cx + cw < 920 or (y < 960 and cx + cw < 1040)) else f'left:{142 if below else 140 + w - cw - 30}px;top:122px;'
        out += (f'<div class="row fi" id="{sid}-r{i}" data-t="{round(t0 + i * step, 3)}" style="top:{y}px;width:1080px">'
                f'<span class="n" style="color:{num_col}">{i + 1}</span>'
                f'<span class="bk" style="background:{blk};color:{txt};font-size:{sz}px">{name}</span>'
                f'<span class="c" style="{cpos}color:{cnt_col}">{c}</span></div>')
    return out


def CAMWRAP(sid, inner):
    return f'<div class="cam" id="{sid}-cam">{inner}</div>'


def PUSH2D(sid, t0, t1, s0=1.0, s1=1.05, seed=3, bursts=()):
    return (f'gsap.set("#{sid}-cam", {{ transformOrigin: "540px 900px" }});\n'
            f'tl.fromTo("#{sid}-cam", {{ scale: {s0} }}, {{ scale: {s1}, duration: {round(t1 - t0, 3)}, ease: "sine.inOut" }}, L({t0}));\n'
            f'SHAKE("#{sid}-cam", {t0}, {t1}, 0.15, {seed}, {list(map(list, bursts))});\n')


def SC(id_, i, world, body, js, enter=None, arg=None, css=''):
    scene(id_, START[i], LEN[i], world, body, CAM3D_JS() + js + XJS, enter=enter, enter_arg=arg,
          extra_css=XCSS.replace('.SC', '.' + id_) + css, tbase=OB[i], tk=round(TK[i], 5))


# ================================================================== s0 hook: monitor in a dark room
def s0():
    if W:
        a, b, c = T('s0_label', n=NUM(D['messages'])), T('s0_word', w=esc(W['b']['word'])), T('s0_count', c=W['b']['count'])
    else:
        a, b, c = T('s0_label_alt'), T('s0_word_alt'), T('s0_count_alt', n=NUM(D['messages']))
    loop = T('s0_loop') if D.get('quote') else T('s0_loop_alt')
    scr = (f'<div class="bgx" style="width:820px;height:520px;background:radial-gradient(ellipse 80% 70% at 50% 45%, #D6D0FB 0%, {LAV} 55%, #8C7DEA 100%)"></div>'
           + HALO('s0', -150, -260, 520, .85, 50) + HALO('s0', 470, 300, 520, .85, 50)
           + f'<div class="ex" data-x="2.3">'
           f'<div class="cx lb" style="width:820px;top:62px;font-size:{min(24, FIT(a, 740, 24, "Inter-ExtraBold.otf"))}px;color:{INK}">{a}</div>'
           f'<div class="cx ab" style="width:820px;top:118px;font-size:{min(96, FIT(b, 760, 96))}px;color:{INK}">{b}</div>'
           f'<div class="cx ab ext2" style="width:820px;top:236px;font-size:{min(168, FIT(c, 740, 168))}px;color:{CL}">{c}</div>'
           f'</div>')
    mon = (f'<div id="s0-mon" style="position:absolute;left:110px;top:600px;width:860px;height:560px;border-radius:26px;background:#1A1822;'
           f'box-shadow:0 0 0 3px #2B2838, 0 60px 120px rgba(0,0,0,.7), 0 0 160px rgba(185,176,244,.35)">'
           f'<div id="s0-scr" style="position:absolute;left:20px;top:20px;width:820px;height:520px;border-radius:10px;overflow:hidden">{scr}</div></div>'
           f'<div style="position:absolute;left:470px;top:1160px;width:140px;height:120px;background:linear-gradient(#24212F,#14121B)"></div>'
           f'<div style="position:absolute;left:350px;top:1272px;width:380px;height:26px;border-radius:13px;background:#24212F;box-shadow:0 20px 40px rgba(0,0,0,.6)"></div>')
    wr = f'{esc(AI)} Wrapped'
    top = (f'<div class="ex" data-x="2.3">'
           f'<div class="cx ab" style="top:318px;font-size:70px;color:rgba(243,240,234,.55)">Spotify Wrapped</div>'
           + SCRIB('s0', 250, 330, 580, 80, 'M8 48 C120 30 260 52 380 34 S540 30 572 38', 0.35, CL, 9, 0.35)
           + HANDC(wr, 402, 0.6, 92, CL, -4, 900).replace('data-t="0.6"', 'data-t="0.6" data-d="0.55"')
           + HANDC(loop, 1352, 1.15, 62, '#F3F0EA', -3, 960).replace('data-t="1.15"', 'data-t="1.15" data-d="0.5"')
           + '</div>')
    back = HALO('s0', 140, 380, 800, .28, 120) + DOTS('s0', 0, 1500, 1080, 420, 'rgba(185,176,244,.10)', 14, 60)
    desk = (f'<div style="position:absolute;left:-200px;top:1500px;width:1480px;height:700px;background:linear-gradient(#1B1826,#0A090E);'
            f'border-top:3px solid rgba(185,176,244,.25)"></div>'
            f'<div style="position:absolute;left:60px;top:1600px;width:520px;height:150px;border-radius:18px;background:#1E1B29;box-shadow:inset 0 0 0 3px #2E2A3D"></div>')
    body = STAGE3D('s0', LAYER('s0-lb', -600, back, blur=8) + LAYER('s0-lm', 0, mon + top) + LAYER('s0-lf', 380, desk, blur=6)) + TEX('plaster', .10)
    js = ('CAM("#s0-cam", [[0.01, 2.3, { z: 160, rotationX: 2, y: -10 }, "sine.inOut"], [2.32, 0.68, { z: 905, y: -60, rotationX: 0 }, "power3.in"]]);\n'
          'SHAKE("#s0-cam", 0.01, 3.0, 0.14, 7, [[2.3, 0.6]]);\n')
    SC('s0', 0, 'room', body, js)


# ================================================================== s1 op-art ring tunnel + title
def s1():
    rings = ''
    for i in range(16):
        c = '#F3F0EA' if i % 2 == 0 else LAV
        rings += (f'<div class="rg" data-z="{-i * 360}" style="position:absolute;left:-210px;top:250px;width:1500px;height:1500px;border-radius:50%;'
                  f'border:84px solid {c};box-shadow:0 0 0 3px rgba(0,0,0,.3)"></div>')
    end = (f'<div class="rg" data-z="-5900" style="position:absolute;left:40px;top:500px;width:1000px;height:1000px;border-radius:50%;'
           f'background:conic-gradient(from 0deg,#FF6B6B,#FFB347,#FFE66D,#7BE495,#56CCF2,#7C6CF0,#E66BD8,#FF6B6B);filter:blur(70px)"></div>')
    stage = (f'<div class="st3" style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;perspective:1100px">'
             f'<div id="s1-cam" style="position:absolute;left:0;top:0;width:1080px;height:1920px;transform-style:preserve-3d">{end}{rings}</div></div>')
    year = D['period']['to'][:4]
    per = T('s1_period', a=date_txt(D['period']['from']), b=date_txt(D['period']['to']), d=D['period']['days'])
    name = esc(AI)
    title = (f'<div id="s1-tt" class="ex" data-x="5.12">'
             f'<div class="cx ab ext" style="top:600px;font-size:{min(200, FIT(name, 960, 200))}px;color:#F3F0EA">{MK(name, 3.12)}</div>'
             f'<div class="cx ab ext" style="top:790px;font-size:200px;color:#F3F0EA">{MK("Wrapped", 3.25)}</div>'
             f'<div class="cx ab ext2" style="top:990px;font-size:250px;color:{CL}">{MK(year, 3.42)}</div>'
             f'<div class="cx lb" style="top:1290px;font-size:{min(30, FIT(per, 900, 30, "Inter-ExtraBold.otf"))}px;color:#F3F0EA"><span class="fi" data-t="3.7" style="display:inline-block;background:{INK};padding:12px 26px;border-radius:999px">{per}</span></div>'
             + ROUGHTAG('#F3F0EA') + '</div>')
    body = stage + f'<div class="bgx" data-qc-ignore style="background:radial-gradient(ellipse 60% 40% at 50% 50%, rgba(18,16,24,.75) 0%, rgba(18,16,24,0) 100%)"></div>' + title
    js = ('q(".rg").forEach((r) => tl.set(r, { z: +r.dataset.z }, 0));\n'
          'gsap.set("#s1-cam", { transformOrigin: "540px 1000px" });\n'
          'tl.fromTo("#s1-cam", { z: 0, rotation: 0 }, { z: 1500, rotation: 18, duration: 2.1, ease: "sine.inOut" }, L(3.03));\n'
          'tl.to("#s1-cam", { z: 6200, rotation: 40, duration: 0.47, ease: "power3.in" }, L(5.13));\n'
          'SHAKE("#s1-tt", 3.03, 5.1, 0.2, 9, [[3.1, 1.0]]);\n'
          'gsap.set("#s1-rv", { scale: 0.42, borderRadius: 30, filter: "blur(10px)" });\n'
          'tl.to("#s1-rv", { scale: 1, borderRadius: 0, filter: "blur(0px)", duration: 0.4, ease: "power3.out" }, 0.01);\n')
    SC('s1', 1, 'ink', body, js)


# ================================================================== s2 first message
def s2():
    fm = D['first_message']
    txt = fm['text']
    typed, te = TYPEW(txt, 6.15, max(7, len(txt) / 1.2))
    size = min(130, FIT(txt, 840, 130))
    bw = min(940, max(580, textw(txt, size, AF) + 110))
    bx = (1080 - bw) // 2
    when = dt.datetime.fromisoformat(fm['when'])
    wtxt = f'{C["weekdays"][when.weekday()]}, {date_txt(fm["when"])} &middot; {hhmm(when.strftime("%H:%M"))}'
    bub = (f'<div id="s2-bub" class="pop" data-t="5.85" style="position:absolute;left:{bx}px;top:590px;width:{bw}px;height:230px;border-radius:60px 60px 60px 14px;'
           f'background:#fff;box-shadow:0 40px 80px rgba(60,40,160,.35)">'
           f'<div class="cx ab" style="width:{bw}px;top:{52 + (130 - size) // 2}px;font-size:{size}px;color:{INK}">{typed}<i class="caret" style="color:{LAV2}"></i></div></div>')
    note = (D.get('notes') or {}).get('first') or T('s2_note')
    inner = (HALO('s2', -260, -330, 820, .9, 70) + HALO('s2', 520, 1420, 820, .9, 70) + TEX('paper', .14)
             + CX(T('s2_label'), 330, 5.7, 'lb', 30, INK)
             + CX(wtxt, 900, 6.75, 'sub', 46, INK, fx='fi')
             + bub
             + HANDC(esc(note), 1050, 7.1, 80, LAV2)
             + SCRIB('s2', 640, 1135, 260, 60, 'M6 30 C60 8 120 50 180 24 S240 20 254 28', 7.5, LAV2, 6, 0.35))
    js = PUSH2D('s2', 5.61, 8.19, 1.0, 1.06, 21, [[5.61, 0.8]])
    SC('s2', 2, 'lav', CAMWRAP('s2', inner), js, enter='blur')


# ================================================================== s3 You typed. AI counted.
def s3():
    n = NUM(D['messages'])
    size = FIT(n, 940, 560)
    days = D['period']['days'] or 1
    per = max(1, round(D['messages'] / days))
    sub = T('s3_sub', s=NUM(D['sessions']), d=per) if D.get('sessions') else T('s3_sub_nosess', d=per)
    b = T('s3_b')
    inner = (RINGS('s3', 40, 1960, 560, 70, INK, 1) + RINGS('s3', 1100, 1300, 260, 56, LAV2, .9) + TEX('paper', .22)
             + CX(T('s3_a'), 290, 8.25, 'ab', min(82, FIT(T('s3_a'), 960, 82)), INK)
             + CX(b, 390, 8.55, 'ab', min(82, FIT(b, 960, 82)), LAV2)
             + f'<div class="cx ab ext2" style="top:560px;font-size:{size}px;color:{CL}">{COUNT(D["messages"], 8.95, 1.1)}</div>'
             + CX(T('s3_label'), 1060, 9.6, 'lb', 30, INK)
             + CX(sub, 1120, 9.85, 'sub', min(50, FIT(sub, 960, 50, 'Inter-SemiBold.otf')), INK, fx='fi')
             + PILL(1500, 10.0, dark=True) + ROUGHTAG(INK))
    js = PUSH2D('s3', 8.2, 10.77, 1.0, 1.05, 31, [[8.2, 0.9], [10.05, 0.5]])
    SC('s3', 3, 'paper', CAMWRAP('s3', inner), js, enter='whipV')


# ================================================================== s4 steps the AI took
def s4():
    lines = ['$ npm run build', '$ git commit -m "fix"', '$ ls -la', '$ python3 main.py', '$ git push', '$ npm test',
             '$ cat README.md', '$ mkdir app', '$ curl localhost:3000']
    term = ''
    for k in range(18):
        term += (f'<div class="mono tl" data-qc-ignore style="position:absolute;left:{40 + (k * 211) % 640}px;top:{-120 + k * 120}px;'
                 f'font-family:\'JetBrains Mono\';font-size:30px;color:rgba(185,176,244,{.10 + (k % 3) * .05});white-space:nowrap">{lines[k % len(lines)]}</div>')
    n = NUM(D['actions'])
    size = FIT(n, 1000, 360)
    r = max(1, round(D['actions'] / max(1, D['messages'])))
    lb, b = T('s4_label'), T('s4_b', r=f'<span style="color:{CL}">{r}</span>')
    inner = (f'<div id="s4-term" style="position:absolute;left:0;top:0;width:1080px;height:1920px">{term}</div>' + TEX('plaster', .10)
             + CX(lb, 330, 10.85, 'lb', min(30, FIT(lb, 960, 30, 'Inter-ExtraBold.otf')), LAV)
             + f'<div class="cx ab" style="top:520px;font-size:{size}px;color:#F3F0EA">{COUNT(D["actions"], 11.1, 1.1)}</div>'
             + CX(T('s4_a'), 900, 11.95, 'ab', min(76, FIT(T('s4_a'), 960, 76)), '#F3F0EA')
             + CX(b, 990, 12.2, 'ab', min(76, FIT(b, 960, 76)), '#F3F0EA')
             + PILL(1500, 12.4))
    js = ('tl.fromTo("#s4-term", { y: -240 }, { y: 120, duration: 2.6, ease: "none" }, 0.01);\n'
          + PUSH2D('s4', 10.78, 13.36, 1.0, 1.05, 41, [[11.1, 0.4], [12.2, 0.6]]))
    SC('s4', 4, 'ink', CAMWRAP('s4', inner), js, enter='iris', arg=(540, 960))


SHELL = re.compile(r'^(bash|shell|terminal|run_shell_command|exec|exec_command|run_terminal_cmd|powershell|cmd)$', re.I)


# ================================================================== s5 top tools (3D)
def s5():
    tools = D['top_tools'][:5]
    items = [(esc(x['name']), NUM(x['count'])) for x in tools]
    back = STRIPES('s5', 700, 1420, 600, 700, INK, 60, 90) + STRIPES('s5', -260, 1380, 520, 600, INK, 48, 0, .9)
    title = T('s5_title')
    note = (D.get('notes') or {}).get('tools') or (T('s5_note_shell') if SHELL.match(tools[0]['name']) else T('s5_note', t=tools[0]['name']))
    mid = (CX(title, 300, 13.45, 'ab', min(72, FIT(title, 960, 72)), INK)
           + ROWS('s5', items, 470, 150, 13.6, 0.16, INK, '#F3F0EA', INK, LAV2))
    y_note = 470 + 150 * len(items) + 30
    fore = (HANDC(esc(note), y_note, 14.7, 70, CL, -5, 900)
            + SCRIB('s5', 60, y_note + 150, 200, 70, 'M5 40 C40 5 90 70 140 30 S190 20 196 36', 14.5, LAV2, 6, 0.4))
    bars = ''.join(f'<div class="wb" data-qc-ignore style="position:absolute;left:{i * 120}px;top:0;width:121px;height:1920px;background:{INK}"></div>' for i in range(9))
    body = (TEX('paper', .22) + STAGE3D('s5', LAYER('s5-lb', -500, back, blur=3) + LAYER('s5-lm', 0, mid) + LAYER('s5-lf', 260, fore)) + bars)
    js = ('q(".wb").forEach((b, i) => { gsap.set(b, { scaleY: 1, transformOrigin: i % 2 ? "50% 0%" : "50% 100%" }); tl.to(b, { scaleY: 0, duration: 0.34, ease: "power3.inOut" }, 0.01 + i * 0.025); });\n'
          'CAM("#s5-cam", [[13.37, 2.55, { rotationY: -7, x: 40, z: 90 }, "sine.inOut"]]);\n'
          'gsap.set("#s5-cam", { rotationY: 9, x: -40 });\n'
          'SHAKE("#s5-cam", 13.37, 15.94, 0.15, 51, [[13.6, 0.6]]);\n')
    SC('s5', 5, 'paper', body, js)


# ================================================================== s6 top words (3D)
def s6():
    words = D['top_words'][:5]
    items = [(esc(x['word']), NUM(x['count']) + '&times;') for x in words]
    back = DOTS('s6', 600, 1440, 620, 700, '#F3F0EA', 30, 100, .9) + DOTS('s6', -160, 1420, 520, 600, LAV, 26, 92, .8)
    note = (D.get('notes') or {}).get('words') or T('s6_note', w=words[0]['word'])
    mid = (CX(T('s6_title'), 300, 15.98, 'ab', 72, '#F3F0EA')
           + ROWS('s6', items, 470, 150, 16.1, 0.16, LAV, INK, '#F3F0EA', LAV))
    fore = HANDC(esc(note), 470 + 150 * len(items) + 110, 17.3, 70, CL, -4, 900)
    body = TEX('plaster', .10) + STAGE3D('s6', LAYER('s6-lb', -500, back, blur=3) + LAYER('s6-lm', 0, mid) + LAYER('s6-lf', 240, fore))
    js = ('gsap.set("#s6-cam", { rotationY: -10, rotationX: 4, z: 120 });\n'
          'CAM("#s6-cam", [[15.95, 2.55, { rotationY: 6, rotationX: 0, z: 0, x: -30 }, "power2.out"]]);\n'
          'SHAKE("#s6-cam", 15.95, 18.53, 0.15, 61, [[15.95, 1.1]]);\n')
    SC('s6', 6, 'ink', body, js)


# ================================================================== s7 Wait. seesaw a vs b (3D)
def s7():
    a, b = W['a'], W['b']
    sa, sb = min(104, FIT(a['word'], 290, 104)), min(48, FIT(b['word'], 180, 48))
    plank = (f'<div id="s7-pl" style="position:absolute;left:110px;top:980px;width:860px;height:34px;border-radius:17px;background:{INK};transform-origin:430px 17px">'
             f'<div style="position:absolute;left:10px;top:-300px;width:330px;height:300px;border-radius:20px;background:{INK};box-shadow:0 30px 50px rgba(0,0,0,.35)">'
             f'<div class="cx ab" style="width:330px;top:{46 + (104 - sa) // 2}px;font-size:{sa}px;color:#F3F0EA">{esc(a["word"])}</div>'
             f'<div class="cx ab" style="width:330px;top:172px;font-size:{min(92, FIT(NUM(a["count"]) + "x", 290, 92))}px;color:{LAV}">{NUM(a["count"])}&times;</div></div>'
             f'<div style="position:absolute;left:640px;top:-150px;width:200px;height:150px;border-radius:16px;background:{CL};box-shadow:0 24px 40px rgba(0,0,0,.25)">'
             f'<div class="cx ab" style="width:200px;top:{14 + (48 - sb) // 2}px;font-size:{sb}px;color:#fff">{esc(b["word"])}</div>'
             f'<div class="cx ab" style="width:200px;top:84px;font-size:{min(52, FIT(NUM(b["count"]) + "x", 180, 52))}px;color:{INK}">{NUM(b["count"])}&times;</div></div></div>'
             f'<div style="position:absolute;left:470px;top:1005px;width:0;height:0;border-left:70px solid transparent;border-right:70px solid transparent;border-bottom:150px solid {LAV2}"></div>'
             f'<div style="position:absolute;left:180px;top:1150px;width:720px;height:30px;border-radius:50%;background:rgba(18,16,24,.18);filter:blur(8px)"></div>')
    back = RINGS('s7', 540, 1060, 900, 90, 'rgba(18,16,24,.10)', 1)
    vs = T('s7_vs', a=esc(a['word']), b=esc(b['word']))
    wait = T('s7_wait')
    mid = (f'<div id="s7-wait" class="cx ab" style="top:560px;font-size:{min(240, FIT(wait, 980, 240))}px;color:{INK}">{wait}</div>'
           + f'<div id="s7-g" style="position:absolute;left:0;top:0;width:1080px;height:1920px">' + plank + '</div>'
           + CX(T('s7_label'), 300, 19.35, 'lb', 30, INK)
           + CX(vs, 372, 19.45, 'ab', min(80, FIT(vs, 960, 80)), INK)
           + HANDC(T('s7_note'), 1260, 20.15, 78, LAV2, -3))
    body = TEX('paper', .22) + STAGE3D('s7', LAYER('s7-lb', -500, back, blur=2) + LAYER('s7-lm', 0, mid)) + \
        f'<div id="s7-fl" data-qc-ignore class="bgx" style="background:#fff"></div>'
    js = ('gsap.set("#s7-fl", { autoAlpha: 1 }); tl.set("#s7-fl", { autoAlpha: 1 }, 0); tl.to("#s7-fl", { autoAlpha: 0, duration: 0.16, ease: "power1.out" }, 0.06);\n'
          'gsap.set("#s7-wait", { scale: 1.25 }); tl.to("#s7-wait", { scale: 1, duration: 0.5, ease: "power3.out" }, 0.01);\n'
          'tl.to("#s7-wait", { autoAlpha: 0, filter: "blur(18px)", scale: 0.9, duration: 0.2, ease: "power2.in" }, L(19.2));\n'
          'gsap.set("#s7-g", { autoAlpha: 0, y: -260 }); tl.set("#s7-g", { autoAlpha: 0, y: -260 }, 0);\n'
          'tl.to("#s7-g", { autoAlpha: 1, y: 0, duration: 0.35, ease: "power3.in" }, L(19.25));\n'
          'gsap.set("#s7-pl", { rotation: 0 }); tl.to("#s7-pl", { rotation: -13, duration: 0.9, ease: "elastic.out(1.1,0.45)" }, L(19.6));\n'
          'gsap.set("#s7-cam", { rotationX: 8, z: 0 });\n'
          'CAM("#s7-cam", [[18.55, 2.5, { rotationX: 0, rotationY: -6, z: 110 }, "sine.inOut"]]);\n'
          'SHAKE("#s7-cam", 18.54, 21.11, 0.15, 71, [[18.54, 1.2], [19.62, 1.0]]);\n')
    SC('s7', 7, 'paper', body, js)


# ================================================================== s8 busiest hour (real 24 h histogram)
def s8():
    hrs = D['hours']
    mx = max(hrs)
    peak = hrs.index(mx)
    eve = max(list(range(18, 24)) + [0, 1, 2, 3], key=lambda h: hrs[h])
    bars = ''
    for h in range(24):
        hh = max(6, int(hrs[h] / mx * 400))
        col = CL if h == peak else (LAV2 if h == eve and hrs[h] else INK)
        bars += (f'<div class="hb" data-qc-ignore style="position:absolute;left:{44 + h * 42}px;top:{1220 - hh}px;width:32px;height:{hh}px;'
                 f'border-radius:8px 8px 3px 3px;background:{col}"></div>')
    ticks = ''.join(f'<div class="mono" style="position:absolute;left:{44 + h * 42 - 14}px;top:1240px;width:60px;text-align:center;font-family:\'JetBrains Mono\';font-size:26px;color:{INK}">{h:02d}</div>'
                    for h in (0, 6, 12, 18, 23))
    big = hhmm(f'{peak:02d}:00')
    size = FIT(big, 960, 330)
    buckets = {'morning': sum(hrs[5:12]), 'day': sum(hrs[12:18]), 'night': sum(hrs[18:]) + sum(hrs[:5])}
    note = (D.get('notes') or {}).get('hours') or T('s8_note_' + max(buckets, key=buckets.get))
    inner = (HALO('s8', -300, -360, 820, .8, 70) + HALO('s8', 560, 1500, 760, .8, 70) + TEX('paper', .14)
             + CX(T('s8_label'), 300, 21.2, 'lb', 30, INK)
             + f'<div class="cx ab ext2" style="top:360px;font-size:{size}px;color:{INK}"><span class="bi" data-t="21.35" style="display:inline-block">{big}</span></div>'
             + f'<div id="s8-hist">{bars}</div>' + f'<div class="fi" data-t="21.7" style="position:absolute;left:0;top:0">{ticks}</div>'
             + HANDC(esc(note), 1310, 22.5, 74, LAV2))
    js = ('q(".hb").forEach((b, i) => { gsap.set(b, { scaleY: 0, transformOrigin: "50% 100%" }); tl.to(b, { scaleY: 1, duration: 0.5, ease: "back.out(1.4)" }, L(21.45 + i * 0.025)); });\n'
          + PUSH2D('s8', 21.12, 23.7, 1.0, 1.05, 81, [[21.35, 0.6]]))
    SC('s8', 8, 'lav', CAMWRAP('s8', inner), js, enter='pushX')


# ================================================================== s9 late nights + record day
def s9():
    nt = D['night']
    n = NUM(nt['messages'])
    size = FIT(n, 820, 560)
    moon = (f'<div class="orn" data-qc-ignore data-amp="8" style="left:150px;top:1300px;width:200px;height:200px">'
            f'<div style="width:100%;height:100%;border-radius:50%;box-shadow:-46px 20px 0 0 {LAV};filter:drop-shadow(0 0 40px rgba(185,176,244,.6))"></div></div>')
    stars = ''.join(star('s9', x, y, s, '#F3F0EA', .7) for x, y, s in ((120, 260, 30), (300, 420, 18), (930, 600, 24), (80, 1500, 22), (640, 1620, 16)))
    sub = T('s9_sub', a=hhmm(nt['from']), b=hhmm(nt['to']))
    rec, note = '', ''
    rd = D.get('record_day')
    if rd:
        d = dt.date.fromisoformat(rd['date'])
        r = T('s9_record', wd=C['weekdays'][d.weekday()], date=date_txt(rd['date']), n=NUM(rd['messages'])).replace('<b>', f'<span style="color:{CL}">').replace('</b>', '</span>')
        rec = CX(r, 1060, 25.0, 'ab', min(52, FIT(r, 980, 52)), '#F3F0EA')
        k = (d - dt.date.fromisoformat(D['period']['from'])).days + 1
        if k >= 1:
            note = HANDC(T('s9_note_early' if k <= 3 else 's9_note', k=k), 1180, 25.35, 76, LAV, -3)
    inner = (moon + stars + TEX('plaster', .10)
             + CX(T('s9_label'), 330, 23.8, 'lb', 30, LAV)
             + f'<div class="cx ab ext" style="top:420px;font-size:{size}px;color:#F3F0EA">{COUNT(nt["messages"], 23.95, 0.9)}</div>'
             + CX(sub, 930, 24.5, 'sub', min(50, FIT(sub, 960, 50, 'Inter-SemiBold.otf')), '#F3F0EA', fx='fi')
             + rec + note)
    js = PUSH2D('s9', 23.71, 26.28, 1.04, 1.0, 91, [[23.95, 0.5]])
    SC('s9', 9, 'ink', CAMWRAP('s9', inner), js, enter='blur')


# ================================================================== s10 flying work wall (3D) + ranked projects
WORK = sorted(p for p in glob.glob(os.path.join(ROOT, 'assets/user/work/*')) if p.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')))


def s10():
    import random
    r = random.Random(10)
    projs = D['projects'][:5]
    fr = ''
    for i in range(14):
        land = i in (0, 2, 4, 7, 9, 12)
        w, h = (460, 330) if land else (300, 530)
        z = -400 - i * 260
        side = -1 if i % 2 else 1
        x = 540 + side * (230 + r.random() * 160) - w / 2
        y = 960 + (r.random() - .5) * 900 - h / 2
        if len(WORK) >= 3:
            src = os.path.relpath(WORK[i % len(WORK)], ROOT)
            inner = f'<img src="{src}" style="width:100%;height:100%;object-fit:cover">'
        else:  # typographic tile: censored project name
            p = projs[i % len(projs)]
            nm = esc(censor(p['name']))
            bg, fg = ((LAV, INK), (CL, '#fff'), (PAPER, INK), (LAV2, '#fff'))[i % 4]
            inner = (f'<div style="width:100%;height:100%;background:{bg};color:{fg};padding:28px;display:flex;flex-direction:column;justify-content:flex-end">'
                     f'<div class="lb" style="font-size:20px;opacity:.75">{esc(p["kind"])}</div>'
                     f'<div class="ab" style="font-size:{min(64, FIT(nm, w - 56, 64))}px;line-height:1;margin-top:10px">{nm}</div></div>')
        fr += (f'<div class="wf" data-qc-ignore data-z="{z}" data-ry="{-side * (14 + r.random() * 16):.1f}" style="position:absolute;left:{x:.0f}px;top:{y:.0f}px;width:{w}px;height:{h}px;'
               f'border-radius:18px;overflow:hidden;box-shadow:0 0 0 6px #F3F0EA, 0 40px 80px rgba(0,0,0,.6)">{inner}</div>')
    stage = (f'<div class="st3" style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;perspective:1100px">'
             f'<div id="s10-cam" style="position:absolute;left:0;top:0;width:1080px;height:1920px;transform-style:preserve-3d">{fr}</div></div>')
    unit = T('s10_unit_messages' if D.get('projects_unit') == 'messages' else 's10_unit_steps')
    rows = ROWS('s10', [(esc(censor(p['name'])), f'{esc(p["kind"])} &middot; {NUM(p["count"])} {unit}') for p in projs], 450, 178, 26.6, 0.22,
                '#F3F0EA', INK, '#F3F0EA', LAV, size=64, below=True)
    shade_ = '<div class="bgx" data-qc-ignore style="background:linear-gradient(90deg, rgba(10,9,14,.88) 0%, rgba(10,9,14,.6) 60%, rgba(10,9,14,.2) 100%)"></div>'
    note = (D.get('notes') or {}).get('projects')
    body = (HALO('s10', 140, 560, 800, .35, 120) + stage + shade_ + TEX('plaster', .08)
            + CX(T('s10_title'), 300, 26.4, 'ab', min(72, FIT(T('s10_title'), 960, 72)), '#F3F0EA') + rows
            + (HANDC(esc(note), 450 + 178 * len(projs) + 10, 28.4, 76, CL, -4, 900) if note else ''))
    js = ('q(".wf").forEach((f) => tl.set(f, { z: +f.dataset.z, rotationY: +f.dataset.ry }, 0));\n'
          'gsap.set("#s10-cam", { transformOrigin: "540px 960px" });\n'
          'tl.fromTo("#s10-cam", { z: -200, rotation: -4 }, { z: 4400, rotation: 6, duration: 5.1, ease: "power1.inOut" }, 0.01);\n'
          'SHAKE("#s10-cam", 26.29, 31.45, 0.2, 101, [[26.3, 0.8], [28.4, 0.6]]);\n')
    SC('s10', 10, 'room', body, js, enter='diag')


# ================================================================== s11 your type: op-art badge (3D)
def s11():
    pe = D['persona']
    badge = (f'<div id="s11-bd" style="position:absolute;left:250px;top:430px;width:580px;height:580px">'
             f'<div style="position:absolute;left:85px;top:85px;width:410px;height:410px;transform:rotate(45deg);border-radius:24px;'
             f'background:repeating-linear-gradient(0deg,#F3F0EA 0 22px,{INK} 22px 44px);box-shadow:0 0 0 10px #F3F0EA, 0 50px 90px rgba(0,0,0,.6)"></div>'
             f'<div style="position:absolute;left:150px;top:150px;width:280px;height:280px;transform:rotate(45deg);border-radius:18px;'
             f'background:radial-gradient(circle at 40% 35%, #D6D0FB, {LAV2})"></div>'
             f'<div style="position:absolute;left:215px;top:215px;width:150px;height:150px">{LOGO("#F3F0EA")}</div></div>')
    title = esc(pe['title'])
    band = (f'<div id="s11-band" data-qc-ignore style="position:absolute;left:-40px;top:960px;width:1160px;height:150px;background:{CL};transform:rotate(-3deg);box-shadow:0 30px 60px rgba(0,0,0,.45)">'
            f'<div class="cx ab" style="width:1160px;top:{34 + (92 - min(92, FIT(title, 1000, 92))) // 2}px;font-size:{min(92, FIT(title, 1000, 92))}px;color:#fff">{title}</div></div>')
    chips, x, y = '', 80, 1170
    for k, txt in enumerate((pe.get('chips') or [])[:3]):
        w = textw(txt, 34, 'Inter-ExtraBold.otf') + 58
        if x + w > 1000 and x > 80:
            x, y = 80, y + 80
        chips += (f'<div class="pop" data-t="{32.6 + k * 0.15}" style="position:absolute;left:{x}px;top:{y}px;padding:12px 26px;border-radius:999px;border:3px solid {LAV};'
                  f'font-family:Inter;font-weight:800;font-size:{min(34, FIT(txt, 860, 34, "Inter-ExtraBold.otf"))}px;color:#F3F0EA;white-space:nowrap">{esc(txt)}</div>')
        x += w + 24
    mem = HANDC(T('s11_memory', n=NUM(D['memory_notes'])), max(1340, y + 110), 34.6, 56, LAV, -2) if D.get('memory_notes') else ''
    back = HALO('s11', 110, 290, 860, .75, 80) + STRIPES('s11', -100, 1400, 1300, 600, 'rgba(243,240,234,.10)', 60, 0)
    mid = CX(T('s11_label'), 300, 31.6, 'lb', 32, LAV) + badge + band + chips + mem
    body = TEX('plaster', .10) + STAGE3D('s11', LAYER('s11-lb', -600, back, blur=4) + LAYER('s11-lm', 0, mid))
    js = ('gsap.set("#s11-bd", { rotationY: -100, scale: 0.6, autoAlpha: 0 }); tl.set("#s11-bd", { rotationY: -100, scale: 0.6, autoAlpha: 0 }, 0);\n'
          'tl.to("#s11-bd", { rotationY: 0, scale: 1, autoAlpha: 1, duration: 0.9, ease: "back.out(1.3)" }, L(31.55));\n'
          'tl.to("#s11-bd", { rotationY: 16, duration: 4.0, ease: "sine.inOut" }, L(32.5));\n'
          'gsap.set("#s11-band", { xPercent: -110 }); tl.set("#s11-band", { xPercent: -110 }, 0);\n'
          'tl.to("#s11-band", { xPercent: 0, duration: 0.45, ease: "power4.out" }, L(32.15));\n'
          'gsap.set("#s11-cam", { z: 260, rotationX: 10 });\n'
          'CAM("#s11-cam", [[31.46, 1.2, { z: 0, rotationX: 0 }, "power3.out"], [32.7, 3.9, { rotationY: -5, z: 70 }, "sine.inOut"]]);\n'
          'SHAKE("#s11-cam", 31.46, 36.62, 0.15, 111, [[31.46, 1.1], [32.15, 0.9]]);\n')
    SC('s11', 11, 'ink', body, js, enter='arc')


# ================================================================== s12 payoff: paraphrased message
def s12():
    qt = D['quote']
    rest = qt['paraphrase']
    hl = None
    if qt.get('highlight') and qt['highlight'] in rest:
        a = rest.index(qt['highlight'])
        hl = (a, a + len(qt['highlight']))
    typed, te = TYPEW(rest, 37.6, 22, hl=hl)
    te = min(te, 40.6)
    card = (f'<div id="s12-card" class="fi" data-t="37.2" style="position:absolute;left:80px;top:540px;width:920px;height:380px;border-radius:40px;background:#fff;'
            f'box-shadow:0 50px 100px rgba(18,16,24,.25), 0 0 0 3px rgba(18,16,24,.06)">'
            f'<div class="lb" style="position:absolute;left:56px;top:50px;font-size:24px;color:{LAV2}">{T("s12_label")}</div>'
            f'<div class="sub" style="position:absolute;left:56px;top:110px;width:808px;font-size:{68 if len(rest) <= 52 else 56}px;line-height:1.22;color:{INK};white-space:normal">'
            f'{typed}<i class="caret" style="color:{LAV2}"></i></div></div>')
    if W:
        h1 = T('s12_a', w=esc(W['b']['word']))
        h2 = T('s12_b_once') if W['b']['count'] == 1 else T('s12_b', c=W['b']['count'])
    else:
        h1, h2 = T('s12_a_alt'), T('s12_b_alt')
    inner = (RINGS('s12', 1080, 1760, 560, 64, INK, 1) + STRIPES('s12', -140, 1500, 420, 420, LAV2, 40, 45, .8) + TEX('paper', .22)
             + CX(h1, 280, 36.75, 'ab', min(80, FIT(h1, 960, 80)), INK)
             + CX(h2, 372, 36.9, 'ab', min(80, FIT(h2, 960, 80)), INK)
             + card
             + HANDC(T('s12_agree'), 1040, round(te + 0.3, 2), 110, LAV2))
    css = f'\n.s12 .hq {{ background:{CL}; color:#fff; border-radius:6px; }}'
    js = PUSH2D('s12', 36.63, 41.79, 1.0, 1.06, 121, [[36.63, 0.7], [te + 0.1, 0.6]])
    SC('s12', 12, 'paper', CAMWRAP('s12', inner), js, enter='pushY', css=css)
    return te


# ================================================================== s13 Wrapped summary card + halo rays
def s13():
    year = D['period']['to'][:4]
    rays = ORN('s13', -460, -40, 2000, 2000, '<div class="spin" style="width:100%;height:100%;border-radius:50%;'
               'background:repeating-conic-gradient(from 0deg, rgba(185,176,244,.22) 0deg 6deg, rgba(0,0,0,0) 6deg 18deg)"></div>', drift=0)

    def col(title, xs, x, maxw=360):
        fs = max(34, min([50] + [FIT(f'{i + 1} {n}', maxw, 50) for i, n in enumerate(xs)]))
        def cut(i, n):  # names that still do not fit at the floor size end with an ellipsis
            while len(n) > 4 and textw(f'{i + 1} {n}', fs, AF) > maxw:
                n = n[:-2].rstrip() + '…'
            return n
        xs = [cut(i, n) for i, n in enumerate(xs)]
        return (f'<div style="position:absolute;left:{x}px;top:330px">'
                f'<div class="lb" style="font-size:22px;color:{INK};opacity:.7">{title}</div>'
                + ''.join(f'<div class="ab" style="margin-top:14px;font-size:{fs}px;color:{INK};white-space:nowrap">{i + 1} {n}</div>' for i, n in enumerate(xs)) + '</div>')
    cols = ''
    if D.get('projects'):
        cols += col(T('s13_projects'), [esc(censor(p['name'])) for p in D['projects'][:3]], 60)
    elif D.get('top_tools'):
        cols += col(T('s13_tools'), [esc(x['name']) for x in D['top_tools'][:3]], 60)
    if D.get('top_words'):
        cols += col(T('s13_words'), [esc(x['word']) for x in D['top_words'][:3]], 470, 320)
    pt = esc(D['persona']['title']).split(' ', 1)
    ptxt = '<br>'.join(pt)
    pfs = min([54] + [FIT(x, 330, 54) for x in pt])
    foot = [T('s13_days', n=D['period']['days'])]
    if D.get('sessions'):
        foot.insert(0, T('s13_sessions', n=NUM(D['sessions'])))
    if D.get('actions'):
        foot.append(T('s13_steps', n=NUM(D['actions'])))
    foot = ' &middot; '.join(foot) + (f' &middot; {C["rough"]}' if ROUGH else '')
    wr = f'{esc(AI)} Wrapped {year}'
    card = (f'<div id="s13-card" style="position:absolute;left:120px;top:300px;width:840px;height:1060px;border-radius:44px;overflow:hidden;'
            f'background:radial-gradient(ellipse 90% 60% at 30% 20%, #D6D0FB 0%, {LAV} 55%, #9D90EE 100%);box-shadow:0 60px 120px rgba(0,0,0,.6)">'
            + f'<svg style="position:absolute;left:560px;top:-250px" width="440" height="440" viewBox="0 0 440 440">'
            + ''.join(f'<circle cx="220" cy="220" r="{r}" fill="none" stroke="{INK}" stroke-width="18"/>' for r in range(36, 220, 34)) + '</svg>'
            + f'<div style="position:absolute;left:60px;top:64px;width:110px;height:110px">{LOGO(CL)}</div>'
            f'<div class="ab" style="position:absolute;left:60px;top:200px;font-size:{min(72, FIT(wr, 720, 72))}px;color:{INK};white-space:nowrap">{wr}</div>'
            + cols
            + f'<div style="position:absolute;left:60px;top:640px;width:720px;height:4px;background:{INK};opacity:.2"></div>'
            f'<div class="lb" style="position:absolute;left:60px;top:680px;font-size:22px;color:{INK};opacity:.7">{T("s13_messages")}</div>'
            f'<div class="ab" style="position:absolute;left:60px;top:720px;font-size:{min(120, FIT(NUM(D["messages"]), 380, 120))}px;color:{INK}">{NUM(D["messages"])}</div>'
            f'<div class="lb" style="position:absolute;left:470px;top:680px;font-size:22px;color:{INK};opacity:.7">{T("s13_type")}</div>'
            f'<div class="ab" style="position:absolute;left:470px;top:726px;font-size:{pfs}px;line-height:1;color:{INK}">{ptxt}</div>'
            f'<div class="sub" style="position:absolute;left:60px;top:930px;font-size:{min(30, FIT(re.sub("&middot;", ".", foot), 720, 30, "Inter-SemiBold.otf"))}px;color:{INK};opacity:.75;white-space:nowrap">{foot}</div>'
            '</div>')
    fm = D.get('first_message')
    if fm and D.get('sessions') and len(fm['text']) <= 14:
        loop = T('s13_loop', n=NUM(D['sessions'] + 1), w=esc(fm['text']))
    else:
        loop = T('s13_loop_alt')
    body = (HALO('s13', 40, 330, 1000, .55, 90) + rays + TEX('plaster', .08)
            + STAGE3D('s13', LAYER('s13-lm', 0, card))
            + HANDC(loop, 1395, 43.4, 66, '#F3F0EA', -2)
            + PILL(1500, 43.0))
    js = ('gsap.set("#s13-card", { rotationY: -70, rotationX: 18, y: 260, autoAlpha: 0, transformOrigin: "50% 60%" }); tl.set("#s13-card", { rotationY: -70, rotationX: 18, y: 260, autoAlpha: 0 }, 0);\n'
          'tl.to("#s13-card", { rotationY: -8, rotationX: 4, y: 0, autoAlpha: 1, duration: 0.95, ease: "back.out(1.2)" }, L(41.85));\n'
          'tl.to("#s13-card", { rotationY: 9, rotationX: -2, duration: 4.1, ease: "sine.inOut" }, L(42.8));\n'
          'CAM("#s13-cam", [[41.8, 5.1, { z: 70 }, "sine.inOut"]]);\n'
          'SHAKE("#s13-cam", 41.8, 46.9, 0.12, 131, [[41.85, 0.8]]);\n'
          'tl.to("#s13-rv", { autoAlpha: 0, duration: 0.5, ease: "power1.in" }, L(46.4));\n')
    SC('s13', 13, 'ink', body, js, enter='iris', arg=(540, 900))


# ================================================================== story chrome (Wrapped format marker)
def chrome():
    segs = ''
    sc = ORDER[1:]
    n = len(sc)
    w = (1000 - (n - 1) * 8) / n
    for k, i in enumerate(sc):
        segs += (f'<div style="position:absolute;left:{40 + k * (w + 8):.1f}px;top:132px;width:{w:.1f}px;height:6px;border-radius:3px;overflow:hidden">'
                 f'<div style="position:absolute;inset:0;background:currentColor;opacity:.32"></div>'
                 f'<div class="sg" data-a="{START[i]}" data-b="{round(START[i] + LEN[i], 3)}" style="position:absolute;inset:0;background:currentColor"></div></div>')
    icons = ('<svg data-qc-ignore style="position:absolute;left:34px;top:170px" width="50" height="50" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5"/><path d="m12 19-7-7 7-7"/></svg>'
             f'<div data-qc-ignore style="position:absolute;left:516px;top:170px;width:50px;height:50px">{LOGO("currentColor")}</div>'
             '<svg data-qc-ignore style="position:absolute;left:996px;top:170px" width="50" height="50" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M11 5 6 9H2v6h4l5 4V5z"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>')
    body = f'<div id="chrome-w" data-qc-ignore style="position:absolute;left:0;top:0;width:1080px;height:260px;color:#F3F0EA">{segs}{icons}</div>'
    js = 'q(".sg").forEach((s) => { gsap.set(s, { scaleX: 0, transformOrigin: "0% 50%" }); tl.to(s, { scaleX: 1, duration: +s.dataset.b - +s.dataset.a, ease: "none" }, L(+s.dataset.a)); });\n'
    for i in sc:
        js += f'tl.set("#chrome-w", {{ color: "{INK if i in LIGHT else "#F3F0EA"}" }}, L({START[i]}));\n'
    s1 = START[sc[0]]
    js += f'gsap.set("#chrome-w", {{ autoAlpha: 0 }}); tl.to("#chrome-w", {{ autoAlpha: 1, duration: 0.3 }}, L({round(s1 + 0.23, 3)})); tl.to("#chrome-w", {{ autoAlpha: 0, duration: 0.4 }}, L({round(TOTAL - 0.56, 3)}));\n'
    scene('chrome', s1, round(TOTAL - s1, 3), 'none', body, js)


SFX = [  # (file in assets/sfx without .mp3, ORIGINAL-timeline second, volume[, duration])
    ('stamp', 0.36, .22), ('whoosh-short', 2.5, .4), ('impact-bass-1', 3.02, .45),
    ('whoosh-cinematic', 4.95, .3), ('type', 6.15, .3, .6), ('pop', 5.85, .25),
    ('whoosh-short', 8.15, .35), ('reel', 8.95, .3, 1.1), ('pop', 10.0, .2),
    ('whoosh-short', 10.75, .35), ('reel', 11.1, .3, 1.1),
    ('whoosh-short', 13.36, .35), ('tap', 13.6, .25), ('tap', 13.76, .25), ('tap', 13.92, .25), ('tap', 14.08, .25), ('tap', 14.24, .25),
    ('impact-bass-1', 15.94, .3, 1.0), ('tap', 16.1, .25), ('tap', 16.26, .25), ('tap', 16.42, .25), ('tap', 16.58, .25), ('tap', 16.74, .25),
    ('stamp', 18.55, .35), ('whoosh-short', 19.25, .3), ('stamp', 19.62, .4),
    ('whoosh-short', 21.11, .28), ('pop', 21.4, .2),
    ('chime', 23.72, .25), ('reel', 23.95, .25, 0.9),
    ('whoosh-cinematic', 26.28, .35), ('tap', 26.6, .25), ('tap', 26.82, .25), ('tap', 27.04, .25), ('tap', 27.26, .25), ('tap', 27.48, .25), ('sparkle', 28.4, .2),
    ('impact-bass-1', 31.45, .4), ('whoosh-short', 32.15, .35), ('sparkle', 34.6, .2),
    ('whoosh-short', 36.62, .35), ('type', 37.75, .25, 2.3), ('sparkle', 40.4, .25),
    ('chime', 41.8, .3), ('pop', 43.0, .2),
]


def remap(t0):
    """original-timeline second -> new timeline (None when its scene was dropped)."""
    for i in range(14):
        if OB[i] - 0.06 <= t0 < OB[i + 1] - 0.06:
            if i not in START:
                return None
            return round(START[i] + max(0.0, t0 - OB[i]) * TK[i], 3)
    return None


def music_clip():
    """cut the song to the video length (start offset from music.json) with a short fade-out."""
    out = os.path.join(ROOT, 'assets/music/_clip.wav')
    src = os.path.join(ROOT, M['file'])
    import subprocess
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(M.get('start', 0)), '-t', str(TOTAL), '-i', src,
                    '-af', f'afade=t=out:st={max(0, TOTAL - 1.2):.2f}:d=1.2', '-ar', '48000', '-ac', '2', out], check=True)
    return 'assets/music/_clip.wav'


if __name__ == '__main__':
    os.makedirs(f'{ROOT}/compositions', exist_ok=True)
    for f in os.listdir(f'{ROOT}/compositions'):
        os.remove(f'{ROOT}/compositions/{f}')
    FN = {0: s0, 1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10, 11: s11, 12: s12, 13: s13}
    for i in ORDER:
        FN[i]()
    chrome()
    sfx = []
    for s in SFX:
        nt = remap(s[1])
        if nt is not None:
            sfx.append((s[0], nt) + tuple(s[2:]))
    K.index(sfx, title=f'{AI} Wrapped', vo=music_clip(), bg=INK, motion_blur='on' if ARGS.full else 'off', lang=LANG)
    print(f'ok {len(ORDER)} scenes ({", ".join("s%d" % i for i in ORDER)}), {TOTAL:.2f} s, {len(sfx)} sfx, bar {BAR:.3f} s')
