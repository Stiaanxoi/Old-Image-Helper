# Old Image Helper — rules for working on this app

Old Image Helper is the workshop's tracker for tools and blades, sharpening,
stock, pneumatics, sanding papers, finishing, chairs and production.
The owner is not a developer and asks Claude to make changes in plain language.

## First step in every chat: connect to GitHub
Before any app change, attach this repo with push access (the `add_repo` tool,
owner `Stiaanxoi`, repo `Old-Image-Helper`, access `push`) and clone it. The link is
per chat, so this is needed every time. If an approval prompt appears, tell the owner
in plain words: "I need to connect to the app's files on GitHub. Please press Allow."
If it is refused, ask the owner to say "Yes, connect to GitHub", then try once more.
Reading also works through the GitHub connector, and the database through the
Supabase connector; neither needs the office PC to be on.

## Ground rules (always)
- Never delete or overwrite company data or files without asking the owner first
  and getting a clear yes. This covers database rows, files in this repo, and backups.
- Back up before any change to the database or to index.html.
- Prefer adding over replacing. When something must be replaced, say exactly what
  will change before doing it.
- Explain changes in plain words. No jargon unless the owner asks.
- Work in the Claude project "Old Image Helper". Keep one task per chat. When a task is
  finished, or the chat is getting long, update the project's handoff notes
  (`claude/old-image-helper-handoff.md`) and tell the owner plainly:
  "Please start a new chat in the Old Image Helper project for the next thing."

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
  2 days so the free Supabase project doesn't pause. It runs on GitHub, so the office
  PC can be off. Every run also switches both scheduled jobs back on (GitHub switches
  off schedules after 60 quiet days), and on the 1st of each month it commits
  `.keepalive` to its own `keepalive` branch (never `main`).
- Weekly cloud backup: `.github/workflows/weekly-backup.yml`, Mondays 09:43 SA time, on
  GitHub (PC can be off). Saves all of `app_data` as a download kept 90 days:
  Actions → Weekly backup → a run → Artifacts → `old-image-backup-<date>`.
  It only holds what the public key can already read.
- Alerts to the owner: if the database doesn't answer (3 tries) or a backup fails, the
  job opens a GitHub issue with plain steps, and GitHub emails the owner. It closes itself
  when the next run works (`.github/alert.sh`). If the owner says "the alert came",
  check the latest runs of those two jobs and Supabase project status first.
- PC backup (extra copy, only when the office PC is on): Windows task
  "Old Image weekly backup" saves to
  `OneDrive\Desktop\Claude Projects\Old Image Helper\backups\weekly\`.

## Database safeguards (don't remove without the owner's yes)
- `app_data_history`: before any update or delete of `app_data`, the old row is copied
  here (trigger `app_data_guard`). The public cannot read it. Kept 30 days, and the
  latest 50 versions of each list are always kept.
- Shrink guard: the same trigger refuses a save that cuts a list of 4+ records to under
  half. The app then shows "Could not save to Supabase".
- The public role has no delete permission on `app_data`.
- `index.html` refuses to save if its pre-save read fails, and merges in any records
  that exist on the server but not in the open tab. Keep this behaviour.

## How changes reach the app (preview first, then publish)
- `main` is locked (GitHub ruleset): it can only move to a commit that has already
  passed the "Check app" safety check (`.github/workflows/check-app.yml` →
  `.github/check_app.py`, runs on every push to any branch). No force-pushes, no deleting.
  Don't remove the check or the lock without the owner's yes.
- Publishing = push the change to a branch, wait for "Check app" to pass on that commit
  (Actions tab, or `git ls-remote` + the commit's check status), then push that SAME
  commit to `main` (`git push origin <branch>:main`, fast-forward). Pull requests are not
  needed (the connector can't create them on this account).
- `preview.html` is a copy of the app with saving switched off (`PREVIEW_MODE`): it shows
  real data, a "PREVIEW" banner, and refuses every save. Live at
  https://stiaanxoi.github.io/Old-Image-Helper/preview.html
- `index.html` is the real app. It must always contain the same code as `preview.html`
  once a change is published (the preview switch reads the file name).
- `last-good` branch = the last version known to work. Move it forward (fast-forward to
  `main`) after a change has been published and the owner is happy with it.

## Safe change routine
1. Restate the request in plain words and say which parts of the app it touches.
2. Back up: note the current commit of `main`; for data changes, save the affected rows.
3. On a new branch, change `preview.html` ONLY. Push the branch, wait for "Check app"
   to pass (fix and push again if it fails), then push that commit to `main`.
   This updates only the preview.
4. Wait about a minute, open the preview yourself and check the changed screen works
   with no console errors. Then send the owner the preview link and say in one or two
   plain sentences what to look at. Nothing they do there is saved.
5. Ask "Shall I publish it?". Only on a yes: new branch, copy `preview.html` over
   `index.html`, push, wait for the check, push that commit to `main`.
6. After about a minute, open the live app and confirm the change is there.
   Tell the owner to press Ctrl+Shift+R if their screen still shows the old version.

## Undoing things
- App change: copy `index.html` (and `preview.html`) back from the `last-good` branch or an
  earlier commit, on a branch that passes the check (ask first). "Go back to the last good version"
  means the `last-good` branch.
- Data: find the right version in `app_data_history`
  (`select changed_at, jsonb_array_length(value) from app_data_history where key = '<list>' order by changed_at desc`),
  show the owner what would come back, and only on a yes write it back to `app_data`.
- A deliberate large clean-up blocked by the shrink guard: explain, get a yes, then
  `alter table app_data disable trigger app_data_guard;` → make the change →
  `alter table app_data enable trigger app_data_guard;` straight away.

## Known open items
- Most tool photos were lost in October 2026; staff re-add them with Edit on each card.
- Same-name tools (e.g. "Paneel saag" x4) are separate records; merge only on request.
