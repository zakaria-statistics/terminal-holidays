#!/usr/bin/env python3
"""Holiday scenes made of DevOps words, for the terminal and as animated SVG.

    python3 festive.py christmas            print the tree
    python3 festive.py halloween --animate  animate until Ctrl+C
    python3 festive.py all --svg images     write images/<scene>.svg

A scene is a list of rows. A row is a list of (column, text, style) cells.
Both renderers read the same rows, so the terminal and the SVG always match.
Only the Python standard library is used.
"""

import argparse
import random
import sys
import time
from html import escape
from pathlib import Path

WIDTH = 64

# style: (hex color for SVG, ANSI 256-color code, blinks)
STYLES = {
    "white": ("#e6edf3", 255, False),
    "dim": ("#7d8590", 245, False),
    "green": ("#4ade80", 77, False),
    "red": ("#f87171", 203, False),
    "gold": ("#fbbf24", 220, False),
    "orange": ("#fb923c", 208, False),
    "purple": ("#c084fc", 141, False),
    "star": ("#fde047", 227, True),
    "light1": ("#f87171", 203, True),
    "light2": ("#60a5fa", 75, True),
    "light3": ("#fbbf24", 220, True),
    "glow": ("#fde047", 227, True),
}

# Each command is a little longer than the one above it: from commit to deploy.
TREE = [
    "git",
    "commit",
    "git push",
    "make build",
    "docker build",
    "terraform plan",
    "ansible-playbook",
    "trivy image app:v1",
    "kubectl apply -f k8s",
    "helm upgrade --install",
    "argocd app sync presents",
    "kubectl rollout status elf",
    "kubectl logs -f deploy/santa",
    "kubectl get pods -n north-pole",
]

SCARY = [
    "CrashLoopBackOff", "ImagePullBackOff", "OOMKilled", "Evicted", "NotReady",
    "exit 137", "SIGKILL", "segfault", "kernel panic", "core dumped",
    "zombie", "orphan", "daemon", "kill -9", "rm -rf /", "chmod 777",
    "NXDOMAIN", "ETIMEDOUT", "ECONNREFUSED", "expired cert", "disk full",
    "merge conflict", "force push", "state lock", "drift", "rollback",
    "Friday deploy", "it's DNS", ":latest", "root", "500", "502", "503",
    "504", "403", "404", "lag", "OOM", "NaN", "null", "EOF", "?!",
]


def centered(text):
    return (WIDTH - len(text)) // 2


def colored_words(column, text, colors, offset=0):
    """Split text into one cell per word, cycling through colors."""
    cells = []
    for index, word in enumerate(text.split(" ")):
        cells.append((column, word, colors[(index + offset) % len(colors)]))
        column += len(word) + 1
    return cells


def christmas():
    rows = [[(WIDTH // 2 - 1, "★", "star")]]
    lights = ["light1", "light2", "light3"]
    for number, command in enumerate(TREE):
        column = centered(command)
        row = colored_words(column, command, ["green", "white", "gold", "red"], number)
        row.insert(0, (column - 2, "●", lights[number % 3]))
        row.append((column + len(command) + 1, "●", lights[(number + 1) % 3]))
        rows.append(row)
    rows += [[(centered("|||||"), "|||||", "orange")]] * 2
    rows.append([])
    column = 16
    rows.append([(column, "$", "green"), (column + 2, "kubectl get gifts", "white")])
    rows.append([(column, "NAME       READY   STATUS", "dim")])
    rows.append([(column, "presents   25/25", "white"), (column + 19, "Delivered", "green")])
    return rows


def pumpkin_mask():
    """Return rows of characters: '#' is skin, 'o' is a carved hole."""
    width, height = 57, 19
    middle_x, middle_y = width // 2, height // 2
    mask = []
    for y in range(height):
        line = ""
        for x in range(width):
            dx, dy = x - middle_x, y - middle_y
            inside = abs(dx / (middle_x + 0.5)) ** 2.4 + abs(dy / (middle_y + 0.5)) ** 2.4 <= 1
            eye = 4 <= y <= 7 and abs(abs(dx) - 12) <= (y - 3) * 1.25
            nose = 9 <= y <= 10 and abs(dx) <= (y - 8) * 1.5
            smile = 12 - (dx / 13) ** 2 * 1.6
            tooth = (y < smile + 1 and abs(abs(dx) - 7) <= 2) or (y > smile + 2 and abs(dx) <= 4)
            mouth = abs(dx) <= 19 and smile <= y <= smile + 3 and not tooth
            line += "o" if inside and (eye or nose or mouth) else "#" if inside else " "
        mask.append(line)
    return mask


def fill(length, rng, recent):
    """Choose words that fill a gap of the given length, with one space between.

    Words used recently are avoided, so the same error is not repeated nearby.
    """
    best, best_score = [], None
    for _ in range(400):
        words, used = [], 0
        while True:
            room = length - used - (1 if words else 0)
            options = [w for w in SCARY if len(w) <= room and w not in words]
            if not options:
                break
            word = rng.choice(options)
            used += len(word) + (1 if words else 0)
            words.append(word)
        score = (length - used) * 3 + sum(2 for w in words if w in recent)
        if best_score is None or score < best_score:
            best, best_score = words, score
        if best_score == 0:
            break
    return best


def halloween():
    rng = random.Random(31)  # fixed seed: the picture is the same every time
    recent, colors, count = [], ["orange", "white", "purple", "orange", "red"], 0
    rows = [[(33, "_/", "green")], [(30, "|||", "green")]]
    left = 3
    for line in pumpkin_mask():
        row, x = [], 0
        while x < len(line):
            end = x
            while end < len(line) and line[end] == line[x]:
                end += 1
            length = end - x
            if line[x] == "o":
                row.append((left + x, "▒" * length, "glow"))
            elif line[x] == "#":
                # Keep one empty column next to a carved hole.
                start = x + (1 if x and line[x - 1] == "o" else 0)
                stop = end - (1 if end < len(line) and line[end] == "o" else 0)
                words = fill(stop - start, rng, recent)
                spare = stop - start - sum(map(len, words)) - max(len(words) - 1, 0)
                column = left + start + spare // 2
                for word in words:
                    row.append((column, word, colors[count % len(colors)]))
                    column += len(word) + 1
                    count += 1
                recent = (recent + words)[-12:]
            x = end
        rows.append(row)
    rows.append([])
    column = 9
    rows.append([(column, "$", "green"), (column + 2, "kubectl get pods -n graveyard", "white")])
    rows.append([(column, "NAME      READY   STATUS             RESTARTS", "dim")])
    rows.append([
        (column, "pumpkin   0/1", "white"),
        (column + 18, "CrashLoopBackOff", "red"),
        (column + 37, "666", "orange"),
    ])
    return rows


SCENES = {"christmas": christmas, "halloween": halloween}
TITLES = {
    "christmas": "Christmas tree made of DevOps commands",
    "halloween": "Halloween pumpkin made of error messages",
}


def to_text(rows, color=True, frame=None):
    """Render rows for a terminal. With a frame number, some lights are dimmed."""
    lines = []
    for number, row in enumerate(rows):
        line, position = "", 0
        for column, text, style in row:
            line += " " * (column - position)
            position = column + len(text)
            _, code, blinks = STYLES[style]
            if not color:
                line += text
                continue
            if frame is not None and blinks and (number + column + frame) % 3 == 0:
                code = 240 if style.startswith("light") else 178
            line += f"\033[38;5;{code}m{text}\033[0m"
        lines.append(line)
    return "\n".join(lines)


def to_svg(rows, title):
    char, line_height, margin = 11, 25, 30
    width = WIDTH * char + 2 * margin
    height = len(rows) * line_height + 2 * margin
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">',
        f"<title>{escape(title)}</title>",
        "<style>",
        "text{font:600 18px ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;white-space:pre}",
        "@keyframes blink{50%{opacity:.3}}",
        ".b{animation:blink 2.4s ease-in-out infinite}",
        "@media (prefers-reduced-motion:reduce){.b{animation:none}}",
        "</style>",
        f'<rect width="{width}" height="{height}" rx="16" fill="#0d1117"/>',
    ]
    for number, row in enumerate(rows):
        top = margin + number * line_height
        for index, (column, text, style) in enumerate(row):
            color, _, blinks = STYLES[style]
            x, size = margin + column * char, len(text) * char
            delay = f' class="b" style="animation-delay:-{(number * 5 + index * 8) % 24 / 10}s"'
            if style == "glow":
                # One pixel taller than the line, so carved rows join up.
                out.append(
                    f'<rect x="{x}" y="{top}" width="{size}" height="{line_height + 1}" '
                    f'fill="{color}" class="b"/>'
                )
                continue
            # textLength keeps the columns aligned whatever font is installed.
            fit = f' textLength="{size}" lengthAdjust="spacingAndGlyphs"' if len(text) > 1 else ""
            out.append(
                f'<text x="{x}" y="{top + 18}" fill="{color}"{fit}'
                f'{delay if blinks else ""}>{escape(text)}</text>'
            )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def animate(rows):
    frame = 0
    sys.stdout.write("\033[?25l\033[2J")  # hide the cursor, clear the screen
    try:
        while True:
            sys.stdout.write("\033[H" + to_text(rows, frame=frame) + "\n")
            sys.stdout.flush()
            frame += 1
            time.sleep(0.4)
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\033[?25h\n")  # show the cursor again


def main():
    parser = argparse.ArgumentParser(description="Holiday scenes made of DevOps words.")
    parser.add_argument("scene", choices=[*SCENES, "all"])
    parser.add_argument("--animate", action="store_true", help="animate until Ctrl+C")
    parser.add_argument("--svg", metavar="DIR", type=Path, help="write SVG files to DIR")
    args = parser.parse_args()
    names = list(SCENES) if args.scene == "all" else [args.scene]

    if args.animate and len(names) > 1:
        parser.error("--animate needs one scene")
    if args.svg:
        args.svg.mkdir(parents=True, exist_ok=True)
        for name in names:
            path = args.svg / f"{name}.svg"
            path.write_text(to_svg(SCENES[name](), TITLES[name]), encoding="utf-8")
            print(path)
    elif args.animate:
        animate(SCENES[names[0]]())
    else:
        for name in names:
            print(to_text(SCENES[name](), color=sys.stdout.isatty()) + "\n")


if __name__ == "__main__":
    main()
