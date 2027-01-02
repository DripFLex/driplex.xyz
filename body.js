// Body and recovery snapshot from Garmin, written daily by sync.py. null = no data yet: the page shows "—", never a guess.
// value: number shown; date: day it was measured; note: how it was computed.
const BODY = {
  vo2max: { value: 42.3, date: '2026-12-29', note: 'Garmin running estimate' },
  restingHr: { value: 60, date: '2027-01-02', note: '14-day average' },
  weight: { value: 73.3, date: '2027-01-02', note: 'last weigh-in' },
  bodyFat: { value: 21.1, date: '2027-01-02', note: 'last full weigh-in' }, // Garmin Index S2; a weight-only weigh-in sends 0, so this is the last full weigh-in
  muscle: { value: 32.4, date: '2027-01-02', note: 'last full weigh-in' }, // same weigh-in as bodyFat
  height: 1.75, // m, given by Philippe
  sleep: { minutes: 492, score: 86, date: '2027-01-02' }, // wake date of the last night
};
// One weigh-in per day for the trend charts, oldest first: [date, kg, body fat %, muscle kg]; null = weight-only weigh-in
const WEIGHINS = [
  ['2026-08-22', 71.7, null, null],
  ['2026-08-25', 71.8, null, null],
  ['2026-09-02', 71.4, null, null],
  ['2026-09-08', 71.4, null, null],
  ['2026-09-12', 70.1, null, null],
  ['2026-09-24', 71, null, null],
  ['2026-10-14', 73.7, null, null],
  ['2026-10-15', 72.8, null, null],
  ['2026-10-17', 71.9, null, null],
  ['2026-12-03', 73.4, 21.6, 32.4],
  ['2026-12-04', 73.5, 21.2, 32.4],
  ['2026-12-05', 72.2, 20.2, 32],
  ['2026-12-06', 72.6, 20.3, 32.2],
  ['2026-12-07', 74.6, 20.4, 32.7],
  ['2026-12-08', 72.9, 21.1, 32.3],
  ['2026-12-09', 73.1, 21, 32.3],
  ['2026-12-10', 73, 21.6, 32.3],
  ['2026-12-11', 72.9, 21.4, 32.3],
  ['2026-12-12', 72.8, 21.3, 32.3],
  ['2026-12-13', 73, 20.8, 32.3],
  ['2026-12-14', 74, 20.5, 32.6],
  ['2026-12-15', 73.2, 21.5, 32.4],
  ['2026-12-16', 73.2, 21.1, 32.4],
  ['2026-12-17', 73.1, 20.5, 32.3],
  ['2026-12-18', 74.5, 20.3, 32.7],
  ['2026-12-19', 73.2, 21.1, 32.4],
  ['2026-12-20', 73.7, 20.9, 32.5],
  ['2026-12-21', 73.2, 21, 32.4],
  ['2026-12-22', 73.3, 21.1, 32.4],
  ['2026-12-23', 73.1, 21.5, 32.3],
  ['2026-12-24', 73, 21.3, 32.3],
  ['2026-12-25', 73.5, 20.5, 32.4],
  ['2026-12-26', 73.3, 21.1, 32.4],
  ['2026-12-27', 73, 20.6, 32.3],
  ['2026-12-28', 73.9, 20.9, 32.5],
  ['2026-12-29', 73.7, 20.9, 32.5],
  ['2026-12-30', 73.6, 20.3, 32.5],
  ['2027-01-02', 73.3, 21.1, 32.4],
];
// Garmin VO2 max estimates for the trend chart, oldest first: [date, value]; a row only on days Garmin recomputed it
const VO2 = [
  ['2026-09-12', 42.8],
  ['2026-09-17', 42.9],
  ['2026-10-14', 42.3],
  ['2026-10-17', 41.5],
  ['2026-10-21', 40.8],
  ['2026-10-24', 40.6],
  ['2026-10-29', 40.7],
  ['2026-11-04', 40.8],
  ['2026-11-07', 41.1],
  ['2026-11-28', 41.4],
  ['2026-12-05', 42.5],
  ['2026-12-12', 42.4],
  ['2026-12-16', 42.3],
  ['2026-12-19', 42.7],
  ['2026-12-23', 42.3],
  ['2026-12-26', 42.4],
  ['2026-12-29', 42.3],
];
