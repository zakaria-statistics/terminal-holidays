"""Draw a scene as one SVG file, animated with CSS only (no script).

GitHub shows it as a normal image in the README, and it keeps moving.
People who ask their system for less motion get a still picture.
"""

import math
import random
from html import escape

from scenes import (
    COLORS, LIGHTS, LOOP, SCENES, SPIN, STRANDS, TITLES, TREE, TWIST, TYPED, WIDTH,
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


def christmas_svg(rows, height):
    rng, middle = random.Random(12), PAGE / 2
    star_x, star_y = MARGIN + (rows[0][0][0] + 0.5) * CHAR, MARGIN + 12
    out = [
        '<defs><radialGradient id="halo"><stop stop-color="#fde047" stop-opacity=".75"/>'
        '<stop offset="1" stop-color="#fde047" stop-opacity="0"/></radialGradient></defs>',
        *snow(rng, 45, height + 40, near=False),
        f'<circle class="halo o" cx="{star_x}" cy="{star_y}" r="34" fill="url(#halo)"/>',
    ]
    points = " ".join(
        f"{number(star_x + r * math.sin(i * math.pi / 5))},{number(star_y - r * math.cos(i * math.pi / 5))}"
        for i, r in enumerate([12, 5] * 5)
    )
    out.append(f'<polygon class="star o" points="{points}" fill="#fde047"/>')
    for index, row in enumerate(rows[1:], 1):
        top = MARGIN + index * LINE
        for column, word, color in row:
            if color == "orange":
                out.append(text(column, top, word, color))
                continue
            style = f' class="w" style="--c:{COLORS[color][0]};animation-delay:{number(index * 0.16 - 5)}s"'
            out.append(text(column, top, word, color, style))
    for index, command in enumerate(TREE):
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
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.snow,.bat{display:none}}</style>",
        f'<clipPath id="frame"><rect width="{PAGE}" height="{height}" rx="16"/></clipPath>',
        '<g clip-path="url(#frame)">',
        f'<rect width="{PAGE}" height="{height}" fill="#0d1117"/>',
        *body,
        "</g></svg>",
    ]) + "\n"
