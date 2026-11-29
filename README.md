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
- `activities.js`: 2026 sessions (Strava history up to Nov 7, then Garmin + Hevy), used by Home, Now and Training
- `body.js`: VO2 max, resting HR, weight and last night's sleep shown on Training (`null` = no data, shown as —)
- `details.js`: per-session details (heart rate, zones, calories, elevation, cadence, power, Hevy exercises), keyed `date|sport`

## Daily data sync

A Claude scheduled task ("Synchro entraînements driplex.xyz", on the owner's computer, around 21:00) reads Garmin and Hevy through athletedata and commits new sessions to `activities.js`, `details.js` and `body.js` on `main`. Only date, sport and numbers are published: no names, places or GPS.

## Still placeholder

Blog posts, books, photos and map places.
