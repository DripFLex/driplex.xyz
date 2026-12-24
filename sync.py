#!/usr/bin/env python3
"""Daily training sync for the site, run by cron on ai-server.

Reads Garmin (garminconnect, tokens in ~/.garminconnect) and Hevy (official API, key in
~/.config/driplex/hevy.key), updates activities.js, details.js and body.js, then commits and pushes.
Publishes only dates, sport types and numbers: never activity names, places or GPS.
If a source fails, nothing is written or pushed.

  sync.py              sync, commit and push
  sync.py --dry-run    show what would change, write nothing
  sync.py --login      one-time Garmin login (asks for email, password and MFA code)
  sync.py --self-test  check the file parsing and merge rules offline
"""
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
TZ = ZoneInfo('Europe/Brussels')
TOKENS = Path('~/.garminconnect').expanduser()
HEVY_KEY = Path('~/.config/driplex/hevy.key').expanduser()
SEEN = Path('~/.config/driplex/seen.json').expanduser()  # Garmin activity ids already handled (not published)
LOOKBACK_DAYS = 7  # a watch can sync days late
W = 'WeightTraining'
SPORTS = {'running': 'Run', 'treadmill_running': 'Run', 'trail_running': 'Run', 'track_running': 'Run',
          'strength_training': W, 'cycling': 'Ride', 'road_biking': 'Ride', 'indoor_cycling': 'Ride',
          'mountain_biking': 'Ride', 'padel': 'Padel', 'paddelball': 'Padel', 'walking': 'Walk', 'hiking': 'Hike'}


# ---------- JS data files ----------

def read(name):
    raw = (ROOT / name).read_bytes().decode('utf-8')
    return raw.replace('\r\n', '\n'), '\r\n' in raw


def write(name, text, crlf):
    (ROOT / name).write_bytes((text.replace('\n', '\r\n') if crlf else text).encode('utf-8'))


def js(v):
    if v is None:
        return 'null'
    if isinstance(v, str):
        return "'" + v.replace('\\', '\\\\').replace("'", "\\'") + "'"
    if isinstance(v, (list, tuple)):
        return '[' + ', '.join(js(x) for x in v) + ']'
    if isinstance(v, dict):
        return '{ ' + ', '.join(f'{k}: {js(x)}' for k, x in v.items()) + ' }'
    return str(v)


def num(x, digits=1):
    x = round(float(x), digits)
    return int(x) if x == int(x) else x


ACT_RE = re.compile(r"\['(\d{4}-\d\d-\d\d)',\s*(W|'[^']*'),\s*(\d+),\s*([\d.]+)\]")


def parse_activities(text):
    """[(date, sport, seconds, km_text)]; km stays text so untouched rows keep their exact value."""
    rows = ACT_RE.findall(text)
    # a row in another format would be dropped when the list is rewritten: stop instead (the failed run notifies)
    assert len(rows) == len(re.findall(r"\[\s*['\"]\d{4}-", text)), 'activities.js has rows sync.py cannot read'
    return [(d, W if s == 'W' else s.strip("'"), int(t), km) for d, s, t, km in rows]


def render_activities(text, acts):
    acts = sorted(acts, key=lambda a: a[0], reverse=True)  # newest first; same-day order is kept
    row = lambda a: f"['{a[0]}',{'W' if a[1] == W else js(a[1])},{a[2]},{a[3]}]"
    lines = ['  ' + ','.join(row(a) for a in acts[i:i + 4]) + ',' for i in range(0, len(acts), 4)]
    head = 'const ACTIVITIES = [\n'
    start = text.index(head) + len(head)
    end = text.index('];', start)
    return text[:start] + '\n'.join(lines) + '\n' + text[end:]


def km_text(meters):
    return '0' if not meters else ('%.2f' % (meters / 1000)).rstrip('0').rstrip('.')


def detail_keys(text):
    return set(re.findall(r"^\s*'(\d{4}-\d\d-\d\d\|\w+)':", text, re.M))


def add_to_details(text, extras):
    """Add fields (hr, kcal, ex) to existing one-line entries that don't have them yet (multi-line entries are left alone)."""
    for k, v in extras.items():
        m = re.search(r"^  '" + re.escape(k) + r"': \{ (.*) \},$", text, re.M)
        add = {f: x for f, x in v.items() if m and not re.search(rf'\b{f}:', m.group(1))}
        if add:
            text = text[:m.start(1)] + ''.join(f'{f}: {js(x)}, ' for f, x in add.items()) + text[m.start(1):]
    return text


def render_details(text, new):
    head = 'const DETAILS = {\n'
    i = text.index(head) + len(head)
    lines = ''.join(f"  '{k}': {js(v)},\n" for k, v in sorted(new.items(), reverse=True))
    return text[:i] + lines + text[i:]


BODY_RE = re.compile(r'^\s*(\w+): (null|[\d.]+|\{.*?\})', re.M)
BODY_TEMPLATE = """// Body and recovery snapshot from Garmin, written daily by sync.py. null = no data yet: the page shows "—", never a guess.
// value: number shown; date: day it was measured; note: how it was computed.
const BODY = {{
  vo2max: {vo2max},
  restingHr: {restingHr},
  weight: {weight},
  bodyFat: {bodyFat}, // Garmin Index S2; a weight-only weigh-in sends 0, so this is the last full weigh-in
  muscle: {muscle}, // same weigh-in as bodyFat
  height: {height}, // m, given by Philippe
  sleep: {sleep}, // wake date of the last night
}};
// One weigh-in per day for the trend charts, oldest first: [date, kg, body fat %, muscle kg]; null = weight-only weigh-in
const WEIGHINS = [
{weighins}];
// Garmin VO2 max estimates for the trend chart, oldest first: [date, value]; a row only on days Garmin recomputed it
const VO2 = [
{vo2}];
"""
WEIGHINS_RE = re.compile(r'const WEIGHINS = \[\n(.*?)\];', re.S)
VO2_RE = re.compile(r"\['(\d{4}-\d\d-\d\d)', ([\d.]+)\]")


def render_body(old_text, values):
    """values: key -> dict, or None to keep the current value; 'weighins': daily rows (none = keep the old list);
    'vo2': the latest [date, value] estimate, added to the VO2 history already in old_text (same day replaces)."""
    old = dict(BODY_RE.findall(old_text))
    keys = ['vo2max', 'restingHr', 'weight', 'bodyFat', 'muscle', 'height', 'sleep']
    rows = ''.join(f'  {js(r)},\n' for r in values.get('weighins') or [])
    if not rows:
        m = WEIGHINS_RE.search(old_text)
        rows = m.group(1) if m else ''
    i = old_text.find('const VO2 = [')
    hist = {d: num(x) for d, x in VO2_RE.findall(old_text[i:])} if i >= 0 else {}
    if values.get('vo2'):
        hist[values['vo2'][0]] = values['vo2'][1]
    vo2 = ''.join(f'  {js([d, x])},\n' for d, x in sorted(hist.items()))
    return BODY_TEMPLATE.format(weighins=rows, vo2=vo2, **{k: js(values[k]) if values.get(k) else old.get(k, 'null') for k in keys})


def daily_weighins(weighs):
    """One row per day, oldest first: [date, kg, body fat %, muscle kg]. Fat and muscle stay null on weight-only
    weigh-ins (the scale then sends 0). Weights typed in the Garmin profile are settings, not measurements."""
    days = {}
    for m in weighs:  # oldest first, so the day's last weigh-in wins
        if m.get('sourceType') == 'USER_SETTING' or not m.get('weight'):
            continue
        d = days.setdefault(m['calendarDate'], [m['calendarDate'], None, None, None])
        d[1] = num(m['weight'] / 1000)
        if (m.get('bodyFat') or 0) > 0 and (m.get('muscleMass') or 0) > 0:
            d[2], d[3] = num(m['bodyFat']), num(m['muscleMass'] / 1000)
    return sorted(days.values())


# ---------- merge rules ----------

def already_there(acts, date, sport, secs):
    """Garmin and Hevy log the same gym session, so one strength entry per day; other sports match on duration."""
    if sport == W:
        return any(a[0] == date and a[1] == W for a in acts)
    return any(a[0] == date and a[1] == sport and abs(a[2] - secs) <= 60 for a in acts)


def garmin_is_new(seen, bootstrap, acts, activity_id, date, sport, secs):
    """A Garmin session is known by its id, so a cropped run is not added twice and two runs a day both count.
    Before the first saved id list (bootstrap), fall back to date, sport and duration against the site's data."""
    if activity_id in seen:
        return False
    seen.add(activity_id)
    return not (bootstrap and already_there(acts, date, sport, secs))


def hevy_ex(workout):
    """[exercise, working sets, top kg, best reps at that kg], [exercise, sets, null, reps] or [exercise, 'N min']."""
    rows = []
    for e in workout.get('exercises', []):
        sets = [s for s in e.get('sets', []) if s.get('type') != 'warmup']
        weights = [s['weight_kg'] for s in sets if s.get('weight_kg')]
        if weights:
            top = max(weights)
            rows.append([e['title'], len(sets), num(top), max(s.get('reps') or 0 for s in sets if s.get('weight_kg') == top)])
        elif any(s.get('reps') for s in sets):
            rows.append([e['title'], len(sets), None, max(s.get('reps') or 0 for s in sets)])
        elif sum(s.get('duration_seconds') or 0 for s in sets) >= 60:
            rows.append([e['title'], f"{round(sum(s.get('duration_seconds') or 0 for s in sets) / 60)} min"])
    return rows


def sport_of(type_key):
    if type_key in SPORTS:
        return SPORTS[type_key]
    return 'Swim' if 'swim' in type_key else ''.join(w.capitalize() for w in type_key.split('_'))


# ---------- sources ----------

def garmin():
    from garminconnect import Garmin
    g = Garmin()
    g.login(str(TOKENS))
    return g


def hevy_workouts(since):
    import requests
    key, out, page = HEVY_KEY.read_text().strip(), [], 1
    while True:
        r = requests.get('https://api.hevyapp.com/v1/workouts', params={'page': page, 'pageSize': 10},
                         headers={'api-key': key}, timeout=30)
        r.raise_for_status()
        j = r.json()
        ws = j.get('workouts', [])
        for w in ws:
            w['_date'] = dt.datetime.fromisoformat(w['start_time']).astimezone(TZ).date().isoformat()
        out += [w for w in ws if w['_date'] >= since]
        if not ws or page >= j.get('page_count', 1) or min(w['_date'] for w in ws) < since:
            return out
        page += 1


def collect(g, acts, keys, today, seen):
    since = (today - dt.timedelta(days=LOOKBACK_DAYS)).isoformat()
    new, details, extras = [], {}, {}
    bootstrap, seen = seen is None, set(seen or ())

    for w in hevy_workouts(since):
        secs = round((dt.datetime.fromisoformat(w['end_time']) - dt.datetime.fromisoformat(w['start_time'])).total_seconds())
        key, ex = f"{w['_date']}|{W}", hevy_ex(w)
        if already_there(acts + new, w['_date'], W, secs):
            # Hevy saved after the watch's session was published: add its exercises (add_to_details skips entries that have them)
            if ex and key in keys:
                extras[key] = {**extras.get(key, {}), 'ex': ex}
            elif ex and key not in details:
                details[key] = {'ex': ex}
            continue
        new.append((w['_date'], W, secs, '0'))
        if key not in keys and ex:
            details[key] = {'ex': ex}

    for a in g.get_activities_by_date(since, today.isoformat()):
        date, sport = a['startTimeLocal'][:10], sport_of(a['activityType']['typeKey'])
        secs, key = round(a['duration']), f'{date}|{sport}'
        if not garmin_is_new(seen, bootstrap, acts, str(a['activityId']), date, sport, secs):
            continue
        hr = [round(a['averageHR']), round(a['maxHR'])] if a.get('averageHR') and a.get('maxHR') else None
        watch = {**({'hr': hr} if hr else {}), **({'kcal': round(a['calories'])} if a.get('calories') else {})}
        if sport == W and (date, W) in [(n[0], n[1]) for n in new]:
            # Hevy already added today's gym session in this run: add the watch's heart rate and calories to it
            if watch and key in keys:
                extras[key] = {**extras.get(key, {}), **watch}
            elif watch:  # also when Hevy had no exercises, so no detail entry yet
                details[key] = {**watch, **details.get(key, {})}
            continue
        if sport == W and already_there(acts, date, W, secs):
            # Gym session published on an earlier night (the watch synced late): add the watch's numbers to it
            if watch and key in keys:
                extras[key] = {**extras.get(key, {}), **watch}
            elif watch:
                details[key] = watch
            continue
        new.append((date, sport, secs, '0' if sport == W else km_text(a.get('distance'))))
        if key in keys or key in details:
            continue  # second same-sport session that day: the page shows details for the first one only
        d = {}
        if hr:
            d['hr'] = hr
        if sport != W and a.get('elevationGain') is not None:
            d['elev'] = round(a['elevationGain'])
        if sport == 'Run' and a.get('averageRunningCadenceInStepsPerMinute'):
            d['cadence'] = round(a['averageRunningCadenceInStepsPerMinute'])
        if a.get('avgPower'):
            d['power'] = round(a['avgPower'])
        if a.get('calories'):
            d['kcal'] = round(a['calories'])
        zones = sorted(g.get_activity_hr_in_timezones(a['activityId']) or [], key=lambda z: z['zoneNumber'])[:5]
        total = sum(z.get('secsInZone') or 0 for z in zones)
        if total and len(zones) == 5:
            d['zones'], d['zoneSrc'] = [round((z.get('secsInZone') or 0) * 100 / total) for z in zones], 'watch'
        if d:
            details[key] = d
    return new, details, extras, seen


def body_values(g, today):
    v = {}
    ts = g.get_training_status(today.isoformat()) or {}
    vo2 = ((ts.get('mostRecentVO2Max') or {}).get('generic') or {})
    vo2_value = vo2.get('vo2MaxPreciseValue') or vo2.get('vo2MaxValue')  # precise = 42.5 where the plain value says 42.0
    if vo2_value:
        vo2_date = vo2.get('calendarDate', today.isoformat())
        v['vo2max'] = {'value': num(vo2_value), 'date': vo2_date, 'note': 'Garmin running estimate'}
        v['vo2'] = [vo2_date, num(vo2_value)]

    rhr = []
    for i in range(21):  # mean of the last 14 days that have a value
        day = (today - dt.timedelta(days=i)).isoformat()
        m = ((g.get_rhr_day(day) or {}).get('allMetrics') or {}).get('metricsMap', {}).get('WELLNESS_RESTING_HEART_RATE') or []
        rhr += [x['value'] for x in m if x.get('value')]
        if len(rhr) >= 14:
            break
    if rhr:
        v['restingHr'] = {'value': round(sum(rhr[:14]) / len(rhr[:14])), 'date': today.isoformat(), 'note': '14-day average'}

    w = g.get_weigh_ins((today - dt.timedelta(days=365)).isoformat(), today.isoformat()) or {}
    weighs = sorted((m for d in w.get('dailyWeightSummaries', []) for m in d.get('allWeightMetrics', [])
                     if m.get('sourceType') != 'USER_SETTING'),  # a weight typed in the profile is not a weigh-in
                    key=lambda m: m.get('timestampGMT') or m.get('date') or 0)
    v['weighins'] = daily_weighins(weighs)
    if weighs:
        last = weighs[-1]
        v['weight'] = {'value': num(last['weight'] / 1000), 'date': last['calendarDate'], 'note': 'last weigh-in'}
    month_ago = (today - dt.timedelta(days=30)).isoformat()
    full = [m for m in weighs if (m.get('bodyFat') or 0) > 0 and (m.get('muscleMass') or 0) > 0 and m['calendarDate'] >= month_ago]
    if full:
        f = full[-1]
        v['bodyFat'] = {'value': num(f['bodyFat']), 'date': f['calendarDate'], 'note': 'last full weigh-in'}
        v['muscle'] = {'value': num(f['muscleMass'] / 1000), 'date': f['calendarDate'], 'note': 'last full weigh-in'}

    for day in (today, today - dt.timedelta(days=1)):  # last night's sleep may not be synced yet
        s = (g.get_sleep_data(day.isoformat()) or {}).get('dailySleepDTO') or {}
        if s.get('sleepTimeSeconds'):
            score = ((s.get('sleepScores') or {}).get('overall') or {}).get('value')
            v['sleep'] = {'minutes': round(s['sleepTimeSeconds'] / 60), 'score': score, 'date': s.get('calendarDate', day.isoformat())}
            break
    return v


# ---------- main ----------

def git(*args):
    return subprocess.run(['git', '-C', str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def main(dry_run):
    today = dt.datetime.now(TZ).date()
    if not dry_run:
        git('pull', '-q', '--rebase', '--autostash')  # replays a commit whose push failed on top of newer ones
    act_text, act_crlf = read('activities.js')
    det_text, det_crlf = read('details.js')
    body_text, body_crlf = read('body.js')
    acts, keys = parse_activities(act_text), detail_keys(det_text)

    g = garmin()
    seen = set(json.loads(SEEN.read_text())) if SEEN.exists() else None
    new, details, extras, seen = collect(g, acts, keys, today, seen)
    out = {'activities.js': (render_activities(act_text, acts + new) if new else act_text, act_crlf),
           'details.js': (render_details(add_to_details(det_text, extras), details), det_crlf),
           'body.js': (render_body(body_text, body_values(g, today)), body_crlf)}

    # Check before writing: every session kept, sorted, and every new detail matches a session
    after = parse_activities(out['activities.js'][0])
    assert len(after) == len(acts) + len(new), 'activity count'
    assert [a[0] for a in after] == sorted((a[0] for a in after), reverse=True), 'activities not sorted'
    assert all(any(f'{a[0]}|{a[1]}' == k for a in after) for k in details), 'detail without a session'
    assert len(BODY_RE.findall(out['body.js'][0])) == 7, 'body.js keys'

    print(f'{today}: {len(new)} new session(s): {new or "-"}; {len(details)} detail(s); late watch/Hevy data checked for {list(extras) or "-"}')
    changed = [n for n, (t, _) in out.items() if t != read(n)[0]]
    print('changed:', changed or 'nothing')
    if dry_run:
        print('details:', details)
        print(out['body.js'][0])
        return
    for n, (t, crlf) in out.items():
        write(n, t, crlf)
    # Save the handled ids as soon as the files hold those sessions: if git fails below, the next run
    # commits the files and must not add the same Garmin sessions a second time
    SEEN.write_text(json.dumps(sorted(seen)))
    git('add', *out)
    # Ask git, not the files on disk: a run that wrote but failed to commit must be committed next time
    if subprocess.run(['git', '-C', str(ROOT), 'diff', '--cached', '--quiet']).returncode != 0:
        git('commit', '-q', '-m', f'data: sync training {today}')
    git('push', '-q', 'origin', 'HEAD:main')  # every run, so a push that failed before is retried
    print('pushed', git('rev-parse', '--short', 'HEAD').strip())


def login():
    from getpass import getpass
    from garminconnect import Garmin
    g = Garmin(input('Garmin email: '), getpass('Garmin password: '), prompt_mfa=lambda: input('MFA code: '))
    TOKENS.mkdir(mode=0o700, exist_ok=True)
    g.login(str(TOKENS))
    print('Logged in; tokens saved in', TOKENS)


def self_test():
    text, _ = read('activities.js')
    acts = parse_activities(text)
    assert acts and render_activities(render_activities(text, acts), acts) == render_activities(text, acts), 'stable render'
    try:
        parse_activities("const ACTIVITIES = [\n  ['2026-12-01',W,60,0],[\"2026-12-02\",'Run',60,1],\n];")
        raise SystemExit('a row in another format must stop the sync')
    except AssertionError:
        pass
    late = ('2026-11-26', 'Run', 1800, km_text(4012))
    assert late[3] == '4.01' and km_text(5000) == '5' and km_text(None) == '0'
    out = parse_activities(render_activities(text, acts + [late]))
    assert len(out) == len(acts) + 1 and out.index(late) < [a[0] for a in out].index('2026-11-25'), 'late session lands at its date'
    assert already_there([('2026-12-04', W, 2600, '0')], '2026-12-04', W, 3600), 'one gym session per day'
    assert already_there([('2026-12-05', 'Run', 1938, '5.01')], '2026-12-05', 'Run', 1990)
    assert not already_there([('2026-12-05', 'Run', 1938, '5.01')], '2026-12-05', 'Run', 3000), 'second run that day is new'
    old = [('2026-12-05', 'Run', 1938, '5.01')]
    assert not garmin_is_new({'1'}, False, old, '1', '2026-12-05', 'Run', 1700), 'cropped run (same id) is not added again'
    seen = set()
    assert garmin_is_new(seen, False, [], '2', '2026-12-06', 'Run', 1800) and garmin_is_new(seen, False, [], '3', '2026-12-06', 'Run', 1810), 'two runs a day'
    assert not garmin_is_new(seen, False, [], '2', '2026-12-06', 'Run', 1800) and seen == {'2', '3'}
    assert not garmin_is_new(set(), True, old, '9', '2026-12-05', 'Run', 1940), 'first run: known by duration'
    w = {'exercises': [{'title': "Pull'up", 'sets': [{'type': 'warmup', 'weight_kg': 50, 'reps': 20},
                                                    {'type': 'normal', 'weight_kg': 40, 'reps': 10}, {'type': 'normal', 'weight_kg': 45, 'reps': 8},
                                                    {'type': 'normal', 'weight_kg': 45, 'reps': 9}]},
                       {'title': 'Plank', 'sets': [{'type': 'normal', 'duration_seconds': 90}]},
                       {'title': 'Dips', 'sets': [{'type': 'normal', 'reps': 12}]}]}
    assert hevy_ex(w) == [["Pull'up", 3, 45, 9], ['Plank', '2 min'], ['Dips', 1, None, 12]], hevy_ex(w)
    assert js(hevy_ex(w)[0]) == "['Pull\\'up', 3, 45, 9]"
    assert sport_of('running') == 'Run' and sport_of('open_water_swimming') == 'Swim' and sport_of('yoga') == 'Yoga'
    body, _ = read('body.js')
    kept = render_body(body, {'sleep': {'minutes': 400, 'score': 70, 'date': '2026-12-06'}})
    assert "sleep: { minutes: 400, score: 70, date: '2026-12-06' }" in kept and len(BODY_RE.findall(kept)) == 7
    assert dict(BODY_RE.findall(kept))['weight'] == dict(BODY_RE.findall(body))['weight'], 'missing source keeps the old value'
    wi = daily_weighins([{'calendarDate': '2026-12-03', 'weight': 71900, 'sourceType': 'USER_SETTING'},
                         {'calendarDate': '2026-12-03', 'weight': 73660, 'bodyFat': 21.4, 'muscleMass': 32470},
                         {'calendarDate': '2026-12-05', 'weight': 71739, 'bodyFat': 20.2, 'muscleMass': 32000},
                         {'calendarDate': '2026-12-05', 'weight': 72199, 'bodyFat': 0.0, 'muscleMass': 0},
                         {'calendarDate': '2026-08-22', 'weight': 71700}])
    assert wi == [['2026-08-22', 71.7, None, None], ['2026-12-03', 73.7, 21.4, 32.5], ['2026-12-05', 72.2, 20.2, 32]], wi
    with_rows = render_body(body, {'weighins': wi})
    assert "  ['2026-12-05', 72.2, 20.2, 32],\n];" in with_rows and len(BODY_RE.findall(with_rows)) == 7
    assert WEIGHINS_RE.search(render_body(with_rows, {})).group(1) == WEIGHINS_RE.search(with_rows).group(1), 'no weigh-ins keeps the old list'
    v2 = render_body(render_body(with_rows, {'vo2': ['2099-01-02', 44.1]}), {'vo2': ['2099-01-01', 43]})
    assert "  ['2099-01-01', 43],\n  ['2099-01-02', 44.1],\n];" in v2 and "['2099-01-02', 44.1]" in render_body(v2, {}), 'VO2 history kept and sorted'
    assert render_body(v2, {'vo2': ['2099-01-02', 44.3]}).count("'2099-01-02'") == 1, 'one VO2 row per day'
    assert len(BODY_RE.findall(v2)) == 7, 'VO2 rows are not read as BODY keys'
    det, _ = read('details.js')
    assert "'2099-01-01|Run': { hr: [150, 170] }," in render_details(det, {'2099-01-01|Run': {'hr': [150, 170]}})
    gym = "const DETAILS = {\n  '2026-12-06|WeightTraining': { ex: [['Dip', 3, 54, 12]] },\n  '2026-12-05|Run': { hr: [166, 181] },\n};\n"
    late = add_to_details(gym, {'2026-12-06|WeightTraining': {'hr': [120, 150], 'kcal': 300}, '2026-12-05|Run': {'hr': [1, 2]}})
    assert "'2026-12-06|WeightTraining': { hr: [120, 150], kcal: 300, ex: [['Dip', 3, 54, 12]] }," in late, late
    assert "'2026-12-05|Run': { hr: [166, 181] }," in late, 'an entry with hr is not touched'
    assert add_to_details(late, {'2026-12-06|WeightTraining': {'hr': [9, 9]}}) == late, 'added only once'
    watch_only = "const DETAILS = {\n  '2026-12-08|WeightTraining': { hr: [110, 140], kcal: 250 },\n};\n"
    hevy_late = add_to_details(watch_only, {'2026-12-08|WeightTraining': {'ex': [['Dip', 3, 54, 12]]}})
    assert "'2026-12-08|WeightTraining': { ex: [['Dip', 3, 54, 12]], hr: [110, 140], kcal: 250 }," in hevy_late, hevy_late
    assert add_to_details(hevy_late, {'2026-12-08|WeightTraining': {'ex': [['Row', 1, 1, 1]]}}) == hevy_late, 'exercises added only once'
    print('self-test ok')


if __name__ == '__main__':
    arg = sys.argv[1] if len(sys.argv) > 1 else ''
    {'--login': login, '--self-test': self_test}.get(arg, lambda: main(arg == '--dry-run'))()
