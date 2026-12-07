// Goals and side quests, shown on Home and Stuff. Edit them here only.
// Needs race.js (RACE) and shelf.js (SHELF) loaded first: the race goal and the books count come from there.
const GOALS = [
  ['Run more', `${RACE.name} · ${RACE.goal}`], ['Lift regularly', 'Basic-Fit'], ['Get RHCSA certified', 'then RHCE and OpenShift'],
  ['Keep doing great work', ''], ['Travel', 'with someone, or solo'],
];
const QUESTS = [
  ['Build my own corner of the web', 'In progress'],
  ['Read more books', `${SHELF.filter(s => s.type === 'book' && s.status === 'now').length} in progress`],
  ['Reach Grandmaster in League of Legends', ''],
  ['Get RHCE certified', 'Red Hat Certified Engineer'], ['Get OpenShift certified', 'Red Hat OpenShift Administrator'],
  ['Run a marathon', ''], ['Finish a triathlon', ''],
  ['Road trip the Golden Circle', 'Iceland'], ['Get my own apartment', 'by June 2028'],
];
const goalRows = (list, check) => list.map(([t, d]) =>
  `<li><div><span class="t">${check ? '<span class="check">○</span>' : ''}${t}</span><span class="fill"></span><span class="d">${d}</span></div></li>`).join('');
for (const [id, list, check] of [['goallist', GOALS, false], ['questlist', QUESTS, true]]) {
  const el = document.getElementById(id); if (el) el.innerHTML = goalRows(list, check);
}
