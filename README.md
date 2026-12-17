# Philippe Hennericy · personal site

Static personal site (plain HTML/CSS/JS, no build step). Design heavily inspired by [araujo.zip](https://araujo.zip/), credited on the About page.

## Run locally

```powershell
python serve.py 8123 .
```

Then open http://localhost:8123. The map needs a server (it fetches the country shapes); `python -m http.server 8123` works too.

## Files

- Pages: `index.html`, `about.html`, `now.html`, `blog.html` (+ one file per post, e.g. `why-this-site.html`, `posting-it-anyway.html`), `shelf.html`, `photos.html`, `map.html`, `training.html`, `stuff.html`
- `style.css`: shared styles (dark/light theme tokens in `:root`); `nav.js`: left sidebar + theme toggle, injected on every page
- `goals.js`: goals and side quests, used by Home and Stuff (the race goal comes from `race.js`, the books count from `shelf.js`)
- `shelf.js`: books, films and series (current and finished, with rating), used by Home, Now and Shelf. Edit them here only; one line per title, see the comment at the top.
- `photos.js`: photo albums (year, place, map point, country code), used by Photos and Map. The image files are not in git (see Deploy).
- `data/countries-110m.json`: country shapes for the map (world-atlas 2.0.2)
- `activities.js`: all sessions, newest first (Strava history up to 2026-11-07, then Garmin + Hevy), used by Home, Now and Training
- `details.js`: per-session details (heart rate, zones, calories, elevation, cadence, power, Hevy exercises), keyed `date|sport`
- `body.js`: VO2 max, resting HR, weight, body composition and last night's sleep shown on Training (`null` = no data, shown as —), plus `WEIGHINS` (one weigh-in per day) and `VO2` (one row each time Garmin recomputes it) for the Body & fitness trends
- `serve.py`: the static server used on the home server: serves only site files (no dotfiles, scripts or folder listings), security headers (CSP, nosniff...), `404.html` for anything else; `POST /message` (from the message box in `nav.js`) appends to `~/driplex-messages.jsonl` (server time, UTC; no IP kept) and pushes the message to the ntfy topic, max 5 per visitor per hour and 50 per day
- `404.html`, `robots.txt`, `favicon.svg`
- `sync.py`: the daily Garmin + Hevy sync (see below)

## Daily data sync

`sync.py` runs on the server every morning (cron `5 8 * * *`; the server clock is UTC, so 9:05 in Brussels in winter, 10:05 in summer), after a morning gym session and with last night's sleep. It reads Garmin (`garminconnect`, tokens in `~/.garminconnect`) and Hevy (official API, Hevy Pro key in `~/.config/driplex/hevy.key`), looks back 7 days for sessions not on the site yet, refreshes body and sleep values, and commits `activities.js`, `details.js` and `body.js` to `main`. Only date, sport and numbers are published: no names, places or GPS. If a source fails, nothing is written. Log: `~/driplex-sync.log`; a failed run sends a phone notification through ntfy.sh (topic in `~/.config/driplex/ntfy-topic`). Garmin sessions are recognised by their id (`~/.config/driplex/seen.json`, not published).

- First setup: `~/driplex-venv/bin/python ~/driplex/sync.py --login` (Garmin email, password, MFA code; only the tokens are kept).
- Check without writing: `sync.py --dry-run`; offline checks of the parsing and merge rules: `sync.py --self-test`.

## Deploy

The site runs on the home Ubuntu server `ai-server`, public at driplex.xyz through the Cloudflare Tunnel (see Going public); the tailnet name still works:

- Checkout in `~/driplex`, with its git data moved to `~/.driplex.git` so `.git` is never served.
- `crontab`:
  - `*/15 * * * * cd /home/philippe/driplex && old=$(git rev-parse HEAD:serve.py); git pull -q --rebase --autostash; [ "$old" = "$(git rev-parse HEAD:serve.py)" ] || pkill -f '[d]riplex/serve.py 8090'` picks up every push to `main` and stops `serve.py` when its code changed;
  - `* * * * * curl -s -o /dev/null --max-time 5 http://127.0.0.1:8090/ || setsid python3 /home/philippe/driplex/serve.py 8090 /home/philippe/driplex >/dev/null 2>&1 &` (re)starts the server on 127.0.0.1:8090 within a minute: after a reboot, a crash or a code change;
  - `*/5 * * * * curl -fsS -m 10 --retry 3 -o /dev/null $(cat /home/philippe/.config/driplex/hc-url)` is a heartbeat to Healthchecks.io (check `ai-server`, ping URL in `~/.config/driplex/hc-url`, not published): no ping for 15 minutes (server frozen, off or offline) sends a phone notification through the same ntfy topic.
- `tailscale serve --bg 8090` publishes it over HTTPS at the server's tailnet name.
- Photos are copied by hand into `~/driplex/photos/` (git-ignored, the repo is public). Strip GPS/EXIF first.

## Monthly releases

- `main` is what is live. Improvements go to the `dev` branch during the month.
- Test copy: `~/driplex-dev` (git data in `~/.driplex-dev.git`, `photos` is a link to `~/driplex/photos`) follows `dev`, served on 127.0.0.1:8091 and only over Tailscale at `https://ai-server.taildcd263.ts.net:8443` (`tailscale serve --bg --https=8443 8091`). Same two cron lines as above, with `driplex-dev` and port 8091.
- The daily sync only commits to `main`, so the test copy shows older training data. Don't edit `activities.js`, `body.js` or `details.js` on `dev`.
- Its message box is real: messages go to the same inbox and phone.
- Start of the month: merge `dev` into `main`, then `gh release create v1.N.0`. Urgent fixes go straight to `main` as `v1.N.1`, then merge `main` into `dev`.

## Going public

Live since 2026-12-07: https://driplex.xyz, Always Use HTTPS on. Soft launch (noindex) ended the same day: search engines may list it.

Already done: Cloudflare Tunnel ready (not routed), hardened `serve.py`, 404 page, page descriptions, no hard-coded domain, photos checked for GPS/EXIF.

Still to do, in order:

1. **Decide what stays public**: friends' consent for every photo that shows them; body data (weight, body fat, resting HR, sleep) on Training; social links. Remember the GitHub repo is public too, history included.
2. **Domain**: driplex.xyz (registered at GoDaddy until 2027-11-07, DNS already on Cloudflare). Turn on auto-renew.
3. **Cloudflare Tunnel**: already set up on ai-server and connected, routed to `driplex.xyz` on 2026-12-07. `cloudflared` is in `~/.local/bin`, config and credentials in `~/.cloudflared/` (tunnel `driplex` → `http://127.0.0.1:8090`), kept running by a `crontab` line every minute (`pgrep -x cloudflared || setsid ~/.local/bin/cloudflared ... tunnel run driplex &`; `cloudflared` updates itself and then exits, so it must be restarted), log `~/cloudflared.log`. To go live: `~/.local/bin/cloudflared tunnel route dns driplex driplex.xyz`. To go back offline: delete the `driplex.xyz` DNS record in Cloudflare.
4. **Cloudflare settings**: SSL "Full", Always Use HTTPS, HSTS, cache the static files (the `no-cache` header still makes browsers check for the daily data).
5. **Share preview**: done, every page has Open Graph tags; `og:image` is `https://driplex.xyz/photos/mont-cenis-2.jpg` (server-only photo, so keep it there).
6. **Hide from search engines again** if needed: add `'X-Robots-Tag': 'noindex'` to `HEADERS` in `serve.py`.
7. Optional: self-host the Space Grotesk font instead of Google Fonts (privacy: visitors' IPs go to Google otherwise); then drop `fonts.googleapis.com`/`fonts.gstatic.com` from the CSP in `serve.py`.
