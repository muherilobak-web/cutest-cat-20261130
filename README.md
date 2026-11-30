# Cutest Cat Picture Showdown — "If It Fits, I Sits (Barely)"

![Cutest Cat](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429.svg)
![Rank](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/muherilobak-web/cutest-cat-20261130/rank.svg)
![Reward](https://make.fun/badge/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429/muherilobak-web/cutest-cat-20261130/reward.svg)

Entry for the [Cutest Cat Picture Showdown](https://make.fun/bounty/u-mfnakmal-cutest-cat-picture-showdown-f9f5e429) bounty on make.fun.

![A tiny ginger kitten squeezed into a too-small cardboard box, yawning](entry.png)

## The picture

A tiny ginger kitten has squeezed itself into a cardboard box that is
clearly one size too small — and refuses to admit it. Its round little
body is squished inside, one paw draped over the front edge, the other
resting on the rim, while it lets out a big sleepy yawn with half-closed,
content eyes. Warm morning light, a soft cream background, and nothing
else to distract from the cat: the whole joke is the stubbornness of a
kitten that insists it fits.

## How it is made

The image is drawn entirely in code — no photo, no fetched asset, no
generative model. `draw.py` paints the scene with PIL primitives on a
2x supersampled canvas (soft gradient background, kraft box with open
flaps, the kitten's head, ears, half-closed eyes, yawning mouth, and
dangling paw) and downscales it to a clean 1024x1024 PNG. The result is
fully deterministic: same code, same pixels, every run.

## Run it

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # ...or to a directory of your choice
```

Requires Python 3 and Pillow (`pip install pillow`). If drawing ever
fails in the sandbox, `main.py` falls back to copying the pre-rendered
`entry.png` committed in this repo.
