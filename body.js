// Body and recovery snapshot from Garmin (via athletedata). null = no data yet: the page shows "—", never a guess.
// value: number shown; date: day it was measured; note: how it was computed.
const BODY = {
  vo2max: { value: 41, date: '2026-11-28', note: 'Garmin running estimate' },
  restingHr: { value: 64, date: '2026-12-03', note: '14-day average' },
  weight: { value: 73.7, date: '2026-12-03', note: 'last weigh-in' },
  bodyFat: { value: 21.4, date: '2026-12-03', note: 'last weigh-in' }, // needs a body-composition scale (Garmin Index S2 or Withings)
  muscle: { value: 32.5, date: '2026-12-03', note: 'last weigh-in' }, // same
  ffmi: null, // computed on the page from weight, body fat and height
  height: 1.75, // m, given by Philippe
  sleep: { minutes: 500, score: 43, date: '2026-12-03' }, // wake date of the last night
};
