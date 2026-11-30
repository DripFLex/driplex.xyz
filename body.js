// Body and recovery snapshot from Garmin (via athletedata). null = no data yet: the page shows "—", never a guess.
// value: number shown; date: day it was measured; note: how it was computed.
const BODY = {
  vo2max: { value: 41, date: '2026-11-28', note: 'Garmin running estimate' },
  restingHr: { value: 64, date: '2026-11-29', note: '14-day average' },
  weight: { value: 71.9, date: '2026-10-17', note: 'last weigh-in' },
  bodyFat: null, // needs a body-composition scale (Garmin Index S2 or Withings)
  muscle: null, // same
  ffmi: null, // computed on the page from weight, body fat and height
  height: 1.75, // m, given by Philippe
  sleep: { minutes: 289, score: 28, date: '2026-11-29' }, // wake date of the last night
};
