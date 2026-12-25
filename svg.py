"""Draw a scene as one SVG file, animated with CSS only (no script).

GitHub shows it as a normal image in the README, and it keeps moving.
People who ask their system for less motion get a still picture.
"""

import math
import random
from html import escape

from scenes import (
    COLORS, FLIGHT, LIGHTS, LOOP, SCENES, SKY, SPIN, STRANDS, TITLES, TREE, TWIST, TYPED, WIDTH,
)

CHAR, LINE, MARGIN = 11, 25, 30
PAGE = WIDTH * CHAR + 2 * MARGIN

BASE_CSS = """
text{font:600 18px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}
.o{transform-box:fill-box;transform-origin:center}
@keyframes cursor{50%{opacity:0}}
.cursor{animation:cursor .8s step-end infinite}
"""

CHRISTMAS_CSS = f"""
@keyframes fall{{from{{transform:translate(0,-20px)}}to{{transform:translate(var(--d),var(--h))}}}}
.snow{{animation:fall linear infinite}}
@keyframes pass{{0%,9%{{fill:#fff}}16%,100%{{fill:var(--c)}}}}
.w{{animation:pass 5s linear infinite}}
@keyframes around{{0%,100%{{transform:translateX(calc(-1*var(--w)))}}50%{{transform:translateX(var(--w))}}}}
.x{{animation:around {SPIN}s cubic-bezier(.37,0,.63,1) infinite}}
@keyframes depth{{0%,50%,100%{{opacity:.55;transform:scale(.8)}}25%{{opacity:1;transform:scale(1.3)}}75%{{opacity:.12;transform:scale(.5)}}}}
.z{{animation:depth {SPIN}s linear infinite}}
@keyframes pulse{{50%{{transform:scale(1.45) rotate(36deg)}}}}
.star{{animation:pulse 2.4s ease-in-out infinite}}
@keyframes halo{{50%{{opacity:.25;transform:scale(.7)}}}}
.halo{{animation:halo 2.4s ease-in-out infinite}}
.glow{{animation:halo 7s ease-in-out infinite}}
@keyframes across{{from{{transform:translateX(-300px)}}to{{transform:translateX({PAGE + 80}px)}}}}
.across{{animation:across {FLIGHT}s linear infinite}}
@keyframes climb{{0%{{transform:translateY(118px) rotate(-7deg)}}30%{{transform:translateY(84px) rotate(-4deg)}}60%{{transform:translateY(92px) rotate(2deg)}}100%{{transform:translateY(56px) rotate(-9deg)}}}}
.climb{{animation:climb {FLIGHT}s ease-in-out infinite}}
@keyframes leap{{from{{transform:translateY(3px) rotate(4deg)}}to{{transform:translateY(-5px) rotate(-5deg)}}}}
.leap{{animation:leap .42s ease-in-out infinite alternate}}
@keyframes fore{{from{{transform:rotate(52deg)}}to{{transform:rotate(-12deg)}}}}
@keyframes hind{{from{{transform:rotate(-50deg)}}to{{transform:rotate(12deg)}}}}
.fore{{animation:fore .42s ease-in-out infinite alternate}}
.hind{{animation:hind .42s ease-in-out infinite alternate}}
@keyframes wave{{from{{transform:rotate(-14deg)}}to{{transform:rotate(16deg)}}}}
.wave{{animation:wave .6s ease-in-out infinite alternate}}
@keyframes spark{{0%{{opacity:1;transform:translate(0,0)}}100%{{opacity:0;transform:translate(-46px,16px)}}}}
.spark{{animation:spark 1.2s linear infinite}}
"""

HALLOWEEN_CSS = """
@keyframes flicker{0%{opacity:1}7%{opacity:.72}11%{opacity:.95}23%{opacity:.6}27%{opacity:.9}41%{opacity:1}52%{opacity:.7}58%{opacity:.98}74%{opacity:.65}79%{opacity:.9}100%{opacity:1}}
.fire{animation:flicker 1.7s linear infinite}
.aura{animation:flicker 2.9s linear infinite}
@keyframes blink{0%,93%,100%{transform:scaleY(1)}96%{transform:scaleY(.06)}}
.eye{animation:blink 5s linear infinite;transform-box:fill-box;transform-origin:center 70%}
@keyframes glitch{0%,90%,100%{transform:none;fill:var(--c)}91%{transform:translate(4px,-1px);fill:#ff3b3b}93%{transform:translate(-5px,1px);fill:#22d3ee}95%{transform:translate(3px,0) skewX(-18deg);fill:#ff3b3b}97%{transform:translate(-2px,0);fill:#fff}}
.g{animation:glitch linear infinite;transform-box:fill-box;transform-origin:center}
@keyframes fly{0%{transform:translate(var(--a),0)}25%{transform:translate(calc(var(--a)*.5 + var(--b)*.5),-34px)}50%{transform:translate(calc(var(--a)*.1 + var(--b)*.9),26px)}70%,100%{transform:translate(var(--b),-60px)}}
.bat{animation:fly ease-in-out infinite}
@keyframes flap{to{transform:scaleY(-.35)}}
.wing{animation:flap .16s ease-in-out infinite alternate;transform-box:fill-box;transform-origin:center 60%}
"""


def number(value):
    return f"{value:.2f}".rstrip("0").rstrip(".")


def text(column, top, content, color, attributes=""):
    """One word. textLength keeps the columns aligned whatever font is used."""
    fit = f' textLength="{len(content) * CHAR}" lengthAdjust="spacingAndGlyphs"'
    return (
        f'<text x="{MARGIN + column * CHAR}" y="{top + 18}" fill="{COLORS[color][0]}"'
        f'{fit if len(content) > 1 else ""}{attributes}>{escape(content)}</text>'
    )


class Clock:
    """Make CSS that shows an element only between two moments of the loop."""

    def __init__(self):
        self.css = []

    def show(self, start, end=LOOP, last=True):
        name = f"t{len(self.css)}"
        steps = f"0%{{opacity:0}}{number(start / LOOP * 100)}%{{opacity:1}}"
        if end < LOOP:
            steps += f"{number(end / LOOP * 100)}%{{opacity:0}}"
        self.css.append(
            f"@keyframes {name}{{{steps}}}"
            f".{name}{{opacity:{int(last)};animation:{name} {number(LOOP)}s step-end infinite}}"
        )
        return name


def prompt_svg(prompt, top, clock):
    column, command = prompt["column"], prompt["command"]
    out = [text(column, top, "$", "green")]
    for index, char in enumerate(command):
        start = TYPED * (index + 1) / len(command)
        moment = clock.show(start)
        if char != " ":
            out.append(text(column + 2 + index, top, char, "white", f' class="{moment}"'))
    first = prompt["states"][0][0]
    out.append(f'<g class="{clock.show(first)}">{text(column, top + LINE, prompt["header"], "dim")}</g>')
    for index, (start, cells) in enumerate(prompt["states"]):
        last = index == len(prompt["states"]) - 1
        end = LOOP if last else prompt["states"][index + 1][0]
        out.append(f'<g class="{clock.show(start, end, last)}">')
        out += [text(column + offset, top + 2 * LINE, word, color) for offset, word, color in cells]
        out.append("</g>")
    x = MARGIN + (column + 2 + len(command)) * CHAR + 3
    out.append(
        f'<g class="{clock.show(TYPED)}"><rect class="cursor" x="{x}" y="{top + 3}" '
        f'width="10" height="19" fill="{COLORS["dim"][0]}"/></g>'
    )
    return out


def snow(rng, count, height, near):
    out = []
    for _ in range(count):
        radius = rng.uniform(1.8, 3.2) if near else rng.uniform(0.7, 1.6)
        seconds = rng.uniform(6, 10) if near else rng.uniform(11, 20)
        out.append(
            f'<circle class="snow" cx="{rng.randint(0, PAGE)}" r="{number(radius)}" fill="#fff" '
            f'opacity="{".8" if near else ".4"}" style="--d:{rng.randint(-60, 60)}px;'
            f'--h:{height}px;animation-duration:{number(seconds)}s;'
            f'animation-delay:-{number(rng.uniform(0, seconds))}s"/>'
        )
    return out


def gazelle(x, y, coat, delay):
    """A leaping gazelle facing right, with its hips and shoulders at joints."""
    legs = f'fill="none" stroke="{coat}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"'
    beat = f'style="animation-delay:-{delay}s"'
    return (
        f'<g transform="translate({x},{y})"><g class="leap" {beat}>'
        f'<g transform="translate(-11,2)"><path class="hind" {beat} {legs} d="M0,0 L-7,8 L-17,11 M2,1 L-3,11 L-12,17"/></g>'
        f'<g transform="translate(10,2)"><path class="fore" {beat} {legs} d="M0,0 L9,6 L18,5 M-2,1 L6,10 L15,11"/></g>'
        f'<path d="M-16,-2 C-14,-9 2,-7 9,-9 C13,-12 15,-19 18,-23 C20,-26 25,-25 31,-20 C31,-17 26,-17 23,-17 '
        f'C21,-10 19,-1 13,4 C6,8 -8,6 -13,5 C-16,4 -17,1 -16,-2Z" fill="{coat}"/>'
        '<path d="M-10,5 C-4,8 6,8 13,3 C6,4 -4,4 -10,5Z" fill="#fff7ed"/>'
        '<path d="M-11,2 C-3,4 6,4 14,-1" fill="none" stroke="#6b3f1d" stroke-width="1.8"/>'
        f'<path d="M-15,-3 L-21,-7 M19,-23 L13,-25" stroke="{coat}" stroke-width="2.6" stroke-linecap="round"/>'
        '<path d="M20,-24 C14,-29 21,-34 14,-41 M23,-24 C18,-29 25,-34 19,-41" fill="none" '
        'stroke="#8b6b4a" stroke-width="1.8" stroke-linecap="round"/>'
        '<circle cx="24.5" cy="-21.5" r="1.1" fill="#1c1917"/></g></g>'
    )


def sleigh():
    """Santa, his sack and the sleigh, with the middle of the seat at 0,0."""
    return (
        '<circle cx="-22" cy="-17" r="15" fill="#15803d"/><path d="M-27,-31 L-17,-31" stroke="#fbbf24" stroke-width="3"/>'
        '<rect x="-14" y="-23" width="11" height="11" fill="#60a5fa"/><path d="M-8.5,-23 V-12" stroke="#fff" stroke-width="2"/>'
        # Santa: coat, belt, beard, face, hat, waving arm
        '<path d="M-3,2 C-4,-16 2,-22 9,-22 C17,-22 21,-14 20,2Z" fill="#dc2626"/>'
        '<path d="M-3,-5 H20.5" stroke="#1c1917" stroke-width="3"/>'
        '<circle cx="10" cy="-28" r="7.5" fill="#f5c9a6"/>'
        '<path d="M3,-28 C3,-15 16,-14 18,-27 C14,-24 8,-24 3,-28Z" fill="#fff"/>'
        '<circle cx="13" cy="-29.5" r="1.1" fill="#1c1917"/>'
        '<path d="M2,-32 C3,-43 13,-44 17,-33Z" fill="#dc2626"/><path d="M7,-41 C1,-44 -4,-40 -6,-35" '
        'fill="none" stroke="#dc2626" stroke-width="5" stroke-linecap="round"/>'
        '<circle cx="-7" cy="-33" r="3.2" fill="#fff"/><path d="M2,-32.500 H18" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'
        '<g transform="translate(15,-15)"><g class="wave"><path d="M0,0 L10,-9" stroke="#dc2626" stroke-width="6" '
        'stroke-linecap="round"/><circle cx="13" cy="-12" r="3.5" fill="#fff"/></g></g>'
        # Sleigh and runner
        '<path d="M-42,-22 C-40,-8 -34,-4 -24,-4 H14 C24,-4 30,-8 36,-14 C38,4 30,14 18,14 H-22 C-38,14 -44,0 -42,-22Z" '
        'fill="#b91c1c" stroke="#fbbf24" stroke-width="2"/>'
        '<path d="M-20,14 V22 M14,14 V22 M-40,22 H26 C38,22 43,14 38,7" fill="none" stroke="#fbbf24" '
        'stroke-width="2.6" stroke-linecap="round"/>'
    )


def santa(rng):
    moon_x, moon_y = PAGE - 150, 92
    out = [
        '<defs><radialGradient id="moonlight"><stop stop-color="#fef3c7" stop-opacity=".5"/>'
        '<stop offset="1" stop-color="#fef3c7" stop-opacity="0"/></radialGradient></defs>',
        f'<g transform="translate({moon_x},{moon_y})"><circle class="glow o" r="104" fill="url(#moonlight)"/>'
        '<circle r="54" fill="#fef3c7"/><g fill="#e7d9a8"><circle cx="-20" cy="-16" r="11"/>'
        '<circle cx="17" cy="-27" r="6"/><circle cx="22" cy="12" r="14"/><circle cx="-14" cy="24" r="8"/>'
        '<circle cx="-36" cy="7" r="5"/></g></g>',
        '<g class="across"><g class="climb">',
    ]
    for _ in range(14):
        out.append(
            f'<circle class="spark" cx="{rng.randint(-60, -34)}" cy="{rng.randint(0, 28)}" '
            f'r="{number(rng.uniform(1, 2.4))}" fill="{rng.choice(["#fde047", "#fff", "#fbbf24"])}" '
            f'style="animation-delay:-{number(rng.uniform(0, 1.2))}s"/>'
        )
    # Harness first, then the far pair of gazelles, then the near pair.
    out.append(
        '<path d="M34,2 C60,10 70,-2 84,-2 S140,4 150,-2 S200,2 214,-2 M24,-20 C60,-16 130,-12 206,-10" '
        'fill="none" stroke="#fbbf24" stroke-width="1.6"/>'
    )
    out += [gazelle(106, -10, "#a9743f", 0.2), gazelle(180, -10, "#a9743f", 0.35)]
    out += [gazelle(90, 2, "#d9a066", 0), gazelle(164, 2, "#d9a066", 0.12), gazelle(238, 0, "#d9a066", 0.28)]
    return out + [sleigh(), "</g></g>"]


def christmas_svg(rows, height):
    rng, middle = random.Random(12), PAGE / 2
    star_x, star_y = MARGIN + (rows[SKY][0][0] + 0.5) * CHAR, MARGIN + SKY * LINE + 12
    out = [
        '<defs><radialGradient id="halo"><stop stop-color="#fde047" stop-opacity=".75"/>'
        '<stop offset="1" stop-color="#fde047" stop-opacity="0"/></radialGradient></defs>',
        *snow(rng, 45, height + 40, near=False),
        *santa(rng),
        f'<circle class="halo o" cx="{star_x}" cy="{star_y}" r="34" fill="url(#halo)"/>',
    ]
    points = " ".join(
        f"{number(star_x + r * math.sin(i * math.pi / 5))},{number(star_y - r * math.cos(i * math.pi / 5))}"
        for i, r in enumerate([12, 5] * 5)
    )
    out.append(f'<polygon class="star o" points="{points}" fill="#fde047"/>')
    for index, row in enumerate(rows[SKY + 1:], SKY + 1):
        top = MARGIN + index * LINE
        for column, word, color in row:
            if color == "orange":
                out.append(text(column, top, word, color))
                continue
            style = f' class="w" style="--c:{COLORS[color][0]};animation-delay:{number(index * 0.16 - 5)}s"'
            out.append(text(column, top, word, color, style))
    for index, command in enumerate(TREE, SKY):
        reach = len(command) * CHAR / 2 + 20
        y = MARGIN + (index + 1) * LINE + LINE - 1  # between two rows, to keep words readable
        for strand in range(STRANDS):
            turn = (strand / STRANDS + index * TWIST / (2 * math.pi)) % 1
            delay = number(-turn * SPIN)
            color = COLORS[LIGHTS[(strand + index) % 3]][0]
            out.append(
                f'<g class="x" style="--w:{number(reach)}px;animation-delay:{delay}s">'
                f'<g class="z o" style="animation-delay:{delay}s">'
                f'<circle cx="{number(middle)}" cy="{y}" r="8" fill="{color}" opacity=".25"/>'
                f'<circle cx="{number(middle)}" cy="{y}" r="4.2" fill="{color}"/></g></g>'
            )
    return out + snow(rng, 22, height + 40, near=True)


BAT = (
    "M0,-4 C2,-9 4,-9 5,-5 C10,-14 20,-15 30,-9 C24,-7 22,-3 22,2 C17,-2 12,-1 9,4 "
    "C6,1 3,2 0,7 C-3,2 -6,1 -9,4 C-12,-1 -17,-2 -22,2 C-22,-3 -24,-7 -30,-9 "
    "C-20,-15 -10,-14 -5,-5 C-4,-9 -2,-9 0,-4Z"
)


def halloween_svg(rows, height):
    rng = random.Random(5)
    middle, center = PAGE / 2, MARGIN + 12 * LINE
    out = [
        '<defs><radialGradient id="aura"><stop stop-color="#f97316" stop-opacity=".42"/>'
        '<stop offset="1" stop-color="#f97316" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="fire" gradientUnits="userSpaceOnUse" cx="{number(middle)}" '
        f'cy="{center + 90}" r="290"><stop stop-color="#fff7c2"/><stop offset=".4" '
        'stop-color="#fde047"/><stop offset="1" stop-color="#f97316"/></radialGradient></defs>',
        f'<ellipse class="aura" cx="{number(middle)}" cy="{center}" rx="372" ry="300" fill="url(#aura)"/>',
    ]
    carved = {"left": [], "right": [], "other": []}
    for index, row in enumerate(rows):
        top = MARGIN + index * LINE
        for column, word, color in row:
            if color in ("eye", "nose", "mouth"):
                side = "other" if color != "eye" else "left" if column < WIDTH / 2 else "right"
                # One pixel taller than the line, so carved rows join up.
                carved[side].append(
                    f'<rect x="{MARGIN + column * CHAR}" y="{top}" width="{len(word) * CHAR}" '
                    f'height="{LINE + 1}"/>'
                )
            elif index > 1 and rng.random() < 0.4:
                seconds = rng.uniform(4, 9)
                style = (
                    f' class="g" style="--c:{COLORS[color][0]};animation-duration:{number(seconds)}s;'
                    f'animation-delay:-{number(rng.uniform(0, seconds))}s"'
                )
                out.append(text(column, top, word, color, style))
            else:
                out.append(text(column, top, word, color))
    out.append('<g class="fire" fill="url(#fire)">')
    out += [f'<g class="eye">{"".join(carved[side])}</g>' for side in ("left", "right")]
    out += carved["other"] + ["</g>"]
    bats = [(70, 9, 0, 1, 1.0), (150, 12, 5, -1, 0.7), (330, 14, 9, 1, 0.8), (500, 11, 2, -1, 0.9)]
    for y, seconds, delay, direction, scale in bats:
        start, end = (-60, PAGE + 60) if direction > 0 else (PAGE + 60, -60)
        out.append(
            f'<g class="bat" style="--a:{start}px;--b:{end}px;animation-duration:{seconds}s;'
            f'animation-delay:-{delay}s"><g transform="translate(0,{y}) scale({scale})">'
            f'<path class="wing" d="{BAT}" fill="#a371f7"/></g></g>'
        )
    return out


DRAW = {"christmas": (christmas_svg, CHRISTMAS_CSS), "halloween": (halloween_svg, HALLOWEEN_CSS)}


def to_svg(name):
    rows, prompt = SCENES[name]()
    height = (len(rows) + 4) * LINE + 2 * MARGIN
    draw, css = DRAW[name]
    clock = Clock()
    body = draw(rows, height) + prompt_svg(prompt, MARGIN + (len(rows) + 1) * LINE, clock)
    # Bats and snow start outside the picture, so clip everything to the frame.
    return "\n".join([
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {PAGE} {height}" role="img">',
        f"<title>{escape(TITLES[name])}</title>",
        f"<style>{BASE_CSS}{css}{''.join(clock.css)}",
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.snow,.bat,.across{display:none}}</style>",
        f'<clipPath id="frame"><rect width="{PAGE}" height="{height}" rx="16"/></clipPath>',
        '<g clip-path="url(#frame)">',
        f'<rect width="{PAGE}" height="{height}" fill="#0d1117"/>',
        *body,
        "</g></svg>",
    ]) + "\n"
