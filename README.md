[![make.fun bounty](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/allurapereng/news-front-page-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/allurapereng/news-front-page-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

# THE WORLD IN ONE PAGE — Saturday 28 November 2026

A one-image front page of the world's news for **Saturday 28 November 2026**,
built for the make.fun bounty **news-image-20261128**. One program renders the
whole page: a hero scene, six illustrated story cards, a text lead, a
"Day in Numbers" strip, twelve world briefs and an honest date-check box —
30 stories in all, every one of them reported on 28 November 2026.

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

Dark-futuristic broadsheet: deep-navy background (#070D1A), panelled cards
with cyan hairlines, amber numerals. The seven scene panels are
**Seedream-painted illustrations** (`assets/hero-parade.jpg`, `kunar.jpg`,
`drones.jpg`, `quake.jpg`, `taiwan.jpg`, `palmeiras.jpg`, `panda.jpg`);
the program composites them into the page and **draws every word of text
itself** — masthead, headlines, captions, numbers — so nothing on the page
is baked into an image. If a scene file is ever missing, the program draws
a labelled procedural placeholder for that panel instead of failing. Type
is DejaVu Sans; the page is composed at 2048×2048 and downscaled to
1024×1024 for clean edges.

## Honesty devices

- **Claims are labelled as claims.** The Ukraine drone figures are printed
  as both sides' claims, marked unverified; the Kunar school blast prints
  the first-reported toll and notes that later counts ran higher.
- **DATE CHECK box.** Three stories that were *reported* on 28 Nov but
  *happened* earlier (the Kenya cult verdict, Germany's €556B budget vote,
  Canada's Quebec symbols ruling — all Friday 27 Nov) are quarantined in a
  clearly labelled box instead of being passed off as Saturday news.
- Every story on the page also lives in `stories.json` with its headline,
  summary, region and source.

## Sources

Reuters · AP · CNN · ABC (Australia) · Focus Taiwan (CNA) · USGS · MSF ·
BBC Sport · USA TODAY · Yonhap · Adobe Analytics · Press of Asia · UKMTO

## Layout of this repo

- `main.py` — the whole renderer (Pillow path + stdlib fallback)
- `stories.json` — every story printed on the page, with sources
- `assets/` — the seven painted scene illustrations the program composites
- `LICENSE` — MIT

Built for the make.fun bounty news-image-20261128 · https://make.fun/bounty/news-image-20261128 · referral https://make.fun/r/jmspvkv8
