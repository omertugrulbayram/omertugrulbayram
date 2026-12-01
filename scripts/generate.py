#!/usr/bin/env python3
"""
omertugrulbayram // profil README üreticisi
-------------------------------------------
Üç hareketli SVG + README.md üretir:
  hero.svg  ASCII portre (avatardan, assets/src/portre.json) + terminal tarzı tanıtım
  oda.svg   izometrik gece odası: her obje bir proje ya da kazanılmış bir şey
  imza.svg  terminal imzası (stack + şu an ne yapıyorum)

  python scripts/generate.py

Yalnız Python standart kütüphanesi. Yazılar CONFIG'te. README.md elle düzenlenmez.
Animasyonlar CSS/SMIL; hareket kapalıysa her şey son hâliyle görünür.
"""
import base64
import html
import json
import math
import os
import random
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
SRC = OUT / "src"

CONFIG = {
    "user": "omer",
    "name": "Ömer Bayram",
    "line": ("sistemlerdeki ", "açıkları", " buluyorum"),
    "sub": "bilişim güvenliği @ SUBÜ  ·  web, bulut, yapay zekâ",
    "intro": ("SUBÜ'de **bilişim güvenliği** okuyorum. Web, bulut ve yapay zekâ sistemlerinde açık arıyorum; "
              "HackerOne, Bugcrowd ve BugBounter'da bug bounty yapıyorum.<br>"
              "Boş kalınca ürün yapıyorum. Odamdaki her şey bir proje ya da bir yarışmadan kalma; "
              "en yenisi [Masa](https://github.com/omertugrulbayram/masa)."),
    "links": [("Blog", "https://omertugrulbayram.com"), ("LinkedIn", "https://www.linkedin.com/in/omertugrulbayram"),
              ("X", "https://twitter.com/0m3rb4yr4m"), ("Kaggle", "https://kaggle.com/merturulbayram")],
    "stack": "python  javascript  electron  playwright  burp  httpx  ffuf  sqlmap  godot  remotion",
    "now": "MCP sunucularında güvenlik araştırması",
    "gh": "omertugrulbayram",
    "feed": "https://omertugrulbayram.com/feed.xml",
    "en": ("Information security student at SUBÜ, hunting bugs in web, cloud and AI systems "
           "(HackerOne, Bugcrowd, BugBounter). I build products on the side; the latest is "),
    "projects": [  # (düğme yazısı, adres) — odanın altında tıklanabilir
        ("masa", "https://github.com/omertugrulbayram/masa"),
        ("muhur", "https://github.com/omertugrulbayram/muhur"),
        ("bipnight", "https://github.com/omertugrulbayram/bipnight"),
        ("deprem-radar", "https://github.com/omertugrulbayram/deprem-radar"),
        ("akbank-cnn", "https://github.com/omertugrulbayram/Akbank-Derin-Ogrenme-Projesi"),
        ("42-piscine", "https://github.com/omertugrulbayram/42_discovery_piscine"),
    ],
}

# ── mevsim / özel gün (İstanbul saatine göre; denemek için SEZON_TARIH=2026-12-25)
TODAY = date.fromisoformat(os.environ["SEZON_TARIH"]) if os.environ.get("SEZON_TARIH") else datetime.now(timezone(timedelta(hours=3))).date()
# ramazan (+ ramazan bayramı) ve kurban bayramı aralıkları: yıllık güncelle
FENER = [("2027-02-08", "2027-03-11"), ("2027-05-16", "2027-05-19"), ("2028-01-28", "2028-02-28"), ("2028-05-04", "2028-05-07"),
         ("2029-01-16", "2029-02-16"), ("2029-04-23", "2029-04-26")]
MILLI = ["04-23", "05-19", "07-15", "08-30", "10-29"]


def season(d=None):
    d = d or TODAY
    s = set()
    if d.month in (12, 1, 2):
        s.add("kar")
    if (d.month == 12 and d.day >= 20) or (d.month == 1 and d.day <= 3):
        s.add("yilbasi")
    if any(a <= d.isoformat() <= b for a, b in FENER):
        s.add("fener")
    if d.strftime("%m-%d") in MILLI:
        s.add("bayrak")
    return s

C = dict(bg="#0a0d1a", bg2="#11142a", ink="#f2f3fa", dim="#9aa0bd", mute="#5d6385", hero="#aebcff",
         warm="#ffb38a", gold="#ffd27a", silver="#cfd6e6", red="#ff6b5e", line="#1f2440")
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def b64(p):
    return base64.b64encode(Path(p).read_bytes()).decode()


def fonts():
    out = []
    for w in (400, 600):
        out.append(f"@font-face{{font-family:O;font-weight:{w};src:url(data:font/woff2;base64,{b64(SRC / f'outfit-latin-ext-{w}-normal.woff2')}) format('woff2');"
                   "unicode-range:U+0100-02AF,U+0130-0131,U+011E-011F,U+015E-015F;}")
        out.append(f"@font-face{{font-family:O;font-weight:{w};src:url(data:font/woff2;base64,{b64(SRC / f'outfit-latin-{w}-normal.woff2')}) format('woff2');}}")
    return "".join(out)


def esc(s):
    return html.escape(str(s), quote=True)


def svg(w, h, title, body, css="", font=False):
    base = (f".m{{font-family:{MONO}}}.o{{font-family:O,'Segoe UI',system-ui,sans-serif}}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{esc(title)}" fill="none">\n<title>{esc(title)}</title>\n'
            f"<style>{fonts() if font else ''}{base}{css}</style>\n" + "\n".join(body) + "\n</svg>\n")


def t(x, y, s, size, fill, cls="m", weight=400, anchor="start", extra=""):
    return (f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" xml:space="preserve"{extra}>{esc(s)}</text>')


# ════════════════════════════════════════════════════════════════════════
#  hero: ASCII portre + terminal
# ════════════════════════════════════════════════════════════════════════
def mix(a, b, k):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02x}" for x, y in zip(a, b))


def hero():
    W, H = 900, 380
    P = json.loads((SRC / "portre.json").read_text(encoding="utf-8"))
    rows, lum = P["rows"], P["lum"]
    fs, lh = 7.0, 7.42
    cw = fs * 0.6
    px = W - len(rows[0]) * cw - 18
    py = (H - len(rows) * lh) / 2 + fs
    rnd = random.Random(4)
    body = [f'<defs><linearGradient id="hb" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C["bg2"]}"/><stop offset="1" stop-color="{C["bg"]}"/></linearGradient>'
            f'<clipPath id="hc"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
            f'<linearGradient id="fade" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{C["bg"]}" stop-opacity=".96"/>'
            f'<stop offset=".5" stop-color="{C["bg"]}" stop-opacity=".75"/><stop offset=".75" stop-color="{C["bg"]}" stop-opacity="0"/></linearGradient></defs>',
            f'<rect width="{W}" height="{H}" rx="14" fill="url(#hb)"/>', '<g clip-path="url(#hc)">']
    # arka plan: soluk karakter dokusu
    glyphs = "{}[]()<>/\\|=+-*_:;~^$#%&01"
    bcols = int(W / cw)
    for r in range(int(H / lh) + 1):
        y = r * lh + fs
        line = "".join(rnd.choice(glyphs) if rnd.random() < .55 else " " for _ in range(bcols))
        body.append(t(0, y, line, fs, "#1c2140", extra=' opacity=".9"'))
    body.append(f'<rect width="{W}" height="{H}" fill="url(#fade)"/>')
    # portre: her satır bir <text>, karakter renkleri parlaklığa göre; satırlar yukarıdan aşağı açılır
    for r, row in enumerate(rows):
        spans, cur, run = [], None, ""
        for c, ch in enumerate(row):
            k = lum[r][c]
            col = None if ch == " " else (mix("#3b4268", C["ink"], min(1, k * 1.15)) if k < .82 else C["hero"] if k > .95 else C["ink"])
            if col != cur and run:
                spans.append((cur, run))
                run = ""
            cur = col
            run += ch
        if run:
            spans.append((cur, run))
        inner = "".join(f'<tspan fill="{col}">{esc(s)}</tspan>' if col else esc(s) for col, s in spans)
        body.append(f'<text class="m pr" x="{px:.1f}" y="{py + r * lh:.1f}" font-size="{fs}" xml:space="preserve" '
                    f'style="animation-delay:{r * .025:.3f}s">{inner}</text>')
    body.append(f'<rect class="scan" x="{px - 10:.0f}" y="0" width="{W - px + 10:.0f}" height="26" fill="{C["hero"]}" opacity="0"/>')
    body.append("</g>")
    # sol: terminal
    u = CONFIG["user"]
    body += [
        f'<text class="m" x="44" y="70" font-size="15" fill="{C["dim"]}" xml:space="preserve"><tspan fill="{C["warm"]}">{u}</tspan>@github:~$ whoami</text>',
        t(42, 140, CONFIG["name"], 62, C["ink"], "o", 600, extra=' letter-spacing="-1.5"'),
        f'<text class="m" x="44" y="196" font-size="21" fill="{C["ink"]}" xml:space="preserve"><tspan fill="{C["warm"]}">&gt; </tspan>'
        f'{esc(CONFIG["line"][0])}<tspan fill="{C["warm"]}">{esc(CONFIG["line"][1])}</tspan>{esc(CONFIG["line"][2])}<tspan class="cur" fill="{C["warm"]}"> █</tspan></text>',
        t(44, 232, CONFIG["sub"], 13.5, C["mute"]),
        f'<text class="m" x="44" y="284" font-size="13" fill="{C["dim"]}" xml:space="preserve"><tspan fill="{C["warm"]}">{u}</tspan>@github:~$ cat ilgi.txt</text>',
        t(44, 308, "web güvenliği · llm red team · bug bounty · ctf · mcp", 13, C["ink"]),
    ]
    css = ("@keyframes pr{from{opacity:0}}.pr{animation:pr .5s ease-out backwards}"
           "@keyframes cur{50%{opacity:0}}.cur{animation:cur 1.1s steps(1) infinite}"
           f"@keyframes scan{{0%,70%{{opacity:0;transform:translateY(-30px)}}72%{{opacity:.07}}98%{{opacity:.07;transform:translateY({H}px)}}100%{{opacity:0}}}}"
           ".scan{animation:scan 9s linear infinite}")
    return svg(W, H, f'{CONFIG["name"]}: ASCII portre. {"".join(CONFIG["line"])}. {CONFIG["sub"]}', body, css, font=True)


# ════════════════════════════════════════════════════════════════════════
#  oda: izometrik gece odası (ışık, gölge, malzeme; numaralı işaretler + alt lejant)
# ════════════════════════════════════════════════════════════════════════
S, OX, OY = 38, 436, 250
RX, RY, RZ = 10, 9, 6.2
CO = math.cos(math.radians(30))


def P(x, y, z=0):
    return (OX + (x - y) * S * CO, OY + (x + y) * S * .5 - z * S)


def pts(*ps):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in ps)


def poly(fill, *ps, extra=""):
    return f'<polygon points="{pts(*ps)}" fill="{fill}"{extra}/>'


def shade(hexc, k):
    """rengi koyulaştır (k<0) / aç (k>0)"""
    r, g, b_ = [int(hexc[i:i + 2], 16) for i in (1, 3, 5)]
    f = (lambda v: v + (255 - v) * k) if k > 0 else (lambda v: v * (1 + k))
    return "#" + "".join(f"{max(0, min(255, round(f(v)))):02x}" for v in (r, g, b_))


def box(x, y, z, dx, dy, dz, col, hl=True, top=None, left=None, right=None):
    """tek renkten üç yüz: üst açık, sol orta, sağ koyu; üst kenarlarda ince parlama"""
    top, left, right = top or shade(col, .12), left or col, right or shade(col, -.28)
    out = [poly(left, P(x, y + dy, z), P(x + dx, y + dy, z), P(x + dx, y + dy, z + dz), P(x, y + dy, z + dz)),
           poly(right, P(x + dx, y, z), P(x + dx, y + dy, z), P(x + dx, y + dy, z + dz), P(x + dx, y, z + dz)),
           poly(top, P(x, y, z + dz), P(x + dx, y, z + dz), P(x + dx, y + dy, z + dz), P(x, y + dy, z + dz))]
    if hl:
        out.append(f'<path d="M{pts(P(x, y + dy, z + dz))} L{pts(P(x + dx, y + dy, z + dz))} L{pts(P(x + dx, y, z + dz))}" '
                   f'stroke="#ffffff" stroke-opacity=".16" stroke-width=".9" fill="none"/>')
    return "".join(out)


def shadow(x, y, dx, dy, grow=.25, op=.45):
    return poly("#03040b", P(x - grow, y - grow), P(x + dx + grow, y - grow), P(x + dx + grow, y + dy + grow), P(x - grow, y + dy + grow),
                extra=f' filter="url(#blur)" opacity="{op}"')


def on_y(x0, y, ztop):  # y=sabit düzlem (sağ duvar yönü): u +x, v aşağı
    X, Y = P(x0, y, ztop)
    return f"matrix({CO:.4f},.5,0,1,{X:.1f},{Y:.1f})"


def on_x(x, y0, ztop):  # x=sabit düzlem (sol duvar yönü): u -y (soldan sağa), v aşağı
    X, Y = P(x, y0, ztop)
    return f"matrix({CO:.4f},-.5,0,1,{X:.1f},{Y:.1f})"


def on_z(x0, y0, z):  # yatay düzlem: u +x, v +y
    X, Y = P(x0, y0, z)
    return f"matrix({CO:.4f},.5,{-CO:.4f},.5,{X:.1f},{Y:.1f})"


def trophy(x, y, z, col, num, k=1.0):
    X, Y = P(x, y, z)
    d = shade(col, -.3)
    return (f'<g transform="translate({X:.1f} {Y:.1f}) scale({k})">'
            f'<ellipse cx="0" cy="0" rx="12" ry="4" fill="#000" opacity=".35"/>'
            f'<path d="M-12 -44 h24 v9 a12 12 0 0 1 -24 0 z" fill="{col}"/><path d="M0 -44 h12 v9 a12 12 0 0 1 -12 12 z" fill="{d}"/>'
            f'<path d="M-12 -40 h-5 a5.5 5.5 0 0 0 5 9 M12 -40 h5 a5.5 5.5 0 0 1 -5 9" stroke="{col}" stroke-width="2.6" fill="none"/>'
            f'<rect x="-2.4" y="-23" width="4.8" height="10" fill="{d}"/>'
            f'<path d="M-11 -13 h22 l2 13 h-26z" fill="#2c2238"/><path d="M0 -13 h11 l2 13 h-13z" fill="#221a2c"/>'
            f'<text class="o" x="0" y="-3" font-size="9.5" font-weight="600" fill="{col}" text-anchor="middle">{num}</text>'
            f'<path class="gl" d="M-7 -42 v11" stroke="#fff" stroke-opacity=".7" stroke-width="2.2" stroke-linecap="round"/></g>')


def pin(x, y, n, col):
    return (f'<g transform="translate({x:.1f} {y:.1f})"><circle class="pulse" r="11" stroke="{col}" stroke-opacity=".6" fill="none"/>'
            f'<circle r="9" fill="#0b0e1f" stroke="{col}" stroke-width="1.6"/>'
            f'<text class="m" x="0" y="3.6" font-size="10" font-weight="600" fill="{C["ink"]}" text-anchor="middle">{n}</text></g>')


def oda():
    W, H = 900, 780
    b = []
    b.append('<defs>'
             f'<linearGradient id="ob" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["bg2"]}"/><stop offset="1" stop-color="{C["bg"]}"/></linearGradient>'
             '<linearGradient id="wl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#191b36"/><stop offset="1" stop-color="#22254a"/></linearGradient>'
             '<linearGradient id="wr" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1e2142"/><stop offset="1" stop-color="#2a2d57"/></linearGradient>'
             '<linearGradient id="fl" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2a2238"/><stop offset="1" stop-color="#191626"/></linearGradient>'
             '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#151640"/><stop offset=".7" stop-color="#3a2b66"/><stop offset="1" stop-color="#6b3f72"/></linearGradient>'
             '<linearGradient id="cur" x1="0" y1="0" x2="14" y2="0" spreadMethod="repeat" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#4a3f78"/><stop offset=".5" stop-color="#5c5094"/><stop offset="1" stop-color="#4a3f78"/></linearGradient>'
             '<radialGradient id="lamp" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#ffc37a" stop-opacity=".42"/><stop offset=".55" stop-color="#ffb070" stop-opacity=".12"/><stop offset="1" stop-color="#ffb070" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="scr" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#7f97ff" stop-opacity=".34"/><stop offset="1" stop-color="#7f97ff" stop-opacity="0"/></radialGradient>'
             '<radialGradient id="vig" cx=".5" cy=".42" r=".62"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".55"/></radialGradient>'
             '<linearGradient id="ao" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#000" stop-opacity=".45"/><stop offset="1" stop-color="#000" stop-opacity="0"/></linearGradient>'
             '<filter id="blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="5"/></filter>'
             '<filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>'
             f'<clipPath id="oc"><rect width="{W}" height="{H}" rx="14"/></clipPath>'
             f'<clipPath id="room"><polygon points="{pts(P(0, 0, RZ), P(RX, 0, RZ), P(RX, 0, 0), P(RX, RY, 0), P(0, RY, 0), P(0, RY, RZ))}"/></clipPath>'
             '</defs>')
    b.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#ob)"/><g clip-path="url(#oc)">')
    # ── duvarlar: degrade + alt panel (lambri) + pervaz
    b.append(poly("url(#wl)", P(0, 0, 0), P(0, RY, 0), P(0, RY, RZ), P(0, 0, RZ)))
    b.append(poly("url(#wr)", P(0, 0, 0), P(RX, 0, 0), P(RX, 0, RZ), P(0, 0, RZ)))
    wz = 1.5
    b.append(poly("#171932", P(0, 0, 0), P(0, RY, 0), P(0, RY, wz), P(0, 0, wz)))
    b.append(poly("#1d203f", P(0, 0, 0), P(RX, 0, 0), P(RX, 0, wz), P(0, 0, wz)))
    for k in range(1, 18):  # lambri çıtaları
        b.append(f'<path d="M{pts(P(0, k * RY / 18, 0))} L{pts(P(0, k * RY / 18, wz))}" stroke="#ffffff" stroke-opacity=".035"/>')
        b.append(f'<path d="M{pts(P(k * RX / 18, 0, 0))} L{pts(P(k * RX / 18, 0, wz))}" stroke="#ffffff" stroke-opacity=".035"/>')
    b.append(f'<path d="M{pts(P(0, RY, wz))} L{pts(P(0, 0, wz))} L{pts(P(RX, 0, wz))}" stroke="#3a3e70" stroke-width="2.2"/>')
    b.append(f'<path d="M{pts(P(0, RY, RZ - .15))} L{pts(P(0, 0, RZ - .15))} L{pts(P(RX, 0, RZ - .15))}" stroke="#2c2f5a" stroke-width="3"/>')
    b.append(f'<path d="M{pts(P(0, 0, 0))} L{pts(P(0, 0, RZ))}" stroke="#000" stroke-opacity=".35" stroke-width="2"/>')  # köşe
    # ── zemin: parkeler + duvar dibi koyuluğu
    b.append(poly("url(#fl)", P(0, 0), P(RX, 0), P(RX, RY), P(0, RY)))
    rnd = random.Random(21)
    for i in range(int(RY / .55)):
        y0 = i * .55
        x = -rnd.uniform(0, 2.5)
        while x < RX:
            ln = rnd.uniform(2.2, 3.6)
            xa, xb = max(0, x), min(RX, x + ln)
            if xb > xa:
                tone = rnd.choice(["#2c2439", "#27203a", "#30283e", "#241e33"])
                b.append(poly(tone, P(xa, y0), P(xb, y0), P(xb, y0 + .53), P(xa, y0 + .53)))
            x += ln
    b.append(f'<g clip-path="url(#room)"><g filter="url(#blur)" opacity=".6">'
             + poly("#000", P(0, 0), P(RX, 0), P(RX, .5), P(0, .5)) + poly("#000", P(0, 0), P(.5, 0), P(.5, RY), P(0, RY)) + "</g></g>")
    # ── ışıklar (duvarlara vuran)
    lx, ly = P(.5, .5, 3.3)
    b.append(f'<ellipse cx="{lx:.0f}" cy="{ly + 60:.0f}" rx="230" ry="200" fill="url(#lamp)" clip-path="url(#room)"/>')
    sx, sy = P(6.0, .2, 4.0)
    b.append(f'<ellipse cx="{sx:.0f}" cy="{sy + 10:.0f}" rx="170" ry="120" fill="url(#scr)" clip-path="url(#room)"/>')

    # ── sol duvar: pencere + perdeler
    wy0, wy1, wz0, wz1 = 5.4, 2.0, 2.4, 5.3
    ww, wh = (wy0 - wy1) * S, (wz1 - wz0) * S
    win = [f'<g transform="{on_x(0, wy0, wz1)}">', f'<rect width="{ww:.0f}" height="{wh:.0f}" fill="url(#sky)"/>',
           f'<circle cx="{ww * .72:.0f}" cy="{wh * .26:.0f}" r="13" fill="#fff1cf"/><circle cx="{ww * .72 + 6:.0f}" cy="{wh * .26 - 4:.0f}" r="12" fill="#1c1b4a"/>']
    for i in range(22):
        win.append(f'<rect class="tw" x="{rnd.uniform(4, ww - 4):.0f}" y="{rnd.uniform(3, wh * .5):.0f}" width="2" height="2" fill="#e6e9ff" style="animation-delay:{-rnd.uniform(0, 4):.1f}s"/>')
    x = 0
    sez = season()
    while x < ww:
        bw, bh = rnd.uniform(10, 22), rnd.uniform(wh * .16, wh * .46)
        win.append(f'<rect x="{x:.0f}" y="{wh - bh:.0f}" width="{bw:.0f}" height="{bh:.0f}" fill="#100f2a"/>')
        if "kar" in sez:
            win.append(f'<rect x="{x:.0f}" y="{wh - bh - 2:.0f}" width="{bw:.0f}" height="3" rx="1.5" fill="#e8ecff"/>')
        for _ in range(int(bh / 8)):
            if rnd.random() < .4:
                win.append(f'<rect x="{x + rnd.uniform(2, bw - 4):.0f}" y="{wh - bh + rnd.uniform(3, bh - 4):.0f}" width="2.4" height="2.4" fill="#ffcf7a" opacity=".85"/>')
        x += bw + 1.5
    if "kar" in sez:  # yağan kar (pencere içinde)
        win.append(f'<clipPath id="wclip"><rect width="{ww:.0f}" height="{wh:.0f}"/></clipPath><g clip-path="url(#wclip)">')
        for i in range(30):
            d_ = rnd.uniform(4, 8)
            win.append(f'<circle class="kar" cx="{rnd.uniform(2, ww - 2):.0f}" cy="-6" r="{rnd.choice([1.2, 1.6, 2]):.1f}" fill="#f2f4ff" '
                       f'style="animation-duration:{d_:.1f}s;animation-delay:{-rnd.uniform(0, d_):.1f}s"/>')
        win.append("</g>")
    if "bayrak" in sez:  # milli bayram: kırmızı-beyaz flamalar
        n = 9
        for i in range(n):
            fx = 6 + i * (ww - 12) / (n - 1)
            fy = 8 + math.sin(i / (n - 1) * math.pi) * 10
            col = "#e30a17" if i % 2 == 0 else "#ffffff"
            win.append(f'<path d="M{fx - 6:.1f} {fy:.1f} L{fx + 6:.1f} {fy:.1f} L{fx:.1f} {fy + 13:.1f}z" fill="{col}"/>')
        win.append(f'<path d="M0 6 Q{ww / 2:.0f} 26 {ww:.0f} 6" stroke="#f2efe7" stroke-width=".8" fill="none"/>')
    if "fener" in sez:  # ramazan / bayram fenerleri
        for i, fx in enumerate([ww * .2, ww * .5, ww * .8]):
            ln = 16 + (i % 2) * 10
            col = ["#e2574c", "#ffb84d", "#5aa9e6"][i]
            win.append(f'<g class="fen" style="animation-delay:{-i * .7:.1f}s;transform-origin:{fx:.0f}px 0px"><path d="M{fx:.0f} 0 V{ln}" stroke="#d9b67f" stroke-width="1"/>'
                       f'<circle cx="{fx:.0f}" cy="{ln + 9}" r="11" fill="#ffcf7a" opacity=".25"/>'
                       f'<rect x="{fx - 6:.0f}" y="{ln + 1}" width="12" height="16" rx="5" fill="{col}"/>'
                       f'<rect x="{fx - 3:.0f}" y="{ln - 1}" width="6" height="3" fill="#d9b67f"/><rect x="{fx - 3:.0f}" y="{ln + 17}" width="6" height="2.5" fill="#d9b67f"/>'
                       f'<path d="M{fx:.0f} {ln + 3} V{ln + 15} M{fx - 4:.0f} {ln + 9} H{fx + 4:.0f}" stroke="#fff3c4" stroke-opacity=".7" stroke-width="1"/></g>')
    win += [f'<rect width="{ww:.0f}" height="{wh:.0f}" stroke="#454a80" stroke-width="6" fill="none"/>',
            f'<path d="M{ww / 2:.0f} 0 V{wh:.0f} M0 {wh * .45:.0f} H{ww:.0f}" stroke="#454a80" stroke-width="3.5"/>',
            # perdeler: kıvrımlı kumaş, iki yanda
            f'<path d="M-22 -14 h40 q-6 {wh * .5:.0f} 4 {wh + 22:.0f} h-44 q6 -{wh * .5:.0f} 0 -{wh + 22:.0f}z" fill="url(#cur)"/>',
            f'<path d="M{ww - 18:.0f} -14 h40 q-6 {wh * .5:.0f} 4 {wh + 22:.0f} h-44 q6 -{wh * .5:.0f} 0 -{wh + 22:.0f}z" fill="url(#cur)"/>',
            f'<rect x="-30" y="-20" width="{ww + 60:.0f}" height="5" rx="2.5" fill="#7a5644"/>', "</g>"]
    b += win
    b.append(box(0, wy1 - .1, wz0 - .12, .5, wy0 - wy1 + .2, .12, "#3c4078", top="#e8ecff" if "kar" in sez else None))  # pervaz (karda üstü beyaz)
    # 42 (sol duvar, pencerenin sağında)
    b.append(f'<g transform="{on_x(.01, 1.55, 4.9)}"><rect x="2" y="3" width="46" height="58" fill="#000" opacity=".3"/><rect width="46" height="58" fill="#ece9f4"/><rect width="46" height="7" fill="{C["warm"]}"/>'
             f'<text class="o" x="23" y="41" font-size="25" font-weight="600" fill="#171932" text-anchor="middle">42</text>'
             f'<text class="m" x="23" y="52" font-size="5.6" fill="#5d6385" text-anchor="middle">piscine</text></g>')
    # ışık zinciri (sarkan)
    for wall in ("l", "r"):
        n = 13
        pts_ = []
        for i in range(n):
            tt = i / (n - 1)
            sag = math.sin(tt * math.pi * 3) ** 2 * .3
            pts_.append(P(.04, RY * (1 - tt), RZ - .5 - sag) if wall == "l" else P(RX * tt, .04, RZ - .5 - sag))
        b.append(f'<polyline points="{pts(*pts_)}" stroke="#0e1024" stroke-width="1.2" fill="none"/>')
        for i, (X, Y) in enumerate(pts_):
            col = ["#ffd27a", "#aebcff", "#ff9fb3", "#9ef0c5"][(i + (wall == "r")) % 4]
            b.append(f'<circle cx="{X:.1f}" cy="{Y + 3:.1f}" r="7" fill="{col}" opacity=".18" filter="url(#blur)"/>')
            b.append(f'<circle class="bl" cx="{X:.1f}" cy="{Y + 3:.1f}" r="2.8" fill="{col}" style="animation-delay:{-(i % 5) * .6:.1f}s"/>')

    # ── sağ duvar: raf + kupalar, SEAL, NASA posteri
    b.append(f'<g opacity=".5" filter="url(#blur)">{poly("#000", P(.6, 0, 3.7), P(3.6, 0, 3.7), P(3.6, 0, 3.3), P(.6, 0, 3.3))}</g>')
    b.append(box(.6, 0, 3.72, 3.0, .8, .13, "#8a6048"))
    for (x_, col, n) in [(1.05, C["gold"], "1"), (1.8, C["gold"], "1"), (2.55, C["silver"], "2"), (3.25, C["warm"], "4")]:
        b.append(trophy(x_, .42, 3.85, col, n, 1.0 if n == "1" else .86))
    b.append(f'<g transform="{on_y(3.95, .01, 5.75)}"><rect x="2" y="3" width="46" height="58" fill="#000" opacity=".3"/><rect width="46" height="58" fill="#f2efe7"/>'
             f'<text class="o" x="23" y="16" font-size="9.5" font-weight="600" fill="#171932" text-anchor="middle">SEAL</text>'
             + "".join(f'<rect x="7" y="{22 + i * 6}" width="{32 - (i % 3) * 7}" height="2" fill="#b9bccb"/>' for i in range(5))
             + '<text class="m" x="23" y="54" font-size="4.8" fill="#5d6385" text-anchor="middle">ISAS 2026</text><circle cx="23" cy="2.5" r="2.8" fill="#ff6b5e"/></g>')
    b.append(f'<g transform="{on_y(7.85, .01, 6.0)}"><rect x="3" y="4" width="66" height="86" fill="#000" opacity=".3"/><rect width="66" height="86" fill="#101a44"/>'
             f'<rect x="4" y="4" width="58" height="78" stroke="#aebcff" stroke-opacity=".45" fill="none"/>'
             f'<circle cx="33" cy="70" r="26" fill="#1c2a66"/><circle cx="24" cy="64" r="4" fill="#2a3a80"/><circle cx="42" cy="76" r="3" fill="#2a3a80"/>'
             f'<path d="M33 16 c9 9 11 22 8 35 h-16 c-3 -13 -1 -26 8 -35z" fill="#eef0fa"/><path d="M33 16 c9 9 11 22 8 35 h-8z" fill="#c9cde0"/>'
             f'<circle cx="33" cy="32" r="3.6" fill="#7fa0ff"/><path d="M25 50 l-7 9 7 -1 M41 50 l7 9 -7 -1" fill="#ff6b5e"/><path class="fla" d="M28 52 q5 14 10 0" fill="#ffd27a"/>'
             f'<text class="o" x="33" y="11" font-size="5.8" font-weight="600" fill="#aebcff" text-anchor="middle" letter-spacing=".6">NASA SPACE APPS</text></g>')

    # ── ayaklı lamba (köşe)
    b.append(shadow(.35, .35, .5, .5, .2, .5))
    b.append(box(.38, .38, 0, .44, .44, .08, "#2a2c40"))
    b.append(box(.56, .56, .08, .08, .08, 2.75, "#3a3d55", hl=False))
    X, Y = P(.6, .6, 3.2)
    b.append(f'<path d="M{X - 22:.0f} {Y + 18:.0f} L{X - 12:.0f} {Y - 8:.0f} L{X + 12:.0f} {Y - 8:.0f} L{X + 22:.0f} {Y + 18:.0f}z" fill="#f3d6a2"/>'
             f'<path d="M{X:.0f} {Y - 8:.0f} L{X + 12:.0f} {Y - 8:.0f} L{X + 22:.0f} {Y + 18:.0f} L{X:.0f} {Y + 18:.0f}z" fill="#d9b67f"/>'
             f'<ellipse cx="{X:.0f}" cy="{Y + 18:.0f}" rx="22" ry="5" fill="#ffe9c0"/>')

    # ── halı
    b.append(f'<g transform="{on_z(3.7, 4.4, 0)}"><rect width="{3.8 * S:.0f}" height="{3.3 * S:.0f}" rx="18" fill="#3a2f5e"/>'
             f'<rect x="10" y="10" width="{3.8 * S - 20:.0f}" height="{3.3 * S - 20:.0f}" rx="12" stroke="#c9a7ff" stroke-opacity=".3" stroke-width="2.5" fill="none"/>'
             + "".join(f'<rect x="{22 + i * 18}" y="22" width="8" height="{3.3 * S - 44:.0f}" rx="4" fill="#4b3d78"/>' for i in range(7)) + "</g>")

    # ── masa (sağ duvara dayalı) + çekmece ünitesi
    dx0, dx1, dy, dz = 3.7, 9.7, 2.15, 2.45
    b.append(shadow(dx0, 0, dx1 - dx0, dy, .1, .5))
    b.append(box(dx1 - 1.5, .05, 0, 1.45, dy - .15, dz, "#5e4234"))   # çekmeceler
    for k in range(3):
        z0 = .25 + k * .72
        b.append(poly("#6b4a3a", P(dx1 - 1.45, dy - .1, z0), P(dx1 - .1, dy - .1, z0), P(dx1 - .1, dy - .1, z0 + .58), P(dx1 - 1.45, dy - .1, z0 + .58)))
        hx, hy = P(dx1 - .78, dy - .1, z0 + .36)
        b.append(f'<rect x="{hx - 7:.0f}" y="{hy - 1.5:.0f}" width="14" height="3" rx="1.5" fill="#c9a07a"/>')
    for (lx_, ly_) in [(dx0 + .08, .1), (dx0 + .08, dy - .22)]:
        b.append(box(lx_, ly_, 0, .14, .14, dz, "#3a2a24", hl=False))
    b.append(box(dx0, 0, dz, dx1 - dx0, dy, .18, "#8f6449"))
    # büyük monitör (terminal)
    mx0, mx1, mz0, mz1 = 4.55, 7.55, 3.0, 4.85
    b.append(box(5.85, .5, dz + .18, .38, .28, .06, "#2a2c40"))
    b.append(box(5.97, .5, dz + .24, .14, .12, .5, "#33354d", hl=False))
    b.append(box(mx0, .32, mz0, mx1 - mx0, .14, mz1 - mz0, "#202234"))
    tw_, th_ = (mx1 - mx0) * S - 10, (mz1 - mz0) * S - 10
    lines = [("$ ", "ffuf -u target/FUZZ", C["ink"]), ("[+] ", "/api/v2/users  200", "#9ef0c5"), ("[!] ", "IDOR: id=1042", C["warm"]),
             ("→ ", "rapor gönderildi ✓", C["hero"])]
    term = [f'<g transform="{on_y(mx0 + .14, .46, mz1 - .14)}"><rect width="{tw_:.0f}" height="{th_:.0f}" rx="2" fill="#0a0d1c"/>'
            f'<rect width="{tw_:.0f}" height="9" fill="#151a33"/><circle cx="6" cy="4.5" r="1.8" fill="#ff6b5e"/><circle cx="12" cy="4.5" r="1.8" fill="#ffd27a"/><circle cx="18" cy="4.5" r="1.8" fill="#9ef0c5"/>']
    for i, (p, s, col) in enumerate(lines):
        term.append(f'<text class="m tl" x="6" y="{22 + i * 12}" font-size="8" fill="{col}" xml:space="preserve" style="animation-delay:{i * .9:.1f}s">'
                    f'<tspan fill="{C["mute"]}">{esc(p)}</tspan>{esc(s)}</text>')
    term.append(f'<rect class="cur" x="6" y="{22 + 4 * 12 - 7}" width="5" height="8.5" fill="{C["hero"]}"/>')
    term.append(f'<rect width="{tw_:.0f}" height="{th_:.0f}" fill="url(#scr)" opacity=".5"/></g>')
    b += term
    b.append(f'<g transform="{on_y(mx1 - .7, .47, mz1 - .02)}"><rect width="22" height="22" fill="#ffe27a" transform="rotate(5)"/><rect width="22" height="5" fill="#f0cf5a" transform="rotate(5)"/>'
             f'<text class="m" x="11" y="15" font-size="6" font-weight="600" fill="#5a4a1a" text-anchor="middle" transform="rotate(5)">MCP</text></g>')
    # küçük monitör (Masa)
    nx0, nx1, nz0, nz1 = 7.9, 9.5, 2.95, 4.0
    b.append(box(8.55, .55, dz + .18, .3, .22, .05, "#2a2c40"))
    b.append(box(8.64, .55, dz + .23, .12, .1, .3, "#33354d", hl=False))
    b.append(box(nx0, .38, nz0, nx1 - nx0, .13, nz1 - nz0, "#202234"))
    iw, ih = (nx1 - nx0) * S - 8, (nz1 - nz0) * S - 8
    b.append(f'<g transform="{on_y(nx0 + .1, .51, nz1 - .1)}"><image href="data:image/png;base64,{b64(SRC / "masa-oda.png")}" width="{iw:.0f}" height="{ih:.0f}" preserveAspectRatio="xMidYMid slice" style="image-rendering:pixelated"/></g>')
    # klavye, mouse, kupa
    b.append(box(4.85, 1.0, dz + .18, 2.2, .66, .06, "#2e3046"))
    for r_ in range(3):
        b.append(f'<g transform="{on_z(4.95, 1.08 + r_ * .19, dz + .245)}">' + "".join(f'<rect x="{c * 7.3:.1f}" y="0" width="6" height="5" rx="1" fill="#454866"/>' for c in range(11)) + "</g>")
    b.append(box(7.3, 1.1, dz + .18, .26, .4, .07, "#3a3d55"))
    b.append(box(4.05, 1.3, dz + .18, .36, .36, .42, "#ece9f4"))
    kx, ky = P(4.23, 1.48, dz + .62)
    for i in range(3):
        b.append(f'<path class="st" d="M{kx + (i - 1) * 4:.1f} {ky:.1f} q-3 -6 0 -12 q3 -6 0 -12" stroke="#ffffff" stroke-opacity=".4" stroke-width="1.5" style="animation-delay:{i * .5:.1f}s"/>')
    # Mühür
    b.append(f'<g transform="{on_z(7.95, 1.0, dz + .185)}"><rect width="{1.25 * S:.0f}" height="{.9 * S:.0f}" fill="#f2efe7"/>'
             f'<g class="mk"><circle cx="{.62 * S:.0f}" cy="{.45 * S:.0f}" r="12.5" stroke="{C["red"]}" stroke-width="2"/>'
             f'<text class="o" x="{.62 * S:.0f}" y="{.45 * S + 2.5:.0f}" font-size="4.6" font-weight="600" fill="{C["red"]}" text-anchor="middle">GÜVENLİ</text></g></g>')
    hx, hy = P(8.55, 1.45, dz + .185)
    b.append(f'<g class="stamp"><rect x="{hx - 10:.0f}" y="{hy - 17:.0f}" width="20" height="8" rx="2" fill="{C["red"]}"/><rect x="{hx:.0f}" y="{hy - 17:.0f}" width="10" height="8" rx="2" fill="#d4544a"/>'
             f'<rect x="{hx - 4:.0f}" y="{hy - 33:.0f}" width="8" height="16" fill="#4a3429"/><ellipse cx="{hx:.0f}" cy="{hy - 34:.0f}" rx="9" ry="5.5" fill="#6b4a3a"/></g>')
    # ofis sandalyesi
    cx0, cy0 = 5.45, 2.55
    b.append(shadow(cx0 - .1, cy0, 1.5, 1.4, .1, .45))
    X, Y = P(cx0 + .65, cy0 + .6, .12)
    for a in range(5):
        ang = a / 5 * math.tau + .3
        ex, ey = X + math.cos(ang) * 22, Y + math.sin(ang) * 11
        b.append(f'<path d="M{X:.0f} {Y:.0f} L{ex:.0f} {ey:.0f}" stroke="#2a2c40" stroke-width="4" stroke-linecap="round"/><circle cx="{ex:.0f}" cy="{ey + 3:.0f}" r="3" fill="#15172a"/>')
    b.append(box(cx0 + .58, cy0 + .53, .12, .14, .14, 1.0, "#3a3d55", hl=False))
    b.append(box(cx0, cy0, 1.12, 1.3, 1.25, .22, "#3d3a72"))
    b.append(box(cx0, cy0 + 1.08, 1.34, 1.3, .2, 1.55, "#3d3a72", top=shade("#3d3a72", .2)))
    b.append(box(cx0 + .2, cy0 + 1.06, 2.25, .9, .05, .45, "#4e4a8c", hl=False))

    # ── sol duvar önü: dolap (sismograf + kitaplar)
    b.append(shadow(0, 2.1, 1.35, 3.1, .15, .5))
    b.append(box(0, 2.1, 0, 1.35, 3.1, 1.75, "#5e4234"))
    for k in range(2):
        y0 = 2.25 + k * 1.5
        b.append(poly("#6b4a3a", P(1.35, y0, .2), P(1.35, y0 + 1.35, .2), P(1.35, y0 + 1.35, 1.55), P(1.35, y0, 1.55)))
        hx, hy = P(1.35, y0 + (1.2 if k == 0 else .15), .95)
        b.append(f'<rect x="{hx - 1.5:.0f}" y="{hy - 7:.0f}" width="3" height="14" rx="1.5" fill="#c9a07a"/>')
    b.append(box(.22, 2.4, 1.75, .95, 1.5, .42, "#3a3d5c"))
    rnd2 = random.Random(5)
    wave = " ".join(f"{k},{(14 if 60 < k < 110 else 3) * (rnd2.random() - .5) * 2 + 8:.1f}" for k in range(0, 241, 4))
    pw, ph = .72 * S, 1.3 * S
    b.append(f'<g transform="{on_z(.34, 2.5, 2.18)}"><rect width="{pw:.0f}" height="{ph:.0f}" fill="#f2efe7"/>'
             f'<svg width="{pw:.0f}" height="{ph:.0f}" viewBox="0 0 {pw:.0f} {ph:.0f}"><g transform="translate({pw - 4:.0f} 0) rotate(90)">'
             f'<g class="sz"><polyline points="{wave}" stroke="{C["red"]}" stroke-width="1.2" fill="none"/><polyline points="{wave}" transform="translate(240 0)" stroke="{C["red"]}" stroke-width="1.2" fill="none"/></g></g></svg></g>')
    X, Y = P(1.0, 3.2, 2.17)
    b.append(f'<circle class="led" cx="{X:.0f}" cy="{Y:.0f}" r="2.4" fill="#9ef0c5"/>')
    for (y_, h_, col) in [(4.15, .78, "#4f6bd8"), (4.45, .62, "#ff9f7f"), (4.7, .86, "#9ef0c5"), (4.92, .7, "#c9a7ff")]:
        b.append(box(.25, y_, 1.75, .85, .24, h_, col))

    # ── yatak (sol duvar önü) + uyuyan kedi
    bx0, by0, bx1, by1 = 0, 5.55, 3.1, 8.95
    b.append(shadow(bx0, by0, bx1 - bx0, by1 - by0, .2, .55))
    b.append(box(bx0, by0, 0, bx1 - bx0, by1 - by0, .55, "#6b4a3a"))
    b.append(box(bx0, by0 - .02, 0, .22, by1 - by0 + .02, 1.6, "#7a5644"))          # başlık
    b.append(box(.22, by0 + .08, .55, bx1 - .3, by1 - by0 - .16, .32, "#dcd8ec"))     # şilte
    b.append(box(.35, by0 + .4, .87, .85, 1.25, .2, "#f4f1fb"))                       # yastık
    b.append(box(.35, by0 + 1.85, .87, .85, 1.25, .2, "#f4f1fb"))
    b.append(box(1.35, by0 + .05, .87, bx1 - 1.38, by1 - by0 - .1, .14, "#5a55b0", top="#6a65c4"))  # yorgan
    b.append(f'<path d="M{pts(P(1.35, by0 + .05, 1.01))} L{pts(P(1.35, by1 - .05, 1.01))}" stroke="#ffffff" stroke-opacity=".3" stroke-width="2"/>')
    cx_, cy_ = P(2.2, 7.3, 1.01)
    b.append(f'<g transform="translate({cx_:.0f} {cy_:.0f})"><ellipse cx="0" cy="-2" rx="22" ry="6" fill="#000" opacity=".25"/><g class="cat">'
             f'<ellipse cx="0" cy="-9" rx="20" ry="11" fill="#e2a46b"/><ellipse cx="-3" cy="-12" rx="12" ry="5" fill="#f0bd88"/>'
             f'<path d="M-8 -18 q3 6 0 12 M0 -19 q3 6 0 13 M8 -18 q3 6 0 12" stroke="#c98a52" stroke-width="2" fill="none"/>'
             f'<circle cx="16" cy="-12" r="8.5" fill="#e2a46b"/><path d="M10 -18 l2 -8 5 6z M18 -19 l5 -7 2 8z" fill="#e2a46b"/>'
             f'<path d="M12.5 -12 q2 1.5 4 0 M18.5 -12 q2 1.5 4 0" stroke="#5a3a22" stroke-width="1.1" fill="none"/>'
             f'<path d="M-19 -6 q-12 4 -5 11 q7 3 13 -2" stroke="#e2a46b" stroke-width="4.5" fill="none" stroke-linecap="round"/></g></g>')
    b.append(f'<text class="m zz" x="{cx_ + 26:.0f}" y="{cy_ - 30:.0f}" font-size="11" fill="{C["dim"]}">z</text>')

    # ── yılbaşı ağacı (20 Aralık – 3 Ocak)
    if "yilbasi" in sez:
        b.append(shadow(1.8, .9, .9, .9, .2, .5))
        b.append(box(2.0, 1.1, 0, .5, .5, .45, "#a94f3c"))
        X, Y = P(2.25, 1.35, .45)
        tiers = [(46, 0, 52), (38, -34, 44), (28, -64, 36)]
        for hw, dy_, hh in tiers:
            b.append(f'<path d="M{X - hw:.0f} {Y + dy_:.0f} L{X:.0f} {Y + dy_ - hh:.0f} L{X + hw:.0f} {Y + dy_:.0f}z" fill="#2f8a5c"/>'
                     f'<path d="M{X:.0f} {Y + dy_ - hh:.0f} L{X + hw:.0f} {Y + dy_:.0f} L{X:.0f} {Y + dy_:.0f}z" fill="#25704a"/>')
        rr = random.Random(12)
        for i in range(16):
            hw, dy_, hh = tiers[i % 3]
            ox_ = rr.uniform(-hw * .7, hw * .7)
            oy_ = dy_ - rr.uniform(4, max(5, hh * (1 - abs(ox_) / hw) * .8))
            col = ["#ffd27a", "#ff6b5e", "#aebcff", "#9ef0c5"][i % 4]
            b.append(f'<circle class="bl" cx="{X + ox_:.0f}" cy="{Y + oy_:.0f}" r="2.6" fill="{col}" style="animation-delay:{-(i % 5) * .5:.1f}s"/>')
        b.append(f'<path d="M{X:.0f} {Y - 108:.0f} l3 7 7 0 -6 4 3 7 -7 -4 -7 4 3 -7 -6 -4 7 0z" fill="#ffd27a"/>')

    # ── yan sehpa + laptop (Akbank CNN)
    sx0, sy0 = 7.9, 6.0
    b.append(shadow(sx0, sy0, 1.4, 1.2, .15, .5))
    for (a_, c_) in [(0, 0), (1.25, 0), (0, 1.05), (1.25, 1.05)]:
        b.append(box(sx0 + a_, sy0 + c_, 0, .12, .12, 1.15, "#3a2a24", hl=False))
    b.append(box(sx0, sy0, 1.15, 1.4, 1.2, .12, "#8f6449"))
    b.append(box(sx0 + .25, sy0 + .3, 1.27, .95, .7, .05, "#b9bdd0"))
    b.append(box(sx0 + .25, sy0 + .26, 1.32, .95, .05, .62, "#9ea3ba"))
    sw_, sh_ = .95 * S - 6, .62 * S - 6
    net = [f'<g transform="{on_y(sx0 + .3, sy0 + .31, 1.89)}"><rect width="{sw_:.0f}" height="{sh_:.0f}" fill="#0a0d1c"/>']
    L1, L2, L3 = [5, 11, 17], [3.5, 9, 14.5, 20], [8, 14]
    xs = [5, sw_ / 2, sw_ - 5]
    for li, (A, B) in enumerate([(L1, L2), (L2, L3)]):
        for a in A:
            for bb in B:
                net.append(f'<line x1="{xs[li]:.1f}" y1="{a}" x2="{xs[li + 1]:.1f}" y2="{bb}" stroke="#9ef0c5" stroke-opacity=".3" stroke-width=".5"/>')
    for li, ys in enumerate([L1, L2, L3]):
        for yy in ys:
            net.append(f'<circle class="nd" cx="{xs[li]:.1f}" cy="{yy}" r="1.8" fill="#9ef0c5" style="animation-delay:{li * .35:.2f}s"/>')
    net.append("</g>")
    b += net
    # bitki (masanın ucunda, yerde)
    b.append(shadow(9.15, 2.5, .6, .6, .15, .5))
    b.append(box(9.15, 2.5, 0, .6, .6, .62, "#c46f53"))
    px_, py_ = P(9.45, 2.8, .62)
    b.append(f'<g class="leaf"><path d="M{px_:.0f} {py_:.0f} c-16 -10 -19 -30 -7 -40 c2 14 7 26 7 40z" fill="#4fae7c"/>'
             f'<path d="M{px_:.0f} {py_:.0f} c14 -13 21 -28 12 -40 c-4 12 -9 24 -12 40z" fill="#5fbf8a"/>'
             f'<path d="M{px_:.0f} {py_:.0f} c-2 -19 0 -35 5 -47 c3 16 2 30 -5 47z" fill="#6fd09a"/></g>')
    # vinyet
    b.append(f'<rect width="{W}" height="{H - 150}" fill="url(#vig)"/>')
    b.append("</g>")

    # ── numaralı işaretler + lejant
    items = [
        (P(2.1, .42, 4.55), "Kupa rafı", "BiP Night 1 · Voyager 1 · Çözüm Sende 2 · Bayrak Sende 4", C["gold"]),
        (P(4.75, .46, 5.12), "Bug bounty", "HackerOne · Bugcrowd · BugBounter", C["hero"]),
        (P(7.2, .47, 5.05), "MCP güvenliği", "araştırma sürüyor", "#ffe27a"),
        (P(8.7, .5, 4.25), "Masa", "Windows masaüstü uygulaması", C["hero"]),
        (P(8.55, 1.45, 3.35), "Mühür", "TEKNOFEST 2026 · güven katmanı", C["red"]),
        (P(8.75, .01, 6.25), "NASA Space Apps", "global aday", C["hero"]),
        (P(4.6, .01, 6.0), "SEAL", "ISAS 2026 bildirisi", C["hero"]),
        (P(0, 1.0, 5.1), "42 Discovery Piscine", "4 günlük kamp", C["warm"]),
        (P(.7, 3.2, 2.75), "deprem-radar", "canlı deprem haritası", C["warm"]),
        (P(8.6, 6.4, 2.25), "Akbank derin öğrenme", "CNN ile görüntü sınıflandırma", "#9ef0c5"),
        (P(2.2, 7.3, 1.75), "Kedi", "proje değil, uyuyor", C["dim"]),
    ]
    for i, ((X, Y), _, _, col) in enumerate(items):
        b.append(pin(X, Y, i + 1, col))
    ly0 = H - 138
    b.append(f'<path d="M24 {ly0 - 14} H{W - 24}" stroke="{C["line"]}"/>')
    cols, cws = 3, [344, 254, 254]
    for i, (_, title, sub, col) in enumerate(items):
        x = 24 + sum(cws[:i % cols])
        y = ly0 + (i // cols) * 32
        b.append(f'<circle cx="{x + 9:.0f}" cy="{y + 9:.0f}" r="8.5" fill="#0b0e1f" stroke="{col}" stroke-width="1.4"/>'
                 + t(x + 9, y + 12.5, str(i + 1), 9.5, C["ink"], weight=600, anchor="middle")
                 + t(x + 26, y + 9, title, 12, C["ink"], weight=600) + t(x + 26, y + 23, sub, 9.6, C["dim"]))
    b.append(f'<text class="m" x="20" y="34" font-size="14" fill="{C["dim"]}" xml:space="preserve"><tspan fill="{C["warm"]}">$</tspan> ls ~/oda</text>')
    b.append(t(20, 56, "Her obje bir proje ya da", 12.5, C["mute"]))
    b.append(t(20, 72, "bir yarışmadan kalma.", 12.5, C["mute"]))
    css = ("@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}.tw{animation:tw 3.6s steps(3) infinite}"
           "@keyframes bl{0%,100%{opacity:1}50%{opacity:.35}}.bl{animation:bl 3s steps(2) infinite}"
           "@keyframes tl{0%{opacity:0}3%,88%{opacity:1}96%,100%{opacity:0}}.tl{animation:tl 6s steps(1) infinite backwards}"
           "@keyframes cur{50%{opacity:0}}.cur{animation:cur 1s steps(1) infinite}"
           "@keyframes st{0%{opacity:0;transform:translateY(4px)}40%{opacity:1}100%{opacity:0;transform:translateY(-10px)}}.st{animation:st 2.4s ease-out infinite}"
           "@keyframes stamp{0%,20%{transform:translateY(-24px)}30%{transform:translateY(2px)}36%{transform:translateY(0)}60%,100%{transform:translateY(-24px)}}"
           ".stamp{animation:stamp 3.4s cubic-bezier(.5,0,.3,1) infinite}"
           "@keyframes mk{0%,29%{opacity:.2}31%,90%{opacity:1}100%{opacity:.2}}.mk{animation:mk 3.4s linear infinite}"
           "@keyframes sz{to{transform:translateX(-240px)}}.sz{animation:sz 6s linear infinite}"
           "@keyframes cat{0%,100%{transform:scale(1)}50%{transform:scale(1.03,1.07)}}.cat{animation:cat 3.4s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}"
           "@keyframes zz{0%{opacity:0;transform:translate(0,0)}30%{opacity:1}100%{opacity:0;transform:translate(8px,-16px)}}.zz{animation:zz 3s ease-out infinite}"
           "@keyframes leaf{0%,100%{transform:rotate(-2deg)}50%{transform:rotate(2deg)}}.leaf{animation:leaf 4s ease-in-out infinite;transform-box:fill-box;transform-origin:50% 100%}"
           "@keyframes fla{0%,100%{opacity:1}50%{opacity:.5}}.fla{animation:fla .4s steps(2) infinite}"
           "@keyframes gl{0%,70%,100%{opacity:0}80%{opacity:1}}.gl{animation:gl 4s linear infinite}"
           "@keyframes led{50%{opacity:.2}}.led{animation:led 1.2s steps(1) infinite}"
           "@keyframes nd{0%,100%{opacity:.35}50%{opacity:1}}.nd{animation:nd 1.4s ease-in-out infinite}"
           "@keyframes kar{to{transform:translate(6px,130px)}}.kar{animation:kar 6s linear infinite}"
           "@keyframes fen{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg)}}.fen{animation:fen 3.2s ease-in-out infinite}"
           "@keyframes pulse{0%{transform:scale(.8);opacity:.9}100%{transform:scale(1.7);opacity:0}}.pulse{animation:pulse 2.4s ease-out infinite;transform-box:fill-box;transform-origin:50% 50%}")
    return svg(W, H, "Ömer'in odası: kupa rafı (BiP Night 1., Voyager 1., Çözüm Sende 2., Bayrak Sende 4.), bug bounty terminali, MCP notu, Masa, Mühür damgası, "
               "NASA Space Apps posteri, SEAL bildirisi, 42 Discovery, deprem-radar sismografı, Akbank CNN laptopu, yatakta uyuyan kedi.", b, css, font=True)


# ════════════════════════════════════════════════════════════════════════
#  imza
# ════════════════════════════════════════════════════════════════════════
def http(url, js=True):
    tok = os.environ.get("GITHUB_TOKEN", "")
    h = {"User-Agent": "profil-readme", **({"Authorization": f"Bearer {tok}"} if tok and "api.github.com" in url else {})}
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=20) as r:
        raw = r.read()
    return json.loads(raw) if js else raw


def canli():
    """son commit + blogdaki son yazı; alınamazsa son bilinen değer (assets/src/canli.json)"""
    cache = SRC / "canli.json"
    d = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    u = CONFIG["gh"]
    try:
        repos = http(f"https://api.github.com/users/{u}/repos?sort=pushed&per_page=15")
        r = next(x for x in repos if x["name"] != u and not x["fork"])
        c = http(f"https://api.github.com/repos/{u}/{r['name']}/commits?per_page=1")[0]
        d["commit"] = {"repo": r["name"], "msg": c["commit"]["message"].split("\n")[0], "date": c["commit"]["author"]["date"][:10]}
    except Exception as ex:
        print("son commit alınamadı:", ex)
    try:
        item = ET.fromstring(http(CONFIG["feed"], js=False)).find("channel/item")
        d["blog"] = {"title": item.findtext("title").strip(), "link": item.findtext("link").strip(),
                     "date": parsedate_to_datetime(item.findtext("pubDate")).date().isoformat()}
    except Exception as ex:
        print("blog alınamadı:", ex)
    cache.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return d


def tarih(iso):
    y, m, g = iso.split("-")
    return f"{g}.{m}.{y}"


def kisalt(s, n):
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def imza(live):
    u = CONFIG["user"]
    rows = [("p", "ls stack/"), ("o", CONFIG["stack"], C["ink"])]
    if live.get("commit"):
        c = live["commit"]
        rows += [("p", "git log -1 --oneline"), ("o", f'{c["repo"]} · {kisalt(c["msg"], 64)} · {tarih(c["date"])}', "#9ef0c5")]
    if live.get("blog"):
        bl = live["blog"]
        rows += [("p", "tail -1 ~/blog/yazilar"), ("o", f'"{kisalt(bl["title"], 66)}" · {tarih(bl["date"])}', C["hero"])]
    rows.append(("p", f'echo "şu an: {CONFIG["now"]}"', True))
    H = 30 + len(rows) * 27 + 14
    b = [f'<rect x=".5" y=".5" width="899" height="{H - 1}" rx="12" fill="{C["bg"]}" stroke="{C["line"]}"/>']
    for i, row in enumerate(rows):
        y = 40 + i * 27
        dur = .3 + i * .35
        if row[0] == "p":
            curs = f'<tspan class="cur" fill="{C["warm"]}"> █</tspan>' if len(row) > 2 else ""
            b.append(f'<text class="m s" style="animation-duration:{dur:.2f}s" x="28" y="{y}" font-size="14" fill="{C["dim"]}" xml:space="preserve">'
                     f'<tspan fill="{C["warm"]}">{u}</tspan>@github:~$ {esc(row[1])}{curs}</text>')
        else:
            b.append(f'<text class="m s" style="animation-duration:{dur:.2f}s" x="28" y="{y}" font-size="14" fill="{row[2]}" xml:space="preserve">{esc(row[1])}</text>')
    css = "@keyframes s{0%,99%{opacity:0}100%{opacity:1}}.s{animation:s 1s steps(1) forwards}@keyframes cur{50%{opacity:0}}.cur{animation:cur 1.1s steps(1) infinite}"
    alt = (f"Stack: {CONFIG['stack']}. "
           + (f"Son commit: {live['commit']['repo']}, {live['commit']['msg']}. " if live.get("commit") else "")
           + (f"Son blog yazısı: {live['blog']['title']}. " if live.get("blog") else "")
           + f"Şu an: {CONFIG['now']}.")
    return svg(900, H, alt, b, css), alt


def link_btn(i, label):
    w = int(len(label) * 8.6 + 46)
    h = 36
    first = i == 0
    col = C["hero"] if first else C["dim"]
    b = [f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7" fill="{C["bg"]}" stroke="{C["hero"] if first else "#2a2f52"}" stroke-opacity="{.8 if first else 1}"/>',
         f'<text class="m" x="14" y="23" font-size="13.5" fill="{col}" xml:space="preserve"><tspan fill="{C["warm"]}">›</tspan> {esc(label.lower())}</text>']
    return svg(w, h, label, b)


def readme(imza_alt):
    def btn(pre, lst, h=36):
        return "&nbsp;".join(f'<a href="{u}"><img src="assets/{pre}-{i}.svg" height="{h}" alt="{esc(l)}"></a>' for i, (l, u) in enumerate(lst))
    return "\n".join([
        "<!-- Bu dosya scripts/generate.py ile üretilir; elle düzenleme, CONFIG'i değiştir. -->",
        f'<img src="assets/hero.svg" width="100%" alt="{esc(CONFIG["name"])}: ASCII portre. {esc("".join(CONFIG["line"]))}.">', "",
        btn("l", CONFIG["links"]), "",
        CONFIG["intro"], "",
        f'<sub><i>EN · {esc(CONFIG["en"])}<a href="https://github.com/{CONFIG["gh"]}/masa">Masa</a>.</i></sub>', "",
        f'<img src="assets/oda.svg" width="100%" alt="Ömer\'in odası: her obje bir proje ya da kazanılmış bir şey.">', "",
        btn("pr", CONFIG["projects"], 32), "",
        f'<img src="assets/imza.svg" width="100%" alt="{esc(imza_alt)}">', ""])


def main():
    for f in list(OUT.glob("*.svg")) + list(OUT.glob("*.gif")):
        f.unlink()
    (OUT / "hero.svg").write_text(hero(), encoding="utf-8")
    (OUT / "oda.svg").write_text(oda(), encoding="utf-8")
    live = canli()
    s, alt = imza(live)
    (OUT / "imza.svg").write_text(s, encoding="utf-8")
    for i, (label, _) in enumerate(CONFIG["links"]):
        (OUT / f"l-{i}.svg").write_text(link_btn(i, label), encoding="utf-8")
    for i, (label, _) in enumerate(CONFIG["projects"]):
        (OUT / f"pr-{i}.svg").write_text(link_btn(-1, label), encoding="utf-8")
    (ROOT / "README.md").write_text(readme(alt), encoding="utf-8")
    print("README.md + hero.svg, oda.svg, imza.svg yazıldı")


if __name__ == "__main__":
    main()
