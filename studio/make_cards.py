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
INK, PANEL, BONE, MUTED, BRASS, DARK, HAIR, STAGE = "#0c0b0a", "#12110f", "#f2ead8", "#a8a08d", "#cdb079", "#3b3427", "#4a4130", "#24211c"


def photo(name, fit="cover", at="center", back=INK):
    data = base64.b64encode((HERE / "photos" / name).read_bytes()).decode()
    return f'<div style="position:absolute;inset:0;background:{back} url(data:image/jpeg;base64,{data}) {at}/{fit} no-repeat"></div>'


def drawing(body, back=INK):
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
    return drawing(f'<g fill="none" stroke="{DARK}" stroke-width=".7" opacity=".55">{faint}</g><g fill="none" stroke="{BRASS}" stroke-width="1.900">{chosen}</g>{dots}{names}')


def voice():
    """A phone call as two voices taking turns."""
    rng, out = random.Random(3), []
    for row, (y, color, turns) in enumerate([(120, BONE, [(0, 13), (30, 44)]), (240, BRASS, [(14, 29), (45, 56)])]):
        for i in range(56):
            talking = any(a <= i < b for a, b in turns)
            h = (16 + 70 * abs(math.sin(i * .9)) * rng.uniform(.5, 1)) if talking else 5
            out.append(f'<rect x="{42 + i * 10}" y="{y - h / 2:.1f}" width="6" height="{h:.1f}" rx="3" fill="{color}"/>')
    out.append(f'<text x="42" y="52" fill="{MUTED}">caller</text><text x="42" y="322" fill="{BRASS}">Voxa</text>')
    return drawing("".join(out))


def court():
    """A basketball court from above, seen as lines."""
    return drawing(f'<g fill="none" stroke="{BRASS}" stroke-width="2.5"><rect x="40" y="30" width="560" height="300"/><path d="M320 30v300"/><circle cx="320" cy="180" r="46"/>'
                   f'<path d="M40 130h130v100H40M600 130H470v100h130"/><path d="M170 134a46 46 0 0 1 0 92M470 134a46 46 0 0 0 0 92"/>'
                   f'<path d="M40 56h50a130 130 0 0 1 0 248H40M600 56h-50a130 130 0 0 0 0 248h50"/></g>'
                   f'<circle cx="72" cy="180" r="9" fill="none" stroke="{BRASS}" stroke-width="4"/><circle cx="568" cy="180" r="9" fill="none" stroke="{BONE}" stroke-width="3"/>')


def findings():
    """The planning board beside my four biggest gaps: my score in gold, the score to expect in grey, hollow if tentative."""
    board = base64.b64encode((HERE / "photos" / "chess.jpg").read_bytes()).decode()
    x = lambda percent: 398 + (percent - 20) * 4.1
    rows = [("Winning, under a minute left", 54.6, 70.6, True), ("Slow play on moves 11 to 25", 34.2, 46.4, True),
            ("Ruy Lopez as Black", 24.5, 45.6, False), ("Closed e4/e5 centres as Black", 29.5, 46.4, False)]
    out = [f'<image href="data:image/jpeg;base64,{board}" x="24" y="30" width="300" height="300"/>']
    for i, (name, mine, expected, strong) in enumerate(rows):
        y = 76 + i * 76
        out.append(f'<text x="348" y="{y - 24}" fill="{BONE}" font-size="18">{name}</text><text x="{x(mine) - 16}" y="{y + 6}" text-anchor="end" fill="{BRASS}" font-size="16">{mine:.0f}%</text>'
                   f'<path d="M{x(mine)} {y}H{x(expected)}" stroke="{BRASS}" stroke-width="2"/><circle cx="{x(expected)}" cy="{y}" r="6" fill="{MUTED}"/>'
                   f'<circle cx="{x(mine)}" cy="{y}" r="8" fill="{BRASS if strong else INK}" stroke="{BRASS}" stroke-width="2.5"/>')
    return drawing(f'<g font-family="Sans">{"".join(out)}</g>')


def lekochess():
    """The planning board beside what the site holds."""
    board = base64.b64encode((HERE / "photos" / "chess.jpg").read_bytes()).decode()
    rows = [("5", "films"), ("6", "lessons"), ("8", "openings to start from"), ("1,158", "title games since 1886")]
    out = [f'<image href="data:image/jpeg;base64,{board}" x="24" y="30" width="300" height="300"/>']
    for i, (number, name) in enumerate(rows):
        y = 70 + i * 76
        out.append(f'<text x="352" y="{y}" fill="{BRASS}" font-family="Young" font-size="32">{number}</text>'
                   f'<text x="352" y="{y + 25}" fill="{BONE}" font-size="18">{name}</text>')
    return drawing(f'<g font-family="Sans">{"".join(out)}</g>')


# name: piece, title, one line, picture
PROJECTS = {
    "packet-processor-chip": ("k", "Packet processor chip", "Checks every packet, then forwards, rewrites or drops it", photo("chip.jpg", fit="contain", back=STAGE)),
    "tuktuk-robot": ("n", "Tuk-tuk", "Follows a lane, reads signs, and tells you what it's doing", photo("tuktuk.jpg", fit="contain", back=STAGE)),
    "tactile-shirt": ("p", "Tactile shirt", "Tells how you're bench pressing", photo("shirt.jpg", at="center bottom")),
    "lekochess": ("p", "Lekochess", "Films, lessons and a board for testing plans", lekochess()),
    "hesburgh-matching": ("q", "Hesburgh Lecture Matching", "Matches professors with alumni clubs", matching()),
    "voxa": ("b", "Voxa", "An AI tutor you can phone", voice()),
    "foundfolio": ("r", "FoundFolio", "Lost and found for university campuses", photo("foundfolio.jpg", back=BONE).replace('<div style="', '<div style="background-blend-mode:multiply;')),
    "c-from-the-ground-up": ("p", "C from the ground up", "A chess game, fractals and more, in C", photo("c.jpg")),
    "chess-improvement-system": ("p", "Chess improvement system", "Finds what costs me points, then trains it", findings()),
    "prompt-guardian": ("p", "Prompt Guardian", "Shows how much of the work you're handing to AI", photo("prompt.jpg", at="center top")),
    "ncaa-scoreboard-android": ("p", "NCAA scoreboard", "Basketball scores that work offline", court()),
    "asteroids": ("p", "Asteroids", "My version of the arcade game", photo("asteroids.jpg")),
}
CARDS = list(PROJECTS)[:8]


def fonts():
    out = ""
    for family, file, weight in [("Young", "young-serif-latin-400-normal", 400), ("Sans", "ibm-plex-sans-latin-400-normal", 400), ("Mono", "ibm-plex-mono-latin-500-normal", 400)]:
        data = base64.b64encode((HERE / "fonts" / f"{file}.woff2").read_bytes()).decode()
        out += f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{data})}}"
    return out


def tile(kind, size):
    """The project's chess piece in gold line, like the knight in the profile picture."""
    return f'<svg viewBox="8 6 84 88" style="width:{size}px;height:{size}px;flex:none">{piece(kind, "none", BRASS, 2.6)}</svg>'


def card(name):
    kind, title, line, art = PROJECTS[name]
    return 640, 520, f'''<div style="width:640px;height:520px;box-sizing:border-box;background:{PANEL};border:1.5px solid {HAIR};border-radius:14px;overflow:hidden">
<div style="position:relative;height:350px;overflow:hidden;border-bottom:1.5px solid {HAIR}">{art}</div>
<div style="display:flex;gap:20px;padding:24px 26px;align-items:flex-start">{tile(kind, 60)}
<div><div style="font:34px/1.15 Young;color:{BONE}">{title}</div><div style="font:23px/1.35 Sans;color:{MUTED};margin-top:8px">{line}</div></div></div></div>'''


def banner(name):
    kind, title, line, art = PROJECTS[name]
    return 1280, 360, f'''<div style="width:1280px;height:360px;box-sizing:border-box;background:{PANEL};border:1.5px solid {HAIR};border-radius:14px;overflow:hidden;display:flex">
<div style="width:700px;box-sizing:border-box;padding:0 40px 0 56px;display:flex;flex-direction:column;justify-content:center;gap:20px">{tile(kind, 60)}
<div style="font:50px/1.12 Young;color:{BONE}">{title}</div><div style="font:26px/1.35 Sans;color:{MUTED}">{line}</div></div>
<div style="position:relative;flex:1;overflow:hidden;border-left:1.5px solid {HAIR}">{art.replace("slice", "meet")}</div></div>'''


def shoot(job):
    out, (w, h, body) = job
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text(f"<!doctype html><meta charset=utf-8><style>{fonts()}html,body{{margin:0;background:transparent}}</style>{body}")
        subprocess.run([CHROME, "--headless", "--no-sandbox", "--disable-gpu", f"--user-data-dir={tmp}/chrome", "--hide-scrollbars", "--force-device-scale-factor=2",
                        "--default-background-color=00000000", f"--window-size={w},{h}", f"--screenshot={tmp}/shot.png", page.as_uri()], check=True, capture_output=True)
        out.parent.mkdir(exist_ok=True)
        Image.open(f"{tmp}/shot.png").crop((0, 0, 2 * w, 2 * h)).save(out)
    return out.name


if __name__ == "__main__":
    banners = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "banners"
    jobs = [(HERE.parent / "img" / f"card-{n}.png", card(n)) for n in CARDS] + [(banners / f"{n}.png", banner(n)) for n in PROJECTS]
    with ThreadPoolExecutor(4) as pool:
        print(*pool.map(shoot, jobs), sep="\n")
