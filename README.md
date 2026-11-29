[![make.fun bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/allurapereng/news-front-page-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/allurapereng/news-front-page-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

# THE WORLD IN ONE PAGE — Saturday 28 November 2026

A one-image front page of the world's news for **Saturday 28 November 2026**,
built for the make.fun bounty **news-image-20261128**. One program renders the
whole page: a hero scene, twelve illustrated story cards, a text lead, a
Taiwan referendum card built around the 61.99% YES vote, a program-drawn
world map pinned with the day's stories, a "Day in Numbers" strip, 21 more
one-line stories and an honest date-check box — **40 stories** in all, every
one of them reported on 28 November 2026, plus five earlier stories
quarantined in the date-check box with their true dates.

## Run it

```bash
python3 main.py
```

That writes `entry.png` (1024×1024) to `$MAKEFUN_OUTPUT_DIR`, or to
`/output` if that directory exists, or to the current directory. The render
is fully offline and deterministic: run it twice and the bytes are
identical. If Pillow is available it is used (the output is then JPEG bytes
in a file named `entry.png` — the format is detected from the first bytes);
without Pillow, a pure-stdlib fallback draws a simplified stencil version
of the same page as a PNG. Either way the file is at most 1 MiB.

## Design

Dark-futuristic broadsheet: deep-navy background, panelled cards
with cyan hairlines, amber numerals. The thirteen scene panels are
**Seedream-painted illustrations** (`assets/hero-parade.jpg`, `kunar.jpg`,
`drones.jpg`, `quake.jpg`, `taiwan.jpg`, `victoria.jpg`, `palmeiras.jpg`,
`panda.jpg`, `brentford.jpg`, `hockey.jpg`, `kamchatka.jpg`, `cable.jpg`,
`simandou.jpg`); the program composites them into the page and **draws
every word of text itself** — masthead, headlines, captions, numbers — so
nothing on the page is baked into an image. The world map is drawn by the
program from polygon data in `main.py`, with a pin for every place a story
on the page names. If a scene file is ever missing, the program draws
a labelled procedural placeholder for that panel instead of failing. Type
is DejaVu Sans; the page is composed at 2048×2048 and downscaled to
1024×1024 for clean edges.

## Honesty devices

- **Claims are labelled as claims.** The Ukraine drone figures are printed
  as both sides' claims, marked unverified; the Kunar school blast prints
  the first-reported toll and notes that later counts ran higher.
- **DATE CHECK box.** Five stories that were *reported* on 28 Nov but
  *happened* earlier (the Kenya cult verdict, Germany's €556B budget vote
  and Canada's Quebec symbols ruling — Friday 27 Nov; the Pacific Archer
  strike — Thursday 26 Nov; the Niger Sanam attack — Thursday) are
  quarantined in a clearly labelled box with their true dates instead of
  being passed off as Saturday news. A sixth line looks ahead: Duterte's
  ICC trial, previewed on Saturday, opens Monday.
- **The referendum is reported as a policy vote, not a restart order:**
  Taiwan's Referendum No. 22 (61.99% YES) sets no reactor restart date,
  and the card says so.
- Every story on the page also lives in `stories.json` with its headline,
  summary, region and source.

## Sources

Reuters · AP · CNN · ABC (Australia) · Focus Taiwan (CNA) · USGS · MSF ·
BBC Sport · USA TODAY · Yonhap · Adobe Analytics · Press of Asia · UKMTO ·
Xinhua / China Manned Space Agency · Bloomberg (Taiwan CEC figures)

## Layout of this repo

- `main.py` — the whole renderer (Pillow path + stdlib fallback)
- `stories.json` — every story printed on the page, with sources
- `assets/` — the thirteen painted scene illustrations the program composites
- `LICENSE` — MIT

Built for the make.fun bounty news-image-20261128 · https://make.fun/bounty/news-image-20261128 · referral https://make.fun/r/jmspvkv8
