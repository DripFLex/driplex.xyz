// Body and recovery snapshot from Garmin, written daily by sync.py. null = no data yet: the page shows "—", never a guess.
// value: number shown; date: day it was measured; note: how it was computed.
const BODY = {
  vo2max: { value: 42, date: '2026-12-05', note: 'Garmin running estimate' },
  restingHr: { value: 62, date: '2026-12-07', note: '14-day average' },
  weight: { value: 72.4, date: '2026-12-07', note: 'last weigh-in' },
  bodyFat: { value: 20.6, date: '2026-12-07', note: 'last full weigh-in' }, // Garmin Index S2; a weight-only weigh-in sends 0, so this is the last full weigh-in
  muscle: { value: 32.2, date: '2026-12-07', note: 'last full weigh-in' }, // same weigh-in as bodyFat
  ffmi: null, // computed on the page from weight, body fat and height
  height: 1.75, // m, given by Philippe
  sleep: { minutes: 438, score: 76, date: '2026-12-07' }, // wake date of the last night
};
