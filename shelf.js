// Books, films and series, used by index.html (covers), now.html (titles) and shelf.html (full list). Edit here only.
// type: 'book' | 'film' | 'series'; by: author, director or creator
// status: 'now' (reading/watching), the year finished, or 'seen' (finished, year not known)
// rank: place in my top for that type (1 = favourite); rating: 1-5 once finished
// cover: Open Library cover id (books) or an image URL (series posters: static.tvmaze.com, film posters: upload.wikimedia.org); no cover = title tile
const SHELF = [
  { type: 'book', title: "L'art subtil de s'en foutre", by: 'Mark Manson', cover: 13225684, status: 'now' },
  { type: 'book', title: 'Des fleurs pour Algernon', by: 'Daniel Keyes', cover: 12947693, status: 'now' },
  { type: 'book', title: 'Bigger Leaner Stronger', by: 'Michael Matthews', cover: 10656236, status: 'now' },
  { type: 'series', title: 'Shameless', by: 'John Wells', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/486/1215661.jpg', status: 'now' },
  { type: 'series', title: 'Vikings', rating: 5, by: 'Michael Hirst', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/286/715906.jpg', status: 'seen', rank: 1 },
  { type: 'series', title: 'The Last Kingdom', rating: 5, by: 'Stephen Butchard', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/353/883061.jpg', status: 'seen', rank: 2 },
  { type: 'series', title: 'The 100', rating: 4, by: 'Jason Rothenberg', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/477/1194981.jpg', status: 'seen', rank: 3 },
  { type: 'film', title: 'The Hunger Games (the saga)', rating: 5, by: 'Gary Ross, Francis Lawrence', cover: 'https://upload.wikimedia.org/wikipedia/en/4/42/HungerGamesPoster.jpg', status: 'seen', rank: 1 },
  { type: 'film', title: 'The Last Kingdom: Seven Kings Must Die', rating: 5, by: 'Edward Bazalgette', cover: 'https://upload.wikimedia.org/wikipedia/en/1/15/Last_kingdom_seven_kings_must_die.png', status: 'seen', rank: 2 },
  { type: 'film', title: 'Les Gardiens de la Galaxie', rating: 5, by: 'James Gunn', cover: 'https://upload.wikimedia.org/wikipedia/en/3/33/Guardians_of_the_Galaxy_%28film%29_poster.jpg', status: 'seen', rank: 3 },
  { type: 'book', title: 'Un avion sans elle', rating: 5, by: 'Michel Bussi', cover: 13188959, status: 'seen', rank: 1 },
  { type: 'book', title: 'CHERUB: Brigands M.C.', rating: 5, by: 'Robert Muchamore', cover: 9681785, status: 'seen', rank: 2 }, // 'Vandale' in French; English title because no French cover exists
  { type: 'book', title: "La Guerre des clans : Retour à l'état sauvage", rating: 3, by: 'Erin Hunter', cover: 10313403, status: 'seen', rank: 3 },
];
// When the tops were last reviewed; change it when you reorder them
const TOPS_AS_OF = 'December 2026';
const KINDS = { book: ['Books', 'Reading', '📖'], film: ['Films', 'Watching', '🎬'], series: ['Series', 'Watching', '📺'] };
const current = SHELF.filter(s => s.status === 'now');
const coverImg = s => !s.cover ? `<span class="tile">${s.title}</span>`
  : `<img src="${typeof s.cover === 'number' ? `https://covers.openlibrary.org/b/id/${s.cover}-M.jpg` : s.cover}" alt="${s.title}, ${s.by}" loading="lazy">`;
console.assert(SHELF.every(s => KINDS[s.type] && (s.status === 'now' || s.status === 'seen' || Number.isInteger(s.status))), 'shelf: bad type or status');
