"""What each scene contains. The two renderers decide how it moves.

A row is a list of (column, text, color) cells.
A prompt is a command that types itself, then a status line that changes.
"""

import random

WIDTH = 64
LOOP = 12.0    # seconds before a scene starts again
TYPED = 1.6    # seconds needed to type the command
CENTER = WIDTH // 2
SKY = 5        # empty rows above the tree, for the moon and Santa
FLIGHT = 14.0  # seconds for Santa to cross the sky

# color name: (hex for SVG, ANSI 256-color code)
COLORS = {
    "white": ("#e6edf3", 255),
    "dim": ("#7d8590", 245),
    "green": ("#4ade80", 77),
    "red": ("#f87171", 203),
    "gold": ("#fbbf24", 220),
    "orange": ("#fb923c", 208),
    "purple": ("#c084fc", 141),
    "blue": ("#60a5fa", 75),
    "star": ("#fde047", 227),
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

LIGHTS = ["red", "gold", "blue"]
STRANDS = 3          # strings of lights wound around the tree
TWIST = 0.55         # how far each row turns a string, in radians
SPIN = 6.0           # seconds for one turn around the tree


def words(column, text, colors, offset=0):
    """Split text into one cell per word, cycling through colors."""
    cells = []
    for index, word in enumerate(text.split(" ")):
        cells.append((column, word, colors[(index + offset) % len(colors)]))
        column += len(word) + 1
    return cells


def christmas():
    rows = [[] for _ in range(SKY)] + [[(CENTER - 1, "★", "star")]]
    for number, command in enumerate(TREE):
        column = (WIDTH - len(command)) // 2
        rows.append(words(column, command, ["green", "white", "gold", "red"], number))
    rows += [[(CENTER - 3, "|||||", "orange")]] * 2
    prompt = {
        "column": 16,
        "command": "kubectl get gifts",
        "header": "NAME       READY   STATUS",
        "states": [
            (2.0, words_status("presents   0/25    ", "Pending", "dim")),
            (3.4, words_status("presents   7/25    ", "Wrapping", "gold")),
            (4.8, words_status("presents   18/25   ", "InSleigh", "blue")),
            (6.2, words_status("presents   25/25   ", "Delivered", "green")),
        ],
    }
    return rows, prompt


def words_status(text, status, color, extra=""):
    """Cells of a status line, with columns counted from the prompt column."""
    cells = [(0, text.rstrip(), "white"), (len(text), status, color)]
    if extra:
        cells.append((37, extra, "orange"))
    return cells


def pumpkin_mask():
    """Rows of characters: '#' skin, 'e' eye, 'n' nose, 'm' mouth."""
    width, height = 57, 19
    middle_x, middle_y = width // 2, height // 2
    mask = []
    for y in range(height):
        line = ""
        for x in range(width):
            dx, dy = x - middle_x, y - middle_y
            inside = abs(dx / (middle_x + 0.5)) ** 2.4 + abs(dy / (middle_y + 0.5)) ** 2.4 <= 1
            smile = 12 - (dx / 13) ** 2 * 1.6
            tooth = (y < smile + 1 and abs(abs(dx) - 7) <= 2) or (y > smile + 2 and abs(dx) <= 4)
            if not inside:
                line += " "
            elif 4 <= y <= 7 and abs(abs(dx) - 12) <= (y - 3) * 1.25:
                line += "e"
            elif 9 <= y <= 10 and abs(dx) <= (y - 8) * 1.5:
                line += "n"
            elif abs(dx) <= 19 and smile <= y <= smile + 3 and not tooth:
                line += "m"
            else:
                line += "#"
        mask.append(line)
    return mask


def fill(length, rng, recent):
    """Choose words that fill a gap, avoiding words used just before."""
    best, best_score = [], None
    for _ in range(400):
        chosen, used = [], 0
        while True:
            room = length - used - (1 if chosen else 0)
            options = [w for w in SCARY if len(w) <= room and w not in chosen]
            if not options:
                break
            word = rng.choice(options)
            used += len(word) + (1 if chosen else 0)
            chosen.append(word)
        score = (length - used) * 3 + sum(2 for w in chosen if w in recent)
        if best_score is None or score < best_score:
            best, best_score = chosen, score
        if best_score == 0:
            break
    return best


def halloween():
    """Carved holes are cells whose color is 'eye', 'nose' or 'mouth'."""
    rng = random.Random(31)  # fixed seed: the same pumpkin every time
    recent, count, left = [], 0, 3
    colors = ["orange", "white", "purple", "orange", "red"]
    holes = {"e": "eye", "n": "nose", "m": "mouth"}
    rows = [[(33, "_/", "green")], [(30, "|||", "green")]]
    for line in pumpkin_mask():
        row, x = [], 0
        while x < len(line):
            end = x
            while end < len(line) and line[end] == line[x]:
                end += 1
            if line[x] in holes:
                row.append((left + x, " " * (end - x), holes[line[x]]))
            elif line[x] == "#":
                # Keep one empty column next to a carved hole.
                start = x + (1 if x and line[x - 1] in holes else 0)
                stop = end - (1 if end < len(line) and line[end] in holes else 0)
                chosen = fill(stop - start, rng, recent)
                spare = stop - start - sum(map(len, chosen)) - max(len(chosen) - 1, 0)
                column = left + start + spare // 2
                for word in chosen:
                    row.append((column, word, colors[count % len(colors)]))
                    column += len(word) + 1
                    count += 1
                recent = (recent + chosen)[-12:]
            x = end
        rows.append(row)
    prompt = {
        "column": 9,
        "command": "kubectl get pods -n graveyard",
        "header": "NAME      READY   STATUS             RESTARTS",
        "states": [
            (2.0, words_status("pumpkin   1/1     ", "Running", "green", "663")),
            (3.2, words_status("pumpkin   0/1     ", "Error", "red", "664")),
            (4.4, words_status("pumpkin   1/1     ", "Running", "green", "664")),
            (5.4, words_status("pumpkin   0/1     ", "OOMKilled", "red", "665")),
            (6.6, words_status("pumpkin   0/1     ", "CrashLoopBackOff", "red", "666")),
        ],
    }
    return rows, prompt


SCENES = {"christmas": christmas, "halloween": halloween}
TITLES = {
    "christmas": "Christmas tree made of DevOps commands, with Santa and his gazelles flying past the moon",
    "halloween": "Halloween pumpkin made of error messages, with a flickering candle and bats",
}
