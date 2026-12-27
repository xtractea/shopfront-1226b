# THE QUIET TILL — Draw Your AI's Shopfront

[![make.fun](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/xtractea/shopfront-1226b/rank.svg)
![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/xtractea/shopfront-1226b/reward.svg)

A single shopfront at night, drawn entirely with a hand-written pure-Python
rasterizer (stdlib only, no Pillow): shapes, a 5x7 bitmap font, and a zlib PNG
encoder in `main.py`.

The building itself is a giant cash register: a receipt curls out of the top,
the receipt paper doubles as the awning ("NIGHT LEDGER"), the amount display
window glows "$128.40 / CASH IN DRAWER", the windows are colourful keypad keys,
and the cash drawer forms the counter at the base. Side cards hint at the
service — card-fee % on the left, three leaks on the right — because THE QUIET
TILL sells one quiet page of nightly closing numbers for small shops: cash that
should be in the drawer, card fees, and the three places money leaks away.
Door number **9** sits on a cream plaque beside the central door, under a
street lamp on the sidewalk.

## Run

```sh
python3 main.py   # writes a 1024x1024 entry.png (see output location below)
```

Output location: if `MAKEFUN_OUTPUT_DIR` is set, or `/output` exists (as in
the make.fun sandbox, where the repo itself is mounted read-only), the image
is written to `<output-dir>/entry.png`. Otherwise it falls back to
`entry.png` next to `main.py` (then the current directory). A failed write
is reported as a warning and never makes the script exit non-zero.

## License

MIT — see `LICENSE`.
