# driplex personal site

Static personal site (plain HTML/CSS/JS, no build step).

## Run locally

```powershell
python -m http.server 8123
```

Then open http://localhost:8123. Opening `index.html` directly also works, except the map tiles.

## Files

- `index.html`, `about.html`, `now.html`, `blog.html`, `photos.html`, `map.html`, `training.html`, `stuff.html`: the pages
- `style.css`: shared styles (dark/light theme tokens in `:root`)
- `nav.js`: left sidebar + theme toggle, injected on every page
- `strava.js`: 2026 sessions (Strava history, then Garmin + Hevy), used by Home, Now and Training
- `body.js`: VO2 max, resting HR, weight and last night's sleep shown on Training (`null` = no data, shown as —)
- `details.js`: per-session details (heart rate, zones, calories, elevation, cadence, power, Hevy exercises), keyed `date|sport`
- `scripts/strava_sync.py`: rewrites the `ACTIVITIES` array in `strava.js` from the Strava API (test: `python scripts/test_strava_sync.py`)

## Daily data sync

A Claude scheduled task ("Synchro entraînements driplex.xyz", on the owner's computer, around 21:00) reads Garmin and Hevy through athletedata and commits new sessions to `strava.js`, `details.js` and `body.js` on `main`. Only date, sport and numbers are published: no names, places or GPS.

## Strava auto-sync (disabled)

Replaced by the daily data sync above; the workflow is disabled. Re-enabling it would rewrite `ACTIVITIES` from Strava only and drop the Garmin/Hevy sessions.


`.github/workflows/strava-sync.yml` runs the sync daily (and on demand from the Actions tab) and commits `strava.js` when it changed. Only date, sport, moving time and distance are written: no names, places or descriptions.

One-time setup:

1. Create an API app at https://www.strava.com/settings/api (any website; Authorization Callback Domain: `localhost`). Note the Client ID and Client Secret.
2. Open this URL in a browser (replace `CLIENT_ID`), click Authorize, then copy the `code=` value from the `localhost` address you land on (the page itself fails to load, that is expected):
   `https://www.strava.com/oauth/authorize?client_id=CLIENT_ID&response_type=code&redirect_uri=http://localhost&approval_prompt=force&scope=activity:read_all`
3. Exchange the code for a refresh token:

   ```powershell
   curl.exe -X POST https://www.strava.com/oauth/token -d client_id=CLIENT_ID -d client_secret=CLIENT_SECRET -d code=CODE -d grant_type=authorization_code
   ```

   Keep the `refresh_token` from the JSON reply.
4. In the GitHub repo, Settings > Secrets and variables > Actions, add `STRAVA_CLIENT_ID`, `STRAVA_CLIENT_SECRET` and `STRAVA_REFRESH_TOKEN`.
5. Actions > Strava sync > Run workflow, to check it works.

If a run logs that Strava issued a new refresh token, update the `STRAVA_REFRESH_TOKEN` secret with a fresh one (step 2-3).

## Still placeholder

Blog posts, books, photos and map places.
