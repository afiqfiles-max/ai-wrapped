#!/usr/bin/env python3
"""kit.py: shared motion helpers for ai-wrapped (HyperFrames compositions written from Python).

build/gen.py calls K.init(__file__, total=...) with its palette, then uses MK, ORN, LAYER, STAGE3D, CAM, SHAKE,
scene() and index(). Times are seconds on each scene's ORIGINAL timeline; scene(tbase=, tk=) maps them to the
new timeline through L(t) in the PRELUDE, so scenes can be dropped, shifted and stretched to another song.
Layout is 9:16 (1080x1920); keep text inside y 220-1440 and away from the right button column."""
import os, re, json, random, base64

# ------------------------------------------------------------------ palet (token) per brand
BRANDS = {
    'custom': dict(BG='#F3F0EA', INK='#121018', B1='#6E5CE6', B2='#B9B0F4', PILL='#B9B0F4', GREY='#E6E2D8', DARK='#121018',
                   YEL='#D97757', RED='#E5484D', GREEN='#16A34A', G0='#6E5CE6', G1='#8E80F0', G2='#B9B0F4', logo=None),
}
PAL = dict(BRANDS['custom'])
ROOT = None
TOTAL = 0.0
SCENES = []
UNDERLAY = set()  # adegan ber-enter dorong (pushX/pushY/whipV): adegan sebelumnya ditahan di bawahnya, tanpa frame hitam
FONTS = [  # family, file di assets/fonts, weight, style, format — di-embed base64 (preview origin null gagal muat URL relatif)
    ('Inter', 'Inter-SemiBold.otf', 600, 'normal', 'opentype'), ('Inter', 'Inter-Bold.otf', 700, 'normal', 'opentype'),
    ('Inter', 'Inter-ExtraBold.otf', 800, 'normal', 'opentype'), ('Inter', 'Inter-Black.otf', 900, 'normal', 'opentype'),
    ('Inter Display', 'InterDisplay-ExtraBold.otf', 800, 'normal', 'opentype'), ('Inter Display', 'InterDisplay-Black.otf', 900, 'normal', 'opentype'),
    ('JetBrains Mono', 'JetBrainsMono-VF.ttf', '100 800', 'normal', 'truetype')]


def _apply_pal():
    g = globals()
    for k, v in PAL.items():
        if k != 'logo':
            g[k] = v
    g['GRAD'] = f'linear-gradient(100deg,{PAL["G0"]} 0%,{PAL["G1"]} 50%,{PAL["G2"]} 100%)'


def init(gen_file, brand='custom', total=0.0, pal=None):
    """ROOT = induk folder generator (proyek/build/gen.py -> proyek). brand: kunci BRANDS; pal: timpa token.
    Panggil SEBELUM `from motion_kit import *` supaya konstanta palet (INK, B1, ...) ikut brand."""
    global ROOT, TOTAL
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(gen_file)))
    TOTAL = total
    PAL.clear(); PAL.update(BRANDS.get(brand, BRANDS['custom'])); PAL.update(pal or {})  # brand tanpa entri BRANDS: palet dari BRIEF lewat pal=
    _apply_pal()
    SCENES.clear(); UNDERLAY.clear(); ORN_COUNT.clear(); _FONT.clear()


def P(s):
    """isi token @KEY@ dari palet (CSS/JS)."""
    for k, v in PAL.items():
        if isinstance(v, str):
            s = s.replace(f'@{k}@', v)
    return s


# ------------------------------------------------------------------ ukur teks (Pillow)
_FONT = {}


def font(fn):
    from PIL import ImageFont
    if fn not in _FONT:
        _FONT[fn] = ImageFont.truetype(f'{ROOT}/assets/fonts/{fn}', 100)
    return _FONT[fn]


def fit(text, maxw, maxsize, f=None):
    """ukuran font terbesar <= maxsize supaya text muat maxw px (default Inter Display Black)."""
    f = f or font('InterDisplay-Black.otf')
    return min(maxsize, int(maxw / (f.getlength(text) / 100.0)))


def textw(text, size, fn='InterDisplay-Black.otf'):
    return int(font(fn).getlength(text) / 100.0 * size)


# ------------------------------------------------------------------ primitif
def ICON(n):
    s = open(f'{ROOT}/assets/icons/{n}.svg').read()
    s = re.sub(r'#000000|#000\b', 'currentColor', s, flags=re.I)
    s = re.sub(r'width="24"', 'width="100%"', s, count=1)
    s = re.sub(r'height="24"', 'height="100%"', s, count=1)
    return s


STAR = '<svg viewBox="0 0 100 100" width="100%" height="100%"><path d="M50 0 C54 34 66 46 100 50 C66 54 54 66 50 100 C46 66 34 54 0 50 C34 46 46 34 50 0Z" fill="currentColor"/></svg>'


def B64(fn):
    return base64.b64encode(open(f'{ROOT}/assets/fonts/{fn}', 'rb').read()).decode()


def J(s, **kw):
    for k, v in kw.items():
        s = s.replace(f'@{k}@', str(v))
    return s


def fmt(t, **k):
    for a, b in k.items():
        t = t.replace('%(' + a + ')s', str(b))
    return t


def MK(html, t, cls='', style=''):
    """mask rise: teks naik dari balik garis pada detik t."""
    return f'<span class="mk {cls}" style="{style}"><span class="mi" data-t="{t}">{html}</span></span>'


def TYPE(text, t0, per):
    return ''.join(f'<b class="ch" data-t="{round(t0 + i * per, 3)}">{"&nbsp;" if c == " " else c}</b>' for i, c in enumerate(text))


def TYPE_AT(ct):
    return ''.join(f'<b class="ch" data-t="{t}">{c}</b>' for c, t in ct)


def LOGO(path=None, color='#fff'):
    """logo svg mono (currentColor). path default = logo brand."""
    s = open(f'{ROOT}/{path or PAL["logo"]}').read()
    s = re.sub(r'height="1em"|width="1em"', '', s)
    s = s.replace('<svg ', '<svg width="100%" height="100%" ', 1)
    return f'<div style="width:100%;height:100%;color:{color}">{s}</div>'


def MW(color='#fff'):
    """logo brand mono ."""
    return LOGO(None, color)


# ------------------------------------------------------------------ ornamen (bebas posisi; data-qc-ignore, drift)
ORN_COUNT = {}


def ORN(sid, x, y, w, h, html, style='', drift=10):
    k = ORN_COUNT.get(sid, 0)
    ORN_COUNT[sid] = k + 1
    return (f'<div class="orn" id="{sid}-o{k}" data-qc-ignore data-amp="{drift}" '
            f'style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;{style}">{html}</div>')


def blob(sid, x, y, d, color, op=.5, drift=30):
    return ORN(sid, x, y, d, d, f'<div style="width:100%;height:100%;border-radius:50%;background:radial-gradient(circle at 40% 35%,{color} 0%,rgba(255,255,255,0) 70%);opacity:{op}"></div>', drift=drift)


def mlogo(sid, x, y, s, color, op=.12, drift=16):
    return ORN(sid, x, y, s, s, f'<div style="opacity:{op}">{LOGO(None, color)}</div>', drift=drift)


def star(sid, x, y, s, color, op=1):
    return ORN(sid, x, y, s, s, f'<div class="spin" style="width:100%;height:100%;color:{color};opacity:{op}">{STAR}</div>')


COLS = ['#E040FB', '#F4C400', '#FF5A36', '#3D5AFE', '#26C6DA', '#FF4081']


def CONF(sid, x, y, t, n=26, spread=520, up=380, seed=1):
    r = random.Random(seed)
    out = ''
    for i in range(n):
        w, h = r.choice([(16, 30), (22, 22), (12, 12), (14, 34)])
        rad = r.choice(['3px', '50%', '2px'])
        dx = int((r.random() - .5) * spread * 2)
        dy = -int(120 + r.random() * up)
        out += (f'<i class="cf" data-qc-ignore data-t="{t}" data-dx="{dx}" data-dy="{dy}" data-rot="{int((r.random() - .5) * 900)}" '
                f'style="position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;border-radius:{rad};background:{r.choice(COLS)}"></i>')
    return out


# ------------------------------------------------------------------ komponen teks
def SCR(text, x, y, size, t, color=None, extra=''):
    """frasa script miring (Playfair Italic), mask rise."""
    return f'<div class="scr" style="left:{x}px;top:{y}px;font-size:{size}px;color:{color or PAL["INK"]};{extra}">{MK(text, t)}</div>'


def BIG(text, x, y, size, t, cls='', color=None, hl=None):
    """judul besar Inter Display 900. cls='grad' = teks gradien: kelas di span DALAM mask (L1/M2)."""
    c = f'color:{color};' if color else ''
    if hl is not None:
        inner = f'<span class="hlw bi" data-t="{t}"><span class="{cls}">{text}</span><i class="hlb" data-qc-ignore data-t="{hl}"></i></span>'
        return f'<div class="t big" style="left:{x}px;top:{y}px;font-size:{size}px;{c}">{inner}</div>'
    return f'<div class="t big" style="left:{x}px;top:{y}px;font-size:{size}px;{c}">{MK(f"<span class=\"{cls}\">{text}</span>", t)}</div>'


def CHIP(text, x, y, t, dark=False):
    st = 'background:rgba(255,255,255,.14);color:#CDE3FF;' if dark else ''
    return f'<div class="chip" style="left:{x}px;top:{y}px;{st}">{MK(text, t)}</div>'


def ARROW(sid, x, y, w, h, d, t, color=None, sw=6, dur=0.6, head=True):
    """panah tangan (svg path digambar saat t). d = (path badan, path kepala)."""
    color = color or PAL['INK']
    hd = ''
    if head:
        hd = f'<path class="draw" data-t="{t + dur - 0.05}" data-d="0.18" d="@H@" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
    return (f'<svg class="orn" data-qc-ignore data-amp="0" style="left:{x}px;top:{y}px;overflow:visible" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<path class="draw" data-t="{t}" data-d="{dur}" d="{d[0]}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
            + hd.replace('@H@', d[1]) + '</svg>')


def FLYJS(sel, t, rx=0, ry=-50, y0=120, rot=0, ry2=0, dur=3.0, ease='power3.out'):
    """objek 3D terbang masuk lalu berayun pelan (JS)."""
    return (f'gsap.set("{sel}", {{ transformPerspective: 1500, rotationX: {rx}, rotationY: {ry}, rotation: {rot}, y: {y0}, autoAlpha: 0 }});\n'
            f'tl.to("{sel}", {{ rotationX: 0, rotationY: {ry2 - 8 if ry else 0}, y: 0, autoAlpha: 1, duration: 0.65, ease: "{ease}" }}, L({t}));\n'
            f'tl.to("{sel}", {{ rotationY: {ry2}, duration: {dur}, ease: "sine.inOut" }}, L({t + 0.65}));\n')


def MOON(sid, x, y, d, t):
    return (f'<div id="{sid}-moon" data-qc-ignore style="position:absolute;left:{x}px;top:{y}px;width:{d}px;height:{d}px;border-radius:50%;'
            f'box-shadow:-{d // 5}px {d // 12}px 0 0 {PAL["YEL"]};filter:drop-shadow(0 0 30px rgba(244,255,0,.55))"></div>')


def STRIP(sid, items, pans, x0=280, gap=700, top=640, w=520, h=330, label_top=1000, label_color='#CDE3FF', settle=0.45, fade=0.3):
    """strip panel yang dipan ke kiri (M4/M5). items = [(label, inner_html, t_muncul)], pans = [t_pan1, t_pan2, ...].
    Tiap panel + label = satu grup yang tampil HANYA saat di dalam frame (tidak ada error OUT layout_audit).
    Daftar VO cepat (<0,8 dtk per item)? jangan pakai STRIP: tampilkan berdampingan dan sorot bergantian (M5).
    return (html, js)."""
    html = ''
    for i, (lab, inner, t) in enumerate(items):
        x = x0 + i * gap
        html += (f'<div class="grp" id="{sid}-g{i}" style="position:absolute;left:0;top:0"><div class="it" id="{sid}-i{i}" data-t="{t}" style="position:absolute;left:{x}px;top:{top}px;width:{w}px;height:{h}px">{inner}</div>'
                 f'<div class="dash" style="left:{x}px;width:{w}px;top:{label_top}px;text-align:center;color:{label_color}">{MK("— " + lab + " —", t + 0.1)}</div></div>')
    html = f'<div id="{sid}-strip" style="position:absolute;left:0;top:0;width:{x0 + len(items) * gap + w}px;height:1920px">{html}</div>'
    js = f'q(".it").forEach((e) => {{ const t = +e.dataset.t; gsap.set(e, {{ autoAlpha: 0, y: 80, scale: 0.8 }}); tl.to(e, {{ autoAlpha: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.6)" }}, L(t - 0.15)); }});\n'
    if len(items) > 1:
        js += f'gsap.set([{", ".join(f"{chr(34)}#{sid}-g{i}{chr(34)}" for i in range(1, len(items)))}], {{ autoAlpha: 0 }});\n'
    for k, tp in enumerate(pans):
        js += (f'tl.set("#{sid}-g{k + 1}", {{ autoAlpha: 1 }}, L({round(tp + settle, 3)})); '
               f'tl.to("#{sid}-g{k}", {{ autoAlpha: 0, duration: {fade} }}, L({round(tp + 0.1, 3)}));\n'
               f'tl.to("#{sid}-strip", {{ x: {-(k + 1) * gap}, duration: 0.55, ease: "power3.inOut" }}, L({tp}));\n')
    return html, js


# ------------------------------------------------------------------ kamera 3D berlapis (Dongker v3, 2026-12-03)
# Panggung: STAGE3D (perspective) > #<sid>-cam (preserve-3d, yang digerakkan CAM/SHAKE) > LAYER (z per lapis).
# Tiap LAYER diberi skala kompensasi (P - z) / P, jadi frame diam = tata letak 2D yang didesain; parallax
# baru muncul saat kamera bergerak. z > 0 = latar depan (dekat kamera), z < 0 = latar belakang.
# Blur bawaan HF melewati 3D: root index data-motion-blur="off", render lewat scripts/snaprender_mb.py.
# Cara pakai lengkap + angka acuan: references/camera-3d.md.
def LAYER(lid, z, inner, blur=0, extra=''):
    """satu lapis kedalaman. blur = DOF statis (px): latar depan/belakang kabur, subjek tajam."""
    f = f'filter:blur({blur}px);' if blur else ''
    return (f'<div id="{lid}" class="L3" data-z="{z}" style="position:absolute;left:0;top:0;width:100%;height:100%;'
            f'{f}{extra}">{inner}</div>')


def STAGE3D(sid, layers, persp=1100, w=1080, h=1920):
    """panggung 3D satu adegan. layers = gabungan LAYER(...). Kamera = #<sid>-cam."""
    return (f'<div class="st3" style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;overflow:hidden;'
            f'perspective:{persp}px;perspective-origin:50% 50%"><div id="{sid}-cam" style="position:absolute;left:0;top:0;'
            f'width:{w}px;height:{h}px;transform-style:preserve-3d">{layers}</div></div>')


def CAM3D_JS(persp=1100):
    """JS adegan (tambahkan ke js scene). Waktu = detik absolut, diubah lewat L() PRELUDE.
    CAM(sel, [[t, dur, {x, y, z, rotation, rotationX, rotationY}, ease], ...])  -> key tidak boleh tumpang tindih
    SHAKE(sel, t0, t1, amp%, seed, [[t_sentak, amp%], ...])                    -> handheld seeded di xPercent/yPercent
    Keyframe CAM bisa langsung dari referensi: camera_path.py REF --cam-js (geser waktunya ke beat kita)."""
    return ('q(".L3").forEach((l) => { const z = +l.dataset.z; tl.set(l, { z: z, scale: (%(P)s - z) / %(P)s, transformOrigin: "50%% 50%%" }, 0); });\n'
            'function CAM(sel, keys) { keys.forEach(([t, d, p, e]) => tl.to(sel, Object.assign({ duration: d, ease: e || "sine.inOut" }, p), L(t))); }\n'
            'function SHAKE(sel, t0, t1, amp, seed, bursts) { const r = rnd(seed); let t = t0; tl.set(sel, { xPercent: 0, yPercent: 0 }, 0);\n'
            '  while (t < t1 - 0.02) { let a = amp, d = 0.11;\n'
            '    (bursts || []).forEach(([bt, ba]) => { if (t >= bt - 0.02 && t < bt + 0.35) { a = Math.max(a, ba * (1 - (t - bt) / 0.35)); d = 0.045; } });\n'
            '    d = Math.min(d, t1 - t);\n'
            '    tl.to(sel, { xPercent: (r() * 2 - 1) * a, yPercent: (r() * 2 - 1) * a * 1.33, duration: d, ease: "sine.inOut" }, L(t)); t += d; } }\n'
            ) % {'P': persp}


# ------------------------------------------------------------------ CSS + JS dasar (token @KEY@ diisi palet)
CSS = """
.SC, .SC .rv, .SC .bg, .SC .cam { position:absolute; left:0; top:0; width:1080px; height:1920px; }
.SC { overflow:hidden; font-family: Inter, sans-serif; color:@INK@; }
.SC .orn { position:absolute; }
.SC .mk { display:inline-block; overflow:hidden; padding:.1em .06em .18em; margin:-.1em -.06em -.18em; vertical-align:top; }
.SC .mi { display:inline-block; }
.SC .ch { display:inline-block; font-weight:inherit; }
.SC .t { position:absolute; white-space:nowrap; }
.SC .big { font-family:'Inter Display', Inter, sans-serif; font-weight:900; letter-spacing:-.035em; line-height:.94; }
.SC .grad { background:linear-gradient(100deg,@G0@ 0%,@G1@ 50%,@G2@ 100%); -webkit-background-clip:text; background-clip:text; color:transparent; }
.SC .chip { position:absolute; display:inline-block; padding:9px 22px 10px; border-radius:999px; background:@PILL@; color:@B1@; font-weight:800; font-size:26px; letter-spacing:.09em; white-space:nowrap; }
.SC.dk .chip { background:rgba(255,255,255,.14); color:@PILL@; }
.SC .lead { position:absolute; left:80px; font-weight:700; font-size:46px; letter-spacing:-.02em; white-space:nowrap; }
.SC .kw { position:absolute; left:80px; white-space:nowrap; }
.SC .hlw { position:relative; display:inline-block; isolation:isolate; }
.SC .hlb { position:absolute; left:-16px; right:-16px; top:6%; bottom:2%; background:@PILL@; border-radius:36px; z-index:-1; transform-origin:0 50%; }
.SC.dk .hlb { background:@G1@; }
.SC.bl .hlb { background:rgba(255,255,255,.18); }
.SC .tilt { position:absolute; }
.SC .card { position:absolute; background:#fff; border-radius:48px; overflow:hidden; box-shadow:0 50px 90px rgba(0,50,160,.22), 0 8px 20px rgba(0,50,160,.10); }
.SC .u { position:absolute; }
.SC .fld { position:absolute; border-radius:28px; background:#F3F4F7; box-shadow: inset 0 0 0 3px #E1E4EA; font-weight:700; font-size:44px; padding-left:34px; white-space:nowrap; overflow:hidden; }
.SC .lbl { position:absolute; font-weight:700; font-size:28px; color:#5C6573; }
.SC .btn { position:absolute; border-radius:999px; background:linear-gradient(100deg,@G0@,@G2@); color:#fff; font-weight:800; text-align:center; box-shadow:0 16px 34px rgba(0,80,224,.34); white-space:nowrap; }
.SC .btn.ok { background:@GREEN@; box-shadow:0 16px 34px rgba(22,163,74,.34); }
.SC .row3 { position:absolute; left:32px; width:516px; height:96px; border-radius:30px; background:@GREY@; }
.SC .row3 .t2 { position:absolute; left:92px; top:0; line-height:96px; font-weight:700; font-size:34px; white-space:nowrap; }
.SC .row3 .i { position:absolute; left:30px; top:28px; width:40px; height:40px; color:@B1@; }
.SC .row3 .c { position:absolute; right:26px; top:30px; width:36px; height:36px; color:#9AA3B2; }
.SC .touch { position:absolute; left:0; top:0; width:92px; height:92px; margin:-46px 0 0 -46px; border-radius:50%; background:rgba(0,80,224,.22); border:5px solid rgba(255,255,255,.96); box-shadow:0 10px 26px rgba(0,50,160,.35); z-index:30; }
.SC .rip { position:absolute; width:88px; height:88px; margin:-44px 0 0 -44px; border-radius:50%; border:5px solid @B2@; z-index:29; }
.SC .spk { position:absolute; color:@B2@; z-index:31; }
.SC .phone { position:absolute; left:0; top:0; width:600px; border-radius:88px; background:@BG@; border:12px solid #14171F; overflow:hidden; box-shadow:0 70px 130px rgba(0,50,160,.35); }
.SC .scr { position:absolute; font-family:'Playfair Display', serif; font-style:italic; font-weight:600; letter-spacing:-.01em; line-height:1.1; white-space:nowrap; }
.SC .dash { position:absolute; font-weight:600; font-size:30px; letter-spacing:.02em; white-space:nowrap; }
.SC .cut { position:absolute; filter: drop-shadow(-5px 0 0 rgba(0,130,251,.55)) drop-shadow(5px 0 0 rgba(229,72,77,.35)) drop-shadow(0 30px 40px rgba(0,30,90,.30)); }
.SC .note { position:absolute; background:#F6F3EA; border-radius:6px; box-shadow:0 24px 40px rgba(0,0,0,.45); }
.SC .pin { position:absolute; width:26px; height:26px; border-radius:50%; background:radial-gradient(circle at 35% 30%, #7FC0FF, @B1@ 70%); box-shadow:0 6px 10px rgba(0,0,0,.5); }
.SC .win { position:absolute; border-radius:30px; overflow:hidden; box-shadow:0 40px 80px rgba(0,30,110,.35), 0 0 0 2px rgba(255,255,255,.08); }
.SC .win .bar { position:absolute; left:0; right:0; top:0; height:58px; background:#24262C; }
.SC .win .bar i { position:absolute; top:21px; width:16px; height:16px; border-radius:8px; }
.SC .mono { font-family:'JetBrains Mono', monospace; font-weight:600; }
.SC .tick { position:absolute; width:56px; height:56px; border-radius:16px; border:4px solid rgba(255,255,255,.75); }
.SC .tick .ck { position:absolute; left:4px; top:4px; width:40px; height:40px; color:@YEL@; }
.SC .glow { filter: drop-shadow(0 0 10px rgba(255,255,255,.75)) drop-shadow(0 0 26px rgba(0,130,251,.8)); }
"""

PRELUDE = """
const S0 = %(start)s;
const TK = %(tk)s;
const L = (t) => Math.max(0.01, (t - S0) * TK);
const q = (s) => Array.from(document.querySelectorAll(".%(id)s " + s));
const tl = gsap.timeline({ paused: true });
function rnd(seed) { return function () { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
function drift(el, seed, from, to, amp) { if (!amp) return; const r = rnd(seed); let t = from; while (t < to) { const d = 1.8 + r() * 1.4; tl.to(el, { x: (r() - 0.5) * amp, y: (r() - 0.5) * amp, duration: d, ease: "sine.inOut" }, t); t += d; } }
q(".mi").forEach((e) => { gsap.set(e, { yPercent: 118 }); tl.to(e, { yPercent: 0, duration: 0.42, ease: "power4.out" }, L(+e.dataset.t - 0.05)); });
q(".bi").forEach((e) => { gsap.set(e, { autoAlpha: 0, filter: "blur(18px)", scale: 1.06 }); tl.to(e, { autoAlpha: 1, filter: "blur(0px)", scale: 1, duration: 0.45, ease: "power3.out" }, L(+e.dataset.t - 0.05)); });
q(".hlb").forEach((e) => { gsap.set(e, { scaleX: 0 }); tl.to(e, { scaleX: 1, duration: 0.38, ease: "power3.inOut" }, L(+e.dataset.t)); });
q(".pop").forEach((e) => { gsap.set(e, { autoAlpha: 0, scale: 0.6 }); tl.to(e, { autoAlpha: 1, scale: 1, duration: 0.38, ease: "back.out(1.7)" }, L(+e.dataset.t - 0.04)); });
q(".ch").forEach((e) => { gsap.set(e, { autoAlpha: 0 }); tl.set(e, { autoAlpha: 1 }, L(+e.dataset.t)); });
q(".orn").forEach((e, i) => drift(e, 11 + i * 7, 0.05, %(dur)s, +e.dataset.amp));
q(".spin").forEach((e, i) => tl.fromTo(e, { rotation: 0, scale: 0.9 }, { rotation: 90, scale: 1.08, duration: %(dur)s, ease: "none" }, 0));
q(".pulse").forEach((e) => tl.fromTo(e, { scale: 0.8 }, { scale: 1.25, duration: 0.9, ease: "sine.inOut", yoyo: true, repeat: Math.floor(%(dur)s / 0.9) }, 0));
// kamera di dalam kartu: zoom ke titik (px,py) koordinat kartu
function zoom(sel, px, py, s, t, d) { tl.to(sel, { x: (1 - s) * (px - 300), y: (1 - s) * (py - 250), scale: s, duration: d, ease: "power2.inOut" }, L(t)); }
// sentuhan: cakram + riak + kilau 4 sudut (elemen dibuat generator)
function touch(sel, pts) {
  gsap.set(sel, { x: pts[0][1] + 60, y: pts[0][2] + 140, autoAlpha: 0 });
  pts.forEach(([t, x, y], i) => {
    // jeda panjang antar tap: cakram menghilang lalu muncul lagi dekat target (tidak mengambang di atas UI)
    const gap = i === 0 ? 0 : t - pts[i - 1][0];
    if (gap > 1.4) { tl.to(sel, { autoAlpha: 0, duration: 0.2 }, L(pts[i - 1][0] + 0.4)); tl.set(sel, { x: x + 60, y: y + 140 }, L(t - 0.7)); }
    const t0 = (i === 0 || gap > 1.4) ? t - 0.6 : pts[i - 1][0] + 0.2;
    const d = Math.max(0.22, t - t0 - 0.02);
    if (i === 0 || gap > 1.4) tl.to(sel, { autoAlpha: 1, duration: 0.12 }, L(t0));
    tl.to(sel, { x, duration: d, ease: "power2.inOut" }, L(t0));
    tl.to(sel, { y, duration: d, ease: "power3.inOut" }, L(t0));
    tl.to(sel, { scale: 0.78, duration: 0.07, ease: "power2.in" }, L(t - 0.03));
    tl.to(sel, { scale: 1, duration: 0.16, ease: "power2.out" }, L(t + 0.05));
  });
  tl.to(sel, { autoAlpha: 0, duration: 0.22 }, L(pts[pts.length - 1][0] + 0.45));
}
q(".rip").forEach((e) => { gsap.set(e, { autoAlpha: 0, scale: 0.3 }); const t = +e.dataset.t; tl.to(e, { autoAlpha: 1, duration: 0.05 }, L(t)); tl.to(e, { scale: 2.1, autoAlpha: 0, duration: 0.5, ease: "power2.out" }, L(t + 0.02)); });
q(".spk").forEach((e) => { gsap.set(e, { autoAlpha: 0, scale: 0 }); const t = +e.dataset.t; tl.to(e, { autoAlpha: 1, scale: 1, rotation: 45, duration: 0.22, ease: "back.out(2.5)" }, L(t)); tl.to(e, { autoAlpha: 0, scale: 0.2, rotation: 90, duration: 0.3, ease: "power2.in" }, L(t + 0.3)); });
function swap(a, b, t) { gsap.set(b, { x: 600 }); tl.set(b, { autoAlpha: 1 }, L(t)); tl.to(a, { x: -600, duration: 0.4, ease: "power3.inOut" }, L(t)); tl.set(a, { autoAlpha: 0 }, L(t + 0.42)); tl.to(b, { x: 0, duration: 0.4, ease: "power3.inOut" }, L(t)); }
%(js)s
window.__timelines["%(id)s"] = tl;
"""

EXTRA_JS = """
function zoomc(sel, cx, cy, px, py, s, t, d) { tl.to(sel, { x: (1 - s) * (px - cx), y: (1 - s) * (py - cy), scale: s, duration: d, ease: "power2.inOut" }, L(t)); }
q(".chip").forEach((c) => { const m = c.querySelector(".mi"); if (!m) return; const t = +m.dataset.t;
  gsap.set(c, { autoAlpha: 0, scale: 0.8 }); tl.to(c, { autoAlpha: 1, scale: 1, duration: 0.3, ease: "back.out(1.6)" }, L(t - 0.12)); });
q(".cf").forEach((e) => { const t = +e.dataset.t, dx = +e.dataset.dx, dy = +e.dataset.dy, rot = +e.dataset.rot;
  gsap.set(e, { autoAlpha: 0, x: 0, y: 0, rotation: 0, scale: 0.3 });
  tl.to(e, { autoAlpha: 1, duration: 0.05 }, L(t));
  tl.to(e, { x: dx, y: dy, rotation: rot, scale: 1, duration: 0.9, ease: "power3.out" }, L(t));
  tl.to(e, { y: dy + 260, autoAlpha: 0, duration: 0.85, ease: "power1.in" }, L(t + 0.9)); });

// garis/panah tangan: stroke-dashoffset dari panjang penuh ke 0
q(".draw").forEach((e) => { const n = e.getTotalLength ? e.getTotalLength() : 1000; gsap.set(e, { strokeDasharray: n, strokeDashoffset: n });
  tl.to(e, { strokeDashoffset: 0, duration: +(e.dataset.d || 0.6), ease: "power2.inOut" }, L(+e.dataset.t)); });
q(".tk").forEach((e) => { gsap.set(e, { autoAlpha: 0, scale: 0.2, rotation: -20 }); tl.to(e, { autoAlpha: 1, scale: 1, rotation: 0, duration: 0.3, ease: "back.out(2.4)" }, L(+e.dataset.t)); });
"""

# dunia latar: nama -> (background css, kelas: '' terang / 'bl' biru / 'dk' gelap)
WORLDS = {
    'light': ('radial-gradient(ellipse 120% 55% at 50% 104%, #BFD8FF 0%, rgba(191,216,255,0) 72%), radial-gradient(ellipse 70% 40% at 90% 8%, #E4EFFF 0%, rgba(228,239,255,0) 70%), @BG@', ''),
    'blue': ('radial-gradient(ellipse 90% 55% at 50% 32%, #2E95FF 0%, @G1@ 52%, #0038C4 100%)', 'bl'),
    'dark': ('radial-gradient(ellipse 90% 45% at 50% 104%, #0C3A8C 0%, @DARK@ 62%, #0E0F11 100%)', 'dk'),
    'grid': ('linear-gradient(rgba(0,80,224,.09) 2px, transparent 2px) 0 0/72px 72px, '
             'linear-gradient(90deg, rgba(0,80,224,.09) 2px, transparent 2px) 0 0/72px 72px, '
             'radial-gradient(ellipse 78% 58% at 50% 46%, #FFFFFF 0%, @BG@ 52%, #C9D6EE 100%)', ''),
    'cork': ('radial-gradient(ellipse 70% 50% at 50% 45%, rgba(0,100,224,.28) 0%, rgba(0,0,0,0) 70%), '
             'repeating-radial-gradient(circle at 30% 20%, rgba(255,255,255,.025) 0 2px, rgba(0,0,0,0) 2px 7px), '
             'radial-gradient(ellipse 90% 70% at 50% 50%, #26272C 0%, @DARK@ 60%, #0B0C0E 100%)', 'dk'),
}


# ------------------------------------------------------------------ transisi masuk
def enter_js(id_, kind, arg=None):
    rv = f'"#{id_}-rv"'
    if kind == 'iris':
        x, y = arg
        return (f'gsap.set({rv}, {{ clipPath: "circle(0% at {x}px {y}px)" }});\n'
                f'tl.to({rv}, {{ clipPath: "circle(160% at {x}px {y}px)", duration: 0.55, ease: "power3.inOut" }}, 0.01);\n')
    if kind == 'whipV':
        return (f'gsap.set({rv}, {{ y: 1920, filter: "blur(18px)" }});\n'
                f'tl.to({rv}, {{ y: 0, filter: "blur(0px)", duration: 0.42, ease: "power3.out" }}, 0.01);\n')
    if kind == 'pushX':
        return (f'gsap.set({rv}, {{ x: 1080 }});\n'
                f'tl.to({rv}, {{ x: 0, duration: 0.45, ease: "power3.inOut" }}, 0.01);\n')
    if kind == 'pushY':
        return (f'gsap.set({rv}, {{ y: 1920 }});\n'
                f'tl.to({rv}, {{ y: 0, duration: 0.45, ease: "power3.inOut" }}, 0.01);\n')
    if kind == 'blur':
        return (f'gsap.set({rv}, {{ autoAlpha: 0, filter: "blur(24px)", scale: 1.08 }});\n'
                f'tl.to({rv}, {{ autoAlpha: 1, filter: "blur(0px)", scale: 1, duration: 0.42, ease: "power2.out" }}, 0.01);\n')
    if kind == 'arc':
        return (f'gsap.set({rv}, {{ clipPath: "circle(0% at 0px 1920px)" }});\n'
                f'tl.to({rv}, {{ clipPath: "circle(230% at 0px 1920px)", duration: 0.6, ease: "power2.inOut" }}, 0.01);\n')
    if kind == 'diag':
        return (f'gsap.set({rv}, {{ clipPath: "polygon(0 0,0 0,0 0)" }});\n'
                f'tl.to({rv}, {{ clipPath: "polygon(0 0,300% 0,0 300%)", duration: 0.55, ease: "power2.inOut" }}, 0.01);\n')
    return ''


# ------------------------------------------------------------------ adegan + index
def scene(id_, start, dur, world, body, js, enter=None, enter_arg=None, extra_css='', tbase=None, tk=1.0):
    """tulis compositions/<id>.html. extra_css WAJIB diteruskan bila adegan punya CSS sendiri (L2).
    tbase/tk (ai-wrapped): waktu di js/data-t ditulis pada lini waktu asli adegan (mulai tbase);
    L() memetakannya ke lini waktu adegan ini: (t - tbase) * tk. Adegan bisa digeser dan diskala ke lagu lain.
    Elemen yang di-gsap.set autoAlpha:0 otomatis disembunyikan di CSS (tidak bocor sebelum masuk)."""
    bg, wcls = WORLDS[world]
    css = P(CSS).replace('.SC', '.' + id_) + extra_css
    js = js + P(EXTRA_JS)
    hid = []
    for m in re.finditer(r'gsap\.set\("([^"]+)",\s*\{[^}]*autoAlpha:\s*0[,\s}]', js):
        hid += [x.strip() for x in m.group(1).split(',')]
    for m in re.finditer(r'gsap\.set\(\[([^\]]+)\],\s*\{[^}]*autoAlpha:\s*0[,\s}]', js):
        hid += [x.strip().strip('"') for x in m.group(1).split(',')]
    css += ''.join(f'\n{h}{{opacity:0;visibility:hidden}}' for h in hid if h.startswith('#'))
    html = f"""<template>
  <style>
{css}
  </style>
  <div id="root" data-composition-id="{id_}" data-width="1080" data-height="1920">
    <div class="{id_} {wcls}">
      <div class="rv" id="{id_}-rv">
        <div class="bg" style="background:{P(bg)}"></div>
{body}
      </div>
    </div>
  </div>
  <script>
    (function () {{
{fmt(PRELUDE, start=start if tbase is None else tbase, tk=tk, id=id_, dur=dur, js=enter_js(id_, enter, enter_arg) + js)}
    }})();
  </script>
</template>
"""
    open(f'{ROOT}/compositions/{id_}.html', 'w').write(html)
    SCENES.append((id_, start, dur))
    if enter in ('pushX', 'pushY', 'whipV', 'iris', 'arc', 'diag', 'blur'):  # every enter that reveals only part of the frame keeps the previous scene underneath
        UNDERLAY.add(id_)


SFXDUR = {'bell': .81, 'chime': 2.54, 'click-soft': .37, 'click': .26, 'impact-bass-1': 2.1, 'notification': 2.45, 'ping': 1.32, 'pop': .72,
          'reel': 1.73, 'riser': 10.0, 'sparkle': 1.8, 'stamp': .74, 'tap': .31, 'type': 1.15, 'whoosh-cinematic': 3.0, 'whoosh-short': .57}


def index(sfx, title='', fonts=None, vo='assets/audio/vo.wav', bg=None, fps=24, motion_blur='on', extra_comps='', lang='id'):
    """tulis index.html. sfx = [(nama di assets/sfx, detik, volume)] atau (nama, detik, volume, durasi)."""
    fonts = ''.join(
        f'@font-face{{font-family:"{fam}";src:url("data:font/{"otf" if fm == "opentype" else "ttf"};base64,{B64(fn)}") format("{fm}");font-weight:{w};font-style:{st};font-display:block}}\n'
        for fam, fn, w, st, fm in (fonts or FONTS) if os.path.exists(f'{ROOT}/assets/fonts/{fn}'))
    bg = bg or PAL['DARK']
    comps = ''
    for i, (id_, st, du) in enumerate(SCENES):
        if i + 1 < len(SCENES) and SCENES[i + 1][0] in UNDERLAY:
            du = round(du + 0.5, 3)  # tahan di bawah adegan yang masuk dengan didorong
        comps += f'      <div id="{id_}" data-composition-id="{id_}" data-composition-src="compositions/{id_}.html" data-start="{st}" data-duration="{du}" data-track-index="{1 + i % 2}" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:{i + 1}"></div>\n'
    comps += extra_comps
    au = f'      <audio id="vo" class="clip" src="{vo}" data-start="0" data-duration="{TOTAL}" data-track-index="10" data-volume="1"></audio>\n' if vo else ''
    for i, s in enumerate(sfx):
        n, t, v = s[:3]
        d = s[3] if len(s) > 3 else SFXDUR[n]
        st = max(0, round(t - 0.04, 2))
        au += f'      <audio id="sx{i}" class="clip" src="assets/sfx/{n}.mp3" data-start="{st}" data-duration="{round(min(d, TOTAL - st), 2)}" data-track-index="{11 + i % 4}" data-volume="{v}"></audio>\n'
    html = f"""<!doctype html>
<html lang="{lang}" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
{fonts}      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: {bg}; }}
      #root {{ width: 100%; height: 100%; position: relative; background: {bg}; }}
    </style>
  </head>
  <body>
    <!-- {title}. VO {TOTAL} s. Generator: build/gen.py (motion_kit) -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}" data-width="1080" data-height="1920" data-fps="{fps}" data-motion-blur="{motion_blur}">
{comps}{au}    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
    open(f'{ROOT}/index.html', 'w').write(html)


def run(scenes, sfx, title=''):
    """bersihkan compositions/, jalankan tiap fungsi adegan, tulis index."""
    os.makedirs(f'{ROOT}/compositions', exist_ok=True)
    for f in os.listdir(f'{ROOT}/compositions'):
        os.remove(f'{ROOT}/compositions/{f}')
    for fn in scenes:
        fn()
    index(sfx, title=title)
    print('ok', len(SCENES), 'scenes,', len(sfx), 'sfx')


_apply_pal()
__all__ = [n for n in dir() if not n.startswith('_') and n not in ('os', 're', 'json', 'random', 'base64', 'init', 'run', 'index')]
