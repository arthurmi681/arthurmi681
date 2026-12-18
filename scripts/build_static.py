#!/usr/bin/env python3
"""Gera banner, about, botões de contato e stack (preto e branco). Rode: python scripts/build_static.py (precisa de Pillow)."""
import os, io, base64, glob
from html import escape
from PIL import Image, ImageOps

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
A = os.path.join(ROOT, "assets")
MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
SANS = "'Helvetica Neue',Helvetica,Arial,sans-serif"

def w(path, txt):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w", encoding="utf-8").write(txt)

# ---------- banner ----------
w(f"{A}/banner.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="320" viewBox="0 0 1280 320">
<defs><pattern id="d" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="#1c2128"/></pattern>
<radialGradient id="g"><stop offset="0" stop-color="#fff" stop-opacity=".10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient></defs>
<style>@keyframes s{{to{{transform:rotate(360deg)}}}}.r{{transform-box:fill-box;transform-origin:center;animation:s 60s linear infinite}}</style>
<rect width="1280" height="320" fill="#0d1117"/><rect width="1280" height="320" fill="url(#d)"/>
<circle cx="1060" cy="160" r="170" fill="url(#g)"/>
<circle class="r" cx="1060" cy="160" r="135" fill="none" stroke="#fff" stroke-opacity=".5" stroke-dasharray="2 10"/>
<circle cx="1060" cy="160" r="105" fill="none" stroke="#fff" stroke-opacity=".18"/>
<circle cx="1060" cy="160" r="72" fill="none" stroke="#fff" stroke-opacity=".35"/>
<circle cx="1060" cy="160" r="38" fill="#000" stroke="#fff" stroke-width="2"/>
<rect x=".5" y=".5" width="1279" height="319" rx="14" fill="none" stroke="#30363d"/>
<text x="64" y="72" fill="#6b6b6b" font-family="{MONO}" font-size="14" letter-spacing="2">arthurmi681 / README.md</text>
<text x="60" y="196" fill="#fff" font-family="{SANS}" font-size="124" font-weight="800" letter-spacing="14">MIYAZAKI</text>
<text x="64" y="246" fill="#d0d0d0" font-family="{MONO}" font-size="21">Founder @ Black Void  |  Full Stack &amp; Applied AI Engineer</text>
<text x="64" y="282" fill="#6b6b6b" font-family="{MONO}" font-size="13" letter-spacing="5">BRAZIL</text>
</svg>''')

# ---------- about ----------
code = [("const ", "miyazaki", " = {"), ("  role", ": ", '"Founder @ Black Void"'), ("  focus", ": ", '["Full Stack", "Applied AI"]'),
        ("  location", ": ", '"Brazil"'), ("  building", ": ", '"Black Void"'),
        ("  stack", ": ", '["Python", "Rust", "TypeScript",'), ("", "         ", '"Kotlin", "Docker", "PostgreSQL"]'), ("};", "", "")]
body = ""
for i, (a, b, c) in enumerate(code):
    y = 82 + i * 27
    if i == 0:
        body += f'<text x="28" y="{y}" font-size="14"><tspan fill="#6b6b6b">{a}</tspan><tspan fill="#fff">{b}</tspan><tspan fill="#6b6b6b">{c}</tspan></text>'
    elif i == len(code) - 1:
        body += f'<text x="28" y="{y}" font-size="14" fill="#6b6b6b">{a}</text>'
    else:
        body += f'<text x="28" y="{y}" font-size="14" xml:space="preserve"><tspan fill="#fff">{escape(a)}</tspan><tspan fill="#6b6b6b">{b}</tspan><tspan fill="#bdbdbd">{escape(c)}</tspan></text>'
w(f"{A}/about.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="300" viewBox="0 0 900 300" font-family="{MONO}">
<rect x=".5" y=".5" width="899" height="299" rx="12" fill="#0d1117" stroke="#30363d"/>
<rect x=".5" y=".5" width="520" height="299" rx="12" fill="#010409" stroke="#30363d"/>
<circle cx="28" cy="26" r="4" fill="#3d3d3d"/><circle cx="44" cy="26" r="4" fill="#3d3d3d"/><circle cx="60" cy="26" r="4" fill="#3d3d3d"/>
<g transform="translate(0,16)">{body}</g>
<text x="560" y="120" fill="#30363d" font-family="{SANS}" font-size="110" font-weight="800">“</text>
<text x="578" y="150" fill="#fff" font-family="{SANS}" font-size="23" font-weight="600">Ou aumenta o sacrifício,</text>
<text x="578" y="184" fill="#8a8a8a" font-family="{SANS}" font-size="23" font-weight="600">ou diminui o sonho.</text>
<line x1="580" y1="214" x2="640" y2="214" stroke="#fff" stroke-width="2"/>
</svg>''')

# ---------- botões ----------
btns = {"instagram": "INSTAGRAM", "discord": "DISCORD", "portfolio": "PORTFÓLIO",
        "linkedin": "LINKEDIN", "x": "X / TWITTER", "email": "E-MAIL", "github": "GITHUB"}
for k, label in btns.items():
    w(f"{A}/connect/{k}.svg", f'''<svg xmlns="http://www.w3.org/2000/svg" width="170" height="44" viewBox="0 0 170 44" font-family="{MONO}">
<rect x=".5" y=".5" width="169" height="43" rx="8" fill="#0d1117" stroke="#fff"/>
<text x="85" y="27" text-anchor="middle" fill="#fff" font-size="12" font-weight="700" letter-spacing="2.5">{label}</text></svg>''')

# ---------- logos em P&B + stack ----------
order = [("python", "Python"), ("rust", "Rust"), ("typescript", "TypeScript"), ("javascript", "JavaScript"), ("java", "Java"), ("kotlin", "Kotlin"),
         ("html5", "HTML5"), ("css3", "CSS3"), ("shell", "Shell"), ("docker", "Docker"), ("postgresql", "PostgreSQL"), ("makefile", "Makefile")]
src = {os.path.basename(f).lower().split("-")[0].split(".")[0]: f for f in glob.glob(os.environ.get("LOGO_SRC", f"{ROOT}/assets/originals")+"/*.webp")}
tiles = ""
for i, (key, label) in enumerate(order):
    im = Image.open(src[key]).convert("RGBA")
    al = im.split()[3]
    g = ImageOps.grayscale(im)
    px = [p for p, a in zip(g.getdata(), al.getdata()) if a > 200]
    if sum(px) / max(1, len(px)) < 110:      # logos escuros: inverte para aparecer no fundo preto
        g = ImageOps.invert(g)
    g = g.point(lambda v: int(70 + v * 185 / 255))
    out = Image.merge("LA", (g, al)).resize((112, 112), Image.LANCZOS)
    out.save(f"{A}/logos/{key}.png", optimize=True)
    b64 = base64.b64encode(open(f"{A}/logos/{key}.png", "rb").read()).decode()
    x, y = (i % 6) * 150, (i // 6) * 150
    tiles += (f'<g transform="translate({x},{y})"><rect x=".5" y=".5" width="119" height="129" rx="12" fill="#0d1117" stroke="#30363d"/>'
              f'<image x="32" y="22" width="56" height="56" href="data:image/png;base64,{b64}"/>'
              f'<text x="60" y="110" text-anchor="middle" fill="#8a8a8a" font-size="11" letter-spacing="1">{label}</text></g>')
w(f"{A}/stack.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="870" height="280" viewBox="0 0 870 280" font-family="{MONO}">{tiles}</svg>')
