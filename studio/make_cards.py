"""Draws the project cards (img/card-*.png) and one header image per repository (banners/*.png).

    python make_cards.py        needs Google Chrome and Pillow
"""
import base64
import json
import math
import random
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

from pieces import piece

HERE = Path(__file__).parent
CHROME = shutil.which("google-chrome") or shutil.which("chromium") or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INK, PANEL, BONE, MUTED, BRASS, LIGHT, DARK, PAPER = "#0f1f1b", "#16302a", "#f3ead7", "#b4c2b7", "#e0a93f", "#e9dcc0", "#5d8a74", "#efeadf"


def photo(name, fit="cover", at="center", back=INK):
    data = base64.b64encode((HERE / "photos" / name).read_bytes()).decode()
    return f'<div style="position:absolute;inset:0;background:{back} url(data:image/jpeg;base64,{data}) {at}/{fit} no-repeat"></div>'


def drawing(body, back=LIGHT):
    return (f'<svg viewBox="0 0 640 360" preserveAspectRatio="xMidYMid slice" style="position:absolute;inset:0;width:100%;height:100%;background:{back}" '
            f'font-family="Mono" font-size="17">{body}</svg>')


def matching():
    """The invented season in the matcher's repository: every allowed pair, and the ones the solver chose."""
    season = json.loads((HERE / "season.json").read_text())
    left = lambda c: 22 + c * 316 / (season["clubs"] - 1)
    right = lambda p: 22 + p * 316 / (season["profs"] - 1)
    curve = lambda c, p: f'<path d="M104 {left(c):.1f}C270 {left(c):.1f} 370 {right(p):.1f} 536 {right(p):.1f}"/>'
    faint = "".join(curve(c, p) for c, p in season["allowed"])
    chosen = "".join(curve(c, p) for c, p in enumerate(season["chosen"]) if p is not None)
    dots = "".join(f'<rect x="96" y="{left(c) - 2.2:.1f}" width="8" height="4.4" fill="{BONE if p is not None else DARK}"/>' for c, p in enumerate(season["chosen"]))
    dots += "".join(f'<circle cx="540" cy="{right(p):.1f}" r="3" fill="{BRASS}"/>' for p in range(season["profs"]))
    names = f'<text x="82" y="186" text-anchor="end" fill="{BONE}">52</text><text x="82" y="206" text-anchor="end" fill="{MUTED}" font-size="14">clubs</text>' \
            f'<text x="556" y="186" fill="{BONE}">41</text><text x="556" y="206" fill="{MUTED}" font-size="14">faculty</text>'
    return drawing(f'<g fill="none" stroke="{DARK}" stroke-width=".7" opacity=".55">{faint}</g><g fill="none" stroke="{BRASS}" stroke-width="1.900">{chosen}</g>{dots}{names}', INK)


def voice():
    """A phone call as two voices taking turns."""
    rng, out = random.Random(3), []
    for row, (y, color, turns) in enumerate([(120, PANEL, [(0, 13), (30, 44)]), (240, "#b3761b", [(14, 29), (45, 56)])]):
        for i in range(56):
            talking = any(a <= i < b for a, b in turns)
            h = (16 + 70 * abs(math.sin(i * .9)) * rng.uniform(.5, 1)) if talking else 5
            out.append(f'<rect x="{42 + i * 10}" y="{y - h / 2:.1f}" width="6" height="{h:.1f}" rx="3" fill="{color}"/>')
    out.append(f'<text x="42" y="52" fill="{PANEL}">caller</text><text x="42" y="322" fill="#8a5a12">Voxa</text>')
    return drawing("".join(out))


def court():
    """A basketball court from above, seen as lines."""
    return drawing(f'<g fill="none" stroke="{BONE}" stroke-width="4"><rect x="40" y="30" width="560" height="300"/><path d="M320 30v300"/><circle cx="320" cy="180" r="46"/>'
                   f'<path d="M40 130h130v100H40M600 130H470v100h130"/><path d="M170 134a46 46 0 0 1 0 92M470 134a46 46 0 0 0 0 92"/>'
                   f'<path d="M40 56h50a130 130 0 0 1 0 248H40M600 56h-50a130 130 0 0 0 0 248h50"/></g>'
                   f'<circle cx="72" cy="180" r="9" fill="none" stroke="{BRASS}" stroke-width="4"/><circle cx="568" cy="180" r="9" fill="none" stroke="{BRASS}" stroke-width="4"/>', DARK)


# name: piece, title, one line, picture
PROJECTS = {
    "pp1-packet-processor": ("k", "Packet processor chip", "Checks every packet in hardware, then forwards, rewrites or drops it", photo("chip.jpg", fit="contain", back=PAPER)),
    "tuktuk-robot": ("n", "Tuk-tuk", "Follows a lane, reads signs, and recovers when it is pushed off the road", photo("tuktuk.jpg", fit="contain", back=PAPER)),
    "hesburgh-matching": ("q", "Hesburgh Lecture Matching", "Assigns 41 professors to 52 clubs, weighing every choice against all the others", matching()),
    "voxa": ("b", "Voxa", "A live AI tutor over an ordinary phone line", voice()),
    "foundfolio": ("r", "FoundFolio", "Lost and found for university campuses", photo("foundfolio.jpg", back="#fff")),
    "c-from-the-ground-up": ("p", "C from the ground up", "A chess rules engine, fractals and data structures in plain C", photo("c.jpg")),
    "prompt-guardian": ("p", "Prompt Guardian", "Shows how much of your thinking you are handing to an AI", photo("prompt.jpg", at="center top")),
    "ncaa-scoreboard-android": ("p", "NCAA scoreboard", "Basketball scores on Android that survive a lost connection", court()),
    "asteroids": ("p", "Asteroids", "The arcade game, in Python", photo("asteroids.jpg")),
    "tactile-shirt": ("p", "Tactile shirt", "Two pressure-sensing grids and a live heatmap", photo("shirt.jpg", at="center 30%")),
}
CARDS = list(PROJECTS)[:6]


def fonts():
    out = ""
    for family, file, weight in [("Young", "young-serif-latin-400-normal", 400), ("Sans", "ibm-plex-sans-latin-400-normal", 400), ("Mono", "ibm-plex-mono-latin-500-normal", 400)]:
        data = base64.b64encode((HERE / "fonts" / f"{file}.woff2").read_bytes()).decode()
        out += f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{data})}}"
    return out


def tile(kind, size):
    return (f'<div style="width:{size}px;height:{size}px;background:{BRASS};border-radius:6px;flex:none">'
            f'<svg viewBox="0 0 100 100">{piece(kind, INK, INK, 1)}</svg></div>').replace(f'fill="{INK}" stroke="none"', f'fill="{BRASS}" stroke="none"')


def card(name):
    kind, title, line, art = PROJECTS[name]
    return 640, 520, f'''<div style="width:640px;height:520px;background:{PANEL};border-radius:14px;overflow:hidden">
<div style="position:relative;height:350px;overflow:hidden">{art}</div>
<div style="display:flex;gap:20px;padding:24px 26px;align-items:flex-start">{tile(kind, 60)}
<div><div style="font:34px/1.15 Young;color:{BONE}">{title}</div><div style="font:23px/1.35 Sans;color:{MUTED};margin-top:8px">{line}</div></div></div></div>'''


def banner(name):
    kind, title, line, art = PROJECTS[name]
    return 1280, 360, f'''<div style="width:1280px;height:360px;background:{PANEL};border-radius:14px;overflow:hidden;display:flex">
<div style="width:700px;box-sizing:border-box;padding:0 40px 0 56px;display:flex;flex-direction:column;justify-content:center;gap:20px">{tile(kind, 60)}
<div style="font:50px/1.12 Young;color:{BONE}">{title}</div><div style="font:26px/1.35 Sans;color:{MUTED}">{line}</div></div>
<div style="position:relative;flex:1;overflow:hidden">{art.replace("slice", "meet")}</div></div>'''


def shoot(job):
    out, (w, h, body) = job
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(f"<!doctype html><meta charset=utf-8><style>{fonts()}html,body{{margin:0;background:transparent}}</style>{body}")
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={tmp}/chrome", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--default-background-color=00000000", f"--window-size={w},{h}", f"--screenshot={tmp}/shot.png", page.as_uri()], check=True, capture_output=True)
        out.parent.mkdir(exist_ok=True)
        Image.open(f"{tmp}/shot.png").crop((0, 0, 2 * w, 2 * h)).quantize(256, method=Image.Quantize.FASTOCTREE).save(out)
    return out.name


if __name__ == "__main__":
    banners = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "banners"
    jobs = [(HERE.parent / "img" / f"card-{n}.png", card(n)) for n in CARDS] + [(banners / f"{n}.png", banner(n)) for n in PROJECTS]
    with ThreadPoolExecutor(4) as pool:
        print(*pool.map(shoot, jobs), sep="\n")
