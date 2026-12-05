// Next race, shown on Home and Training. Edit the race here. Needs activities.js (ACTIVITIES, fmtDate) loaded first.
const RACE = { name: 'Namur half marathon', date: '2027-04-03', km: 21.1, goal: 'under 2h30' };

// Countdown, longest run so far against the race distance, and running volume of the last 4 weeks; '' once the race is past
const raceCard = (today = new Date().toLocaleDateString('en-CA')) => {
  const days = Math.round((new Date(RACE.date + 'T12:00') - new Date(today + 'T12:00')) / 864e5);
  if (days < 0) return '';
  const runs = ACTIVITIES.filter(a => a[1] === 'Run');
  const longest = Math.max(0, ...runs.map(a => a[3]));
  const from = new Date(new Date(today + 'T12:00') - 27 * 864e5).toLocaleDateString('en-CA');
  const recent = runs.filter(a => a[0] >= from && a[0] <= today), km4 = recent.reduce((s, a) => s + a[3], 0);
  return `<div class="race"><div class="race-row"><span class="label">Next race</span><span>${fmtDate(RACE.date)}</span></div>
    <div class="race-main"><b>${days ? days + (days === 1 ? ' day' : ' days') : 'Race day'}</b><span>${RACE.name} · ${RACE.goal}</span></div>
    <div class="race-bar" role="img" aria-label="Longest run ${longest.toFixed(1)} of ${RACE.km} km"><i style="width:${Math.min(100, longest / RACE.km * 100)}%"></i></div>
    <div class="race-row"><span>Longest run ${longest.toFixed(1)} / ${RACE.km} km</span><span>Last 4 weeks · ${km4.toFixed(1)} km in ${recent.length} run${recent.length === 1 ? '' : 's'}</span></div></div>`;
};
console.assert(raceCard('2027-04-04') === '' && raceCard('2027-04-02').includes('1 day') && raceCard('2027-04-03').includes('Race day'), 'raceCard countdown');
