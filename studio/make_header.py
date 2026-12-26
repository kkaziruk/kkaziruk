"""Draws img/header.svg: my name, and a chess game that plays itself.

    pip install chess fonttools brotli
    python make_header.py

The game is Morphy's "Opera Game" (Paris, 1858). Change GAME to use another one.
Letters are saved as shapes, so the picture looks the same on every computer.
The board stands still at the final position for anyone who asks their system for less motion.
"""
from pathlib import Path

import chess
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from pieces import piece

HERE = Path(__file__).parent
FONTS = HERE / "fonts"
GAME = ("e4 e5 Nf3 d6 d4 Bg4 dxe5 Bxf3 Qxf3 dxe5 Bc4 Nf6 Qb3 Qe7 Nc3 c6 Bg5 b5 Nxb5 cxb5 Bxb5+ Nbd7 "
        "O-O-O Rd8 Rxd7 Rxd7 Rd1 Qe6 Bxd7+ Nxd7 Qb8+ Nxb8 Rd8#").split()

W, H = 1200, 460
SQ, BX, BY = 47, 770, 42                     # square size and the board's corner
INK, PANEL, BONE, MUTED, BRASS = "#0f1f1b", "#16302a", "#f3ead7", "#a9b8ac", "#e0a93f"
LIGHT, DARK = "#e9dcc0", "#5d8a74"
STEP, SLIDE, START, HOLD = 1.0, 0.32, 1.2, 5.0   # seconds


class Type:
    def __init__(self, file):
        font = TTFont(FONTS / file)
        self.glyphs, self.cmap = font.getGlyphSet(), font.getBestCmap()
        self.units = font["head"].unitsPerEm

    def draw(self, text, x, y, size, fill, extra=""):
        k, at, out = size / self.units, 0, []
        for ch in text:
            name = self.cmap[ord(ch)]
            pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.0f}")
            self.glyphs[name].draw(pen)
            if pen.getCommands():
                out.append(f'<path transform="translate({at:.0f})" d="{pen.getCommands()}"/>')
            at += self.glyphs[name].width
        return f'<g fill="{fill}" {extra}><g transform="translate({x} {y}) scale({k:.5f} -{k:.5f})">{"".join(out)}</g></g>'


def corner(square):
    return BX + chess.square_file(square) * SQ, BY + (7 - chess.square_rank(square)) * SQ


def play():
    """Follow every piece: where it stands after each move, and when it is taken."""
    board = chess.Board()
    men = [{"kind": p.symbol(), "path": [(0.0, s)], "taken": None} for s, p in board.piece_map().items()]
    on = {m["path"][0][1]: m for m in men}
    shown = []
    for i, san in enumerate(GAME):
        t = START + i * STEP
        move = board.parse_san(san)
        target = move.to_square
        if board.is_en_passant(move):
            target += -8 if board.turn else 8
        if target in on:
            on.pop(target)["taken"] = t + SLIDE
        hops = [(move.from_square, move.to_square)]
        if board.is_castling(move):
            rank = chess.square_rank(move.from_square) * 8
            hops.append((rank + 7, rank + 5) if board.is_kingside_castling(move) else (rank, rank + 3))
        for a, b in hops:
            man = on.pop(a)
            man["path"].append((t, b))
            on[b] = man
        shown.append((t, f"{i // 2 + 1}{'.' if board.turn else '...'} {san}", move))
        board.push(move)
    assert board.is_checkmate()
    return men, shown


def main():
    serif, sans, mono = Type("young-serif-latin-400-normal.woff2"), Type("ibm-plex-sans-latin-400-normal.woff2"), Type("ibm-plex-mono-latin-500-normal.woff2")
    men, shown = play()
    total = START + len(GAME) * STEP + HOLD
    pct = lambda t: f"{100 * t / total:.2f}%"
    css, body = [], []

    for s in chess.SQUARES:
        if (chess.square_file(s) + chess.square_rank(s)) % 2 == 0:
            x, y = corner(s)
            body.append(f'<rect x="{x}" y="{y}" width="{SQ}" height="{SQ}" fill="{DARK}"/>')

    # the square each move lands on
    marks = []
    for i, (t, _, move) in enumerate(shown):
        x, y = corner(move.to_square)
        last = i == len(shown) - 1
        end = total if last else t + STEP
        css.append(f"@keyframes h{i}{{0%,{pct(t)}{{opacity:0}}{pct(t + .05)},{pct(end - .02)}{{opacity:.75}}{pct(end) if not last else '100%'}"
                   f"{{opacity:{'.75' if last else 0}}}100%{{opacity:{'.75' if last else 0}}}}}")
        marks.append(f'<rect class="a" style="animation-name:h{i}" x="{x}" y="{y}" width="{SQ}" height="{SQ}" fill="{BRASS}" opacity="{.75 if last else 0}"/>')
    body += marks

    # pieces that never leave their square go first, so moving pieces pass over them
    for n, m in enumerate(sorted(men, key=lambda m: len(m["path"]))):
        fill, line = (BONE, INK) if m["kind"].isupper() else ("#1b2b27", BONE)
        frames, (x, y) = [], corner(m["path"][0][1])
        frames.append(f"0%{{transform:translate({x}px,{y}px);opacity:1}}")
        for t, s in m["path"][1:]:
            frames.append(f"{pct(t)}{{transform:translate({x}px,{y}px)}}")
            x, y = corner(s)
            frames.append(f"{pct(t + SLIDE)}{{transform:translate({x}px,{y}px)}}")
        if m["taken"]:
            frames.append(f"{pct(m['taken'] - .12)}{{opacity:1}}{pct(m['taken'])}{{opacity:0}}")
        frames.append(f"100%{{transform:translate({x}px,{y}px);opacity:{0 if m['taken'] else 1}}}")
        moves = len(m["path"]) > 1 or m["taken"]
        if moves:
            css.append(f"@keyframes m{n}{{{''.join(frames)}}}")
        body.append(f'<g {f"""class="a" style="animation-name:m{n}" """ if moves else ""}transform="translate({x} {y})" opacity="{0 if m["taken"] else 1}">'
                    f'<g transform="translate(2.500 1.500) scale(.42)">{piece(m["kind"].lower(), fill, line, 3.4)}</g></g>')

    # the move being played, in chess notation
    for i, (t, text, _) in enumerate(shown):
        last = i == len(shown) - 1
        end = total if last else t + STEP
        css.append(f"@keyframes n{i}{{0%,{pct(t)}{{opacity:0}}{pct(t + .01)},{pct(end - .01)}{{opacity:1}}{pct(end)},100%{{opacity:{1 if last else 0}}}}}")
        body.append(mono.draw(text, 64, 398, 30, BRASS, f'class="a" style="animation-name:n{i}" opacity="{1 if last else 0}"'))

    text = [
        serif.draw("Kaza-Zack", 60, 138, 92, BONE), serif.draw("Kazirukanyo", 60, 230, 92, BONE),
        sans.draw("I build things that have to work outside the editor:", 64, 288, 23, MUTED),
        sans.draw("a chip, a robot, a tutor you can phone.", 64, 320, 23, MUTED),
        sans.draw("Morphy, Paris 1858", 290, 396, 17, MUTED),
    ]
    alt = ("Kaza-Zack Kazirukanyo. I build things that have to work outside the editor: a chip, a robot, a tutor you can phone. "
           "Beside the name, a chessboard replays Morphy's Opera Game from Paris, 1858.")
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{alt}"><style>'
           f'.a{{animation-duration:{total}s;animation-iteration-count:infinite;animation-timing-function:ease-in-out}}'
           f'@media (prefers-reduced-motion:reduce){{.a{{animation:none}}}}{"".join(css)}</style>'
           f'<rect width="{W}" height="{H}" rx="18" fill="{PANEL}"/>'
           f'<rect x="{BX - 10}" y="{BY - 10}" width="{8 * SQ + 20}" height="{8 * SQ + 20}" rx="8" fill="{INK}"/>'
           f'<rect x="{BX}" y="{BY}" width="{8 * SQ}" height="{8 * SQ}" fill="{LIGHT}"/>'
           f'{"".join(body)}<path d="M64 352h120" stroke="{BRASS}" stroke-width="3"/>{"".join(text)}</svg>')
    out = HERE.parent / "img" / "header.svg"
    out.write_text(svg)
    print(out, len(svg) // 1024, "KB,", total, "seconds")


if __name__ == "__main__":
    main()
