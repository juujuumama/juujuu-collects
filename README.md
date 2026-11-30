# juujuu collects

a daily x series by sierra renee ([@juujuumama](https://x.com/juujuumama)). each post shows three works by other artists from her collection at [thevault.art/c/juujuumama](https://thevault.art/c/juujuumama), on one card, grouped by color, mood or theme.

## what's here
- `sets.json`: curated sets. each has `no`, `theme`, `why` (the caption's one line) and three `works` (artist, title, chain, x handle, image url).
- `templates.py`: the collage card templates (2400×1500):
  - `scraps`: works on torn cream paper scraps, on charcoal
  - `newsprint`: light newsprint ground, works torn out with white fibre edges
  - `tape`: clean prints hung with masking tape, on near-black
  - `band`: clean prints with one torn paper label strip
- `make_cards.py`: the original plain card, plus shared helpers (image download and cache, cropping, caption text).
- `fonts/`: Instrument Serif and Courier Prime (SIL Open Font License, see the licence files).

## make cards

    python3 templates.py <cache_dir> <out_dir> <template> [set_no ...]

images download from each work's `image` url into `cache_dir` on first use. per-work options: `focus_x` / `focus_y` (0–1) to place the crop, and `trim: true` to remove a mat baked into the file.

artwork belongs to its artists and is not stored in this repo.
