# Terminal holidays

Holiday greetings for people who live in a terminal. Python standard library only, nothing to install.

## 🎄 Christmas

A tree of DevOps commands, from `git` at the top to a running deployment at the bottom.

![Christmas tree made of DevOps commands](images/christmas.svg)

## 🎃 Halloween

A pumpkin made of the errors that haunt an on-call engineer.

![Halloween pumpkin made of error messages](images/halloween.svg)

## Run it

Needs Python 3.8 or later and a terminal at least 64 columns wide.

```bash
python3 festive.py christmas              # print once
python3 festive.py halloween --animate    # animate, Ctrl+C to stop
python3 festive.py all --svg images       # regenerate the images
```

## Change it

| To change | Edit in `festive.py` |
|---|---|
| Tree commands | `TREE`, each line longer than the one above |
| Pumpkin errors | `SCARY` |
| Colors | `STYLES` |
| Add a holiday | Write a function that returns rows, then add it to `SCENES` and `TITLES` |

Regenerate the images after a change, then run the tests:

```bash
python3 festive.py all --svg images
python3 -m unittest
```
