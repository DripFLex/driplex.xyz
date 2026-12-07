// Books, films and series, used by index.html (covers), now.html (titles) and shelf.html (full list). Edit here only.
// type: 'book' | 'film' | 'series'; by: author, director or creator; status: 'now' (reading/watching) or the year finished
// rating: 1-5 once finished; cover: Open Library cover id (books) or an image URL (films, series); no cover = title tile
const SHELF = [
  { type: 'book', title: "L'art subtil de s'en foutre", by: 'Mark Manson', cover: 13225684, status: 'now' },
  { type: 'book', title: 'Des fleurs pour Algernon', by: 'Daniel Keyes', cover: 12947693, status: 'now' },
];
const KINDS = { book: ['Books', 'Reading', '📖'], film: ['Films', 'Watching', '🎬'], series: ['Series', 'Watching', '📺'] };
const current = SHELF.filter(s => s.status === 'now');
const coverImg = s => !s.cover ? `<span class="tile">${s.title}</span>`
  : `<img src="${typeof s.cover === 'number' ? `https://covers.openlibrary.org/b/id/${s.cover}-M.jpg` : s.cover}" alt="${s.title}, ${s.by}" loading="lazy">`;
console.assert(SHELF.every(s => KINDS[s.type] && (s.status === 'now' || Number.isInteger(s.status))), 'shelf: bad type or status');
