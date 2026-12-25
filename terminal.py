"""Draw a scene in the terminal, as text for any moment t in seconds."""

import math
import os
import random
import sys
import time

from scenes import (
    COLORS, FLIGHT, LIGHTS, LOOP, SCENES, SKY, SPIN, STRANDS, TREE, TWIST, TYPED, WIDTH,
)

DIM_LIGHT = {"red": 88, "gold": 94, "blue": 24}
FLAME = [(214, "▒"), (220, "▓"), (227, "█"), (220, "▓"), (208, "▒")]
BATS = [  # start row, seconds to cross, delay, direction
    (1, 7.0, 0.0, 1), (4, 9.0, 3.5, -1), (0, 11.0, 6.0, 1),
]

MOON = ["  ▄███▄  ", " ███████ ", " ███████ ", "  ▀███▀  "]
SLEIGH = [  # row, column, text, color code
    (0, 3, "▲", 196), (1, 1, "▆", 220), (1, 3, "☻", 231),
    (2, 0, "▙███▄▄", 160), (3, 0, "╰─────╯", 220),
]
GALLOP = ["/\\ /\\", "\\\\ //"]


def put(grid, row, column, text, code):
    if 0 <= row < len(grid):
        for offset, char in enumerate(text):
            if 0 <= column + offset < WIDTH:
                grid[row][column + offset] = (char, code)


def draw_prompt(grid, top, prompt, t):
    t, column = t % LOOP, prompt["column"]
    typed = int(len(prompt["command"]) * min(t / TYPED, 1))
    put(grid, top, column, "$", COLORS["green"][1])
    put(grid, top, column + 2, prompt["command"][:typed], COLORS["white"][1])
    if t % 0.8 < 0.4:
        put(grid, top, column + 2 + typed, "█", COLORS["dim"][1])
    current = [cells for start, cells in prompt["states"] if t >= start]
    if current:
        put(grid, top + 1, column, prompt["header"], COLORS["dim"][1])
        for offset, text, color in current[-1]:
            put(grid, top + 2, column + offset, text, COLORS[color][1])


def draw_santa(grid, t):
    """The sleigh and three gazelles cross the sky from left to right."""
    progress = (t % FLIGHT) / FLIGHT
    column, row = int(progress * (WIDTH + 34)) - 32, 1 if progress < 0.45 else 0
    for down, right, text, code in SLEIGH:
        put(grid, row + down, column + right, text, code)
    for index in range(3):
        x = column + 9 + index * 8
        put(grid, row + 2, x - 2, "──", 220)  # harness
        put(grid, row + 1, x + 4, "Y'", 180)  # horns and head
        put(grid, row + 2, x, "▄▄▄▟", 180)
        put(grid, row + 3, x, GALLOP[int(t * 6 + index) % 2], 180)


def draw_christmas(grid, rows, t):
    rng = random.Random(7)
    for _ in range(46):  # snow: every flake has its own column, speed and drift
        x, speed = rng.random() * WIDTH, rng.uniform(1.5, 5)
        phase, height = rng.random() * 100, len(rows)
        y = (phase + t * speed) % height
        x += math.sin(t * 0.8 + phase) * 1.5
        near = speed > 3.2
        put(grid, int(y), int(x), "*" if near else "·", 255 if near else 244)

    for number, line in enumerate(MOON):
        for offset, char in enumerate(line):
            if char != " ":
                put(grid, number, 49 + offset, char, 230)
    draw_santa(grid, t)

    for number, row in enumerate(rows):
        # A bright wave runs down the tree, like a pipeline going green.
        lit = abs((t * 7) % (len(rows) + 12) - number) < 1.2
        for column, text, color in row:
            put(grid, number, column, text, 231 if lit else COLORS[color][1])

    pulse = math.sin(t * 4) > 0
    put(grid, SKY, rows[SKY][0][0], "★" if pulse else "✦", 231 if pulse else 220)

    for number, command in enumerate(TREE, SKY):
        reach = len(command) / 2 + 2
        for strand in range(STRANDS):
            angle = 2 * math.pi * (t / SPIN + strand / STRANDS) + number * TWIST
            column = int(round(WIDTH / 2 - 0.5 + reach * math.sin(angle)))
            color, front = LIGHTS[(strand + number) % 3], math.cos(angle) > 0
            # Lights at the back only show where there is no word.
            if front:
                put(grid, number + 1, column, "●", COLORS[color][1])
            elif grid[number + 1][column][0] in " ·*":
                put(grid, number + 1, column, "•", DIM_LIGHT[color])


def draw_halloween(grid, rows, t):
    rng = random.Random(int(t * 10))  # a new flicker ten times per second
    blink = t % 5 > 4.75
    for number, row in enumerate(rows):
        for column, text, color in row:
            if color in ("eye", "nose", "mouth"):
                if color == "eye" and blink:
                    if number == 8:
                        put(grid, number, column, "─" * len(text), 220)
                    continue
                for offset in range(len(text)):
                    level = math.sin(t * 9 + offset * 0.5 + number) + rng.uniform(-1, 1)
                    code, char = FLAME[min(4, max(0, int(level + 2)))]
                    put(grid, number, column + offset, char, code)
            elif rng.random() < 0.02:  # a word glitches
                glitch = "".join(rng.choice("#%&?!01") if rng.random() < 0.4 else c for c in text)
                put(grid, number, column, glitch, 196)
            else:
                put(grid, number, column, text, COLORS[color][1])
    for start, duration, delay, direction in BATS:
        progress = ((t + delay) % duration) / duration
        if direction < 0:
            progress = 1 - progress
        column = int(progress * (WIDTH + 12)) - 6
        row = start + int(round(1.5 + 1.5 * math.sin(progress * 9 + delay)))
        put(grid, row, column, "/\\oo/\\" if (t * 5 + delay) % 2 < 1 else "~-oo-~", 141)


DRAW = {"christmas": draw_christmas, "halloween": draw_halloween}


def frame(name, t, scene=None):
    """Return the scene at time t as rows of (character, ANSI code)."""
    rows, prompt = scene or SCENES[name]()
    grid = [[(" ", None)] * WIDTH for _ in range(len(rows) + 4)]
    DRAW[name](grid, rows, t)
    draw_prompt(grid, len(rows) + 1, prompt, t)
    return grid


def to_text(grid, color=True):
    lines = []
    for row in grid:
        line, current = "", None
        for char, code in row:
            if color and code != current and char != " ":
                line += f"\033[38;5;{code}m"
                current = code
            line += char
        lines.append((line if color else line.rstrip()) + ("\033[0m" if color else ""))
    return "\n".join(lines)


def play(name, seconds=None):
    """Animate until Ctrl+C, or for a number of seconds."""
    if os.name == "nt":
        os.system("")  # turns on ANSI colors in the Windows console
    scene, start = SCENES[name](), time.monotonic()
    sys.stdout.write("\033[?1049h\033[?25l")  # separate screen, hidden cursor
    try:
        while seconds is None or time.monotonic() - start < seconds:
            text = to_text(frame(name, time.monotonic() - start, scene))
            sys.stdout.write("\033[H" + text)
            sys.stdout.flush()
            time.sleep(1 / 15)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\033[?1049l")  # give the terminal back
        sys.stdout.flush()
