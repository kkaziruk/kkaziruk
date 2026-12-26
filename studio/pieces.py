"""Six chess pieces, drawn for this profile in a 100 x 100 box. {f} is the fill, {l} the line."""

BASE = '<path d="M24 90h52v-7q0-4-5-4H29q-5 0-5 4z"/>'

PIECES = {
    "p": BASE + '<path d="M33 79q9-9 10-27h14q1 18 10 27z"/><rect x="37" y="46" width="26" height="7" rx="3.5"/>'
         '<circle cx="50" cy="33" r="14"/>',
    "r": BASE + '<path d="M31 79l4-37h30l4 37z"/><path d="M29 42V17h10v8h6v-8h10v8h6v-8h10v25q0 1-1 1H30q-1 0-1-1z"/>',
    "n": BASE + '<path d="M29 79c0-15 15-19 17-31-5 4-10 4-13 9-3 4-8 5-11 1-3-3-2-6 0-9 5-7 8-15 14-21l1-12 9 7'
         'c19 0 29 15 29 33 0 9-2 16-1 23z"/><circle cx="41" cy="33" r="2.6" fill="{l}" stroke="none"/>',
    "b": BASE + '<path d="M36 79q6-8 7-18h14q1 10 7 18z"/><rect x="36" y="55" width="28" height="7" rx="3.5"/>'
         '<path d="M50 15c11 9 17 19 17 28 0 6-3 10-7 12H40c-4-2-7-6-7-12 0-9 6-19 17-28z"/>'
         '<path d="M52 39l9-11" fill="none"/><circle cx="50" cy="13" r="5"/>',
    "q": BASE + '<path d="M33 79q5-6 5-15h24q0 9 5 15z"/><path d="M35 64L21 30l15 12 3-20 11 18 11-18 3 20 15-12-14 34z"/>'
         '<circle cx="20" cy="27" r="4.5"/><circle cx="38" cy="19" r="4.5"/><circle cx="62" cy="19" r="4.5"/><circle cx="80" cy="27" r="4.5"/>',
    "k": BASE + '<path d="M33 79q5-6 5-15h24q0 9 5 15z"/><path d="M50 40c5-10 27-9 27 6 0 8-7 13-12 18H35c-5-5-12-10-12-18 0-15 22-16 27-6z"/>'
         '<path d="M46.500 32V25H39v-7h7.500v-8h7v8H61v7h-7.500v7z"/>',
}


def piece(kind, fill, line, width=3):
    body = PIECES[kind].replace("{l}", line).replace("{f}", fill)
    return f'<g fill="{fill}" stroke="{line}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round">{body}</g>'
