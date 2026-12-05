# Philippe Hennericy · personal site

Static personal site (plain HTML/CSS/JS, no build step).

## Run locally

```powershell
python serve.py 8123 .
```

Then open http://localhost:8123. The map needs a server (it fetches the country shapes); `python -m http.server 8123` works too.

## Files

- Pages: `index.html`, `about.html`, `now.html`, `blog.html` (+ one file per post, e.g. `why-this-site.html`), `books.html`, `photos.html`, `map.html`, `training.html`, `stuff.html`
- `style.css`: shared styles (dark/light theme tokens in `:root`); `nav.js`: left sidebar + theme toggle, injected on every page
- `books.js`: books (currently reading and finished), used by Home, Now and Books. Edit books here only.
- `photos.js`: photo albums (year, place, map point, country code), used by Photos and Map. The image files are not in git (see Deploy).
- `data/countries-110m.json`: country shapes for the map (world-atlas 2.0.2)
- `activities.js`: all sessions, newest first (Strava history up to 2026-11-07, then Garmin + Hevy), used by Home, Now and Training
- `details.js`: per-session details (heart rate, zones, calories, elevation, cadence, power, Hevy exercises), keyed `date|sport`
- `body.js`: VO2 max, resting HR, weight, body composition and last night's sleep shown on Training (`null` = no data, shown as —)
- `serve.py`: the static server used on the home server (no-cache headers, no folder listings)
- `sync.py`: the daily Garmin + Hevy sync (see below)

## Daily data sync

`sync.py` runs on the server every evening (cron `5 20 * * *`; the server clock is UTC, so 21:05 in Brussels in winter, 22:05 in summer). It reads Garmin (`garminconnect`, tokens in `~/.garminconnect`) and Hevy (official API, Hevy Pro key in `~/.config/driplex/hevy.key`), looks back 7 days for sessions not on the site yet, refreshes body and sleep values, and commits `activities.js`, `details.js` and `body.js` to `main`. Only date, sport and numbers are published: no names, places or GPS. If a source fails, nothing is written. Log: `~/driplex-sync.log`; a failed run sends a phone notification through ntfy.sh (topic in `~/.config/driplex/ntfy-topic`). Garmin sessions are recognised by their id (`~/.config/driplex/seen.json`, not published).

- First setup: `~/driplex-venv/bin/python ~/driplex/sync.py --login` (Garmin email, password, MFA code; only the tokens are kept).
- Check without writing: `sync.py --dry-run`; offline checks of the parsing and merge rules: `sync.py --self-test`.

## Deploy

The site runs on the home Ubuntu server `ai-server`, private to the tailnet for now:

- Checkout in `~/driplex`, with its git data moved to `~/.driplex.git` so `.git` is never served.
- `crontab`: `*/15 * * * * cd /home/philippe/driplex && git pull -q --rebase --autostash` picks up every push to `main`; `@reboot python3 /home/philippe/driplex/serve.py 8090 /home/philippe/driplex` starts the server on 127.0.0.1:8090.
- `tailscale serve --bg 8090` publishes it over HTTPS at the server's tailnet name.
- Photos are copied by hand into `~/driplex/photos/` (git-ignored, the repo is public). Strip GPS/EXIF first.

Going public (planned for 2027) would put a Cloudflare Tunnel in front of the same server.
