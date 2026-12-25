# Terminal holidays

Animated holiday scenes for people who live in a terminal, made of DevOps words. Python standard library only, nothing to install.

## 🎄 Christmas

Santa flies past the moon in a sleigh pulled by five gazelles, a Moroccan answer to reindeer. Below, commands from `git` to a running deployment form the tree: lights turn around it, snow falls, and the pipeline runs down the branches until all 25 presents are delivered.

![Christmas tree made of DevOps commands, with Santa and his gazelles flying past the moon](images/christmas.svg)

## 🎃 Halloween

A pumpkin made of the errors that haunt an on-call engineer. The candle flickers, the eyes blink, words glitch, bats fly past, and the pod keeps restarting.

![Halloween pumpkin made of error messages, with a flickering candle and bats](images/halloween.svg)

## Run it

Needs Python 3.8 or later and a terminal at least 64 columns by 28 rows with 256 colors.

```bash
python3 festive.py christmas            # Ctrl+C to stop
python3 festive.py halloween
python3 festive.py all --seconds 20     # each scene for 20 seconds
python3 festive.py christmas --still    # one frame, no animation
```

On Windows, use `python` if `python3` is not found.

## How it works

| File | Role |
|---|---|
| `scenes.py` | Words, shapes, colors and the status messages |
| `terminal.py` | Draws the scene for any moment `t`, 15 times per second |
| `svg.py` | Writes the same scene as an SVG animated with CSS, no script |
| `festive.py` | Command line |

The lights use one formula. Each row of the tree is a circle seen from the side:

```
x = center + radius · sin(angle)     position on the row
z = cos(angle)                       z > 0: in front, large and bright
                                     z < 0: behind, small and dim
```

Each row starts at a slightly different angle, so the lights form a spiral.

If your system is set to reduce motion, the images stay still and Santa stays home.

## Change it

Edit `TREE`, `SCARY` or `COLORS` in `scenes.py`, then regenerate the images and run the tests:

```bash
python3 festive.py all --svg images
python3 -m unittest
```
