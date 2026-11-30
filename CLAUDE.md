# Old Image Helper — rules for working on this app

Old Image Helper is the workshop's tracker for tools and blades, sharpening,
stock, pneumatics, sanding papers, finishing, chairs and production.
The owner is not a developer and asks Claude to make changes in plain language.

## Ground rules (always)
- Never delete or overwrite company data or files without asking the owner first
  and getting a clear yes. This covers database rows, files in this repo, and backups.
- Back up before any change to the database or to index.html.
- Prefer adding over replacing. When something must be replaced, say exactly what
  will change before doing it.
- Explain changes in plain words. No jargon unless the owner asks.

## Where things live
- Live app: https://stiaanxoi.github.io/Old-Image-Helper/
  (GitHub Pages; goes live about a minute after a push to `main`).
- Code: this repo, `Stiaanxoi/Old-Image-Helper`. The whole app is `index.html`
  (one file: HTML, CSS and JavaScript). Icons and `manifest.json` sit beside it.
- Data: Supabase project `qkrzhfwiodyuovrposop`, table `app_data`.
  One row per list (`items`, `tickets`, `logs`, `papers`, `paperOrders`, `chairs`, …),
  each holding a JSON array. The app reads and writes with the public anon key in
  `index.html`. There is no login (the owner chose this).
- Keep-alive: `.github/workflows/keep-supabase-awake.yml` reads the database every
  2 days so the free Supabase project doesn't pause, and writes `.keepalive` on the
  1st of each month so GitHub keeps the schedule switched on.
- Weekly backup: a scheduled task on the office PC saves the whole database to
  `OneDrive\Desktop\Claude Projects\Old Image\backups\` every week.

## Database safeguards (don't remove without the owner's yes)
- `app_data_history`: before any update or delete of `app_data`, the old row is copied
  here (trigger `app_data_guard`). The public cannot read it. Kept 30 days, and the
  latest 50 versions of each list are always kept.
- Shrink guard: the same trigger refuses a save that cuts a list of 4+ records to under
  half. The app then shows "Could not save to Supabase".
- The public role has no delete permission on `app_data`.
- `index.html` refuses to save if its pre-save read fails, and merges in any records
  that exist on the server but not in the open tab. Keep this behaviour.

## Safe change routine
1. Restate the request in plain words and say which parts of the app it touches.
2. Back up: note the current commit of `main`; for data changes, save the affected rows.
3. Make the change on a branch, not on `main`.
4. Check it: the page loads with no console errors, and the changed screen works.
   Never test against real data in a way that saves; read-only checks only.
5. Show the owner what changed and ask "Publish this?". Merge to `main` only on a yes.
6. After publishing, open the live app and confirm the change is there.

## Undoing things
- App change: revert the commit on `main` (ask first), or restore `index.html` from an
  earlier commit.
- Data: find the right version in `app_data_history`
  (`select changed_at, jsonb_array_length(value) from app_data_history where key = '<list>' order by changed_at desc`),
  show the owner what would come back, and only on a yes write it back to `app_data`.
- A deliberate large clean-up blocked by the shrink guard: explain, get a yes, then
  `alter table app_data disable trigger app_data_guard;` → make the change →
  `alter table app_data enable trigger app_data_guard;` straight away.

## Known open items
- Most tool photos were lost in October 2026; staff re-add them with Edit on each card.
- Same-name tools (e.g. "Paneel saag" x4) are separate records; merge only on request.
