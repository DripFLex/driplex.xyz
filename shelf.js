// Books, films and series, used by index.html (covers), now.html (titles) and shelf.html (full list). Edit here only.
// type: 'book' | 'film' | 'series'; by: author, director or creator
// status: 'now' (reading/watching), the year finished, or 'seen' (finished, year not known)
// rank: place in my top for that type (1 = favourite); rating: 1-5 once finished
// cover: Open Library cover id (books) or an image URL (series posters: static.tvmaze.com); no cover = title tile
const SHELF = [
  { type: 'book', title: "L'art subtil de s'en foutre", by: 'Mark Manson', cover: 13225684, status: 'now' },
  { type: 'book', title: 'Des fleurs pour Algernon', by: 'Daniel Keyes', cover: 12947693, status: 'now' },
  { type: 'series', title: 'Vikings', by: 'Michael Hirst', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/286/715906.jpg', status: 'seen', rank: 1 },
  { type: 'series', title: 'The Last Kingdom', by: 'Stephen Butchard', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/353/883061.jpg', status: 'seen', rank: 2 },
  { type: 'series', title: 'The 100', by: 'Jason Rothenberg', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/477/1194981.jpg', status: 'seen', rank: 3 },
];
const KINDS = { book: ['Books', 'Reading', '📖'], film: ['Films', 'Watching', '🎬'], series: ['Series', 'Watching', '📺'] };
const current = SHELF.filter(s => s.status === 'now');
const coverImg = s => !s.cover ? `<span class="tile">${s.title}</span>`
  : `<img src="${typeof s.cover === 'number' ? `https://covers.openlibrary.org/b/id/${s.cover}-M.jpg` : s.cover}" alt="${s.title}, ${s.by}" loading="lazy">`;
console.assert(SHELF.every(s => KINDS[s.type] && (s.status === 'now' || s.status === 'seen' || Number.isInteger(s.status))), 'shelf: bad type or status');
