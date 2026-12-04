# juujuu collects — daily routine

This repo runs sierra renee's (juujuumama) daily "juujuu collects" posts on X and Bluesky:
three works by other artists from her collection (thevault.art/c/juujuumama), shown on one
collage card, scheduled in Buffer into its planned slot in `social-posts/SCHEDULE.md`. Nothing here belongs to her
juujuumama.art site; never touch that repo.

`social-posts/` holds sierra's other social work (separate sessions). The daily routine never
edits it; always `git pull` before committing so that work is never overwritten.

## Hard rules
- **Schedule into the plan (changed by Sierra, Dec 2, 2026).** Each set is scheduled
  (`mode: customScheduled`, `saveToDraft: false`) for its juujuu collects slot in
  `social-posts/SCHEDULE.md` (every 3–4 days, 11am ET). Never shareNow/shareNext. If there's no
  slot for it in the schedule yet, save it as a draft and say so.
- Buffer's free plan holds 10 scheduled posts per channel (X and Bluesky). If a channel is full,
  save the post as a draft and schedule it once earlier posts have gone out.
- Only edit or delete Buffer posts this routine created (ids in `sets.json` → `buffer`).
- No numbers on cards or in posts. Sets have a `no` for ordering only.
- Never repost a work: skip any set containing a token already in `posted.json`.
- Never include sierra renee's own works.
- Tag only real handles. `handles.json` (confirmed by sierra) wins over vault links. No handle
  → the artist's plain username, never a guessed tag. Bluesky: plain usernames unless
  `handles.json` has a `bluesky` entry.
- Instagram is not part of this series.

## Post format (kit.py builds it — do not hand-edit text)
Post 1 (with card):
```
juujuu collects: a selection from my vault of over 4,000 artworks collected onchain 🔒

today's theme: <theme>

"<title>" by @handle
"<title>" by @handle
"<title>" by @handle
```
Reply: `see my full collection → thevault.art/c/juujuumama`

## Daily steps
1. `git pull`. `N=$(python3 kit.py next)`. If `none`, tell sierra the backlog is empty and stop.
2. Check none of set N's tokens are in `posted.json`; if one is, mark the set `"status": "skipped"`,
   commit, and take the next.
3. `python3 kit.py render $N cache` → `cards/<theme>.jpg` + `.json`.
4. Look at the card image. If a panel is blank, broken, badly cropped or shows the artist's own
   frame/mat, fix it (`focus_x`/`focus_y`/`trim` on that work in `sets.json`) and re-render.
5. Commit `cards/`, `sets.json`; push to `main`; `SHA=$(git rev-parse --short HEAD)`.
6. Write alt text to a temp file: "juujuu collects, <theme>." then one short visual description
   per work with its title and artist, left to right.
7. `python3 kit.py payload $N $SHA <alt_file>` → call Buffer `create_post` with the `x` object,
   then with the `bluesky` object, as printed, but with `saveToDraft: false`,
   `mode: customScheduled` and `dueAt` set to the set's slot in `social-posts/SCHEDULE.md`
   (keep it a draft if the slot isn't set or the channel's queue is full).
8. `python3 kit.py drafted $N <x_post_id> <bluesky_post_id>`; commit `sets.json` + `posted.json`; push.
9. Finish with a short message for sierra: the card (send the file), both captions, and any
   handles in `x_handles_from_vault_unconfirmed` for her to confirm. Tell her when each one is scheduled
   to go out (or that it's waiting as a draft, and why).

If sierra replies with a fix (wrong/suspended handle, wording): update `handles.json` or
`sets.json`, re-run `payload`, `edit_post` both of today's drafts, commit and push.

Buffer: organization "My organization" `6b0dd1bdb879b4e4755db637`; X channel
`6b0dd2028541f09ecbfb87ed`; Bluesky channel `6b0dd2f78541f09ecbfb8ff8`. Free plan: max 10
scheduled posts per channel.
