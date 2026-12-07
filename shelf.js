// Books, films and series, used by index.html (covers), now.html (titles) and shelf.html (full list). Edit here only.
// type: 'book' | 'film' | 'series'; by: author, director or creator
// status: 'now' (reading/watching), the year finished, or 'seen' (finished, year not known)
// rank: place in my top for that type (1 = favourite); rating: 1-5 once finished
// cover: Open Library cover id (books) or an image URL (series posters: static.tvmaze.com, film posters: upload.wikimedia.org); no cover = title tile
const SHELF = [
  { type: 'book', title: 'The Subtle Art of Not Giving a F*ck', by: 'Mark Manson', cover: 8231990, status: 'now' },
  { type: 'book', title: 'Flowers for Algernon', by: 'Daniel Keyes', cover: 14805253, status: 'now' },
  { type: 'series', title: 'Vikings', by: 'Michael Hirst', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/286/715906.jpg', status: 'seen', rank: 1 },
  { type: 'series', title: 'The Last Kingdom', by: 'Stephen Butchard', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/353/883061.jpg', status: 'seen', rank: 2 },
  { type: 'series', title: 'The 100', by: 'Jason Rothenberg', cover: 'https://static.tvmaze.com/uploads/images/medium_portrait/477/1194981.jpg', status: 'seen', rank: 3 },
  { type: 'film', title: 'The Hunger Games (the saga)', by: 'Gary Ross, Francis Lawrence', cover: 'https://upload.wikimedia.org/wikipedia/en/4/42/HungerGamesPoster.jpg', status: 'seen', rank: 1 },
  { type: 'film', title: 'The Last Kingdom: Seven Kings Must Die', by: 'Edward Bazalgette', cover: 'https://upload.wikimedia.org/wikipedia/en/1/15/Last_kingdom_seven_kings_must_die.png', status: 'seen', rank: 2 },
  { type: 'film', title: 'Guardians of the Galaxy', by: 'James Gunn', cover: 'https://upload.wikimedia.org/wikipedia/en/3/33/Guardians_of_the_Galaxy_%28film%29_poster.jpg', status: 'seen', rank: 3 },
  { type: 'book', title: 'After the Crash', by: 'Michel Bussi', cover: 11434233, status: 'seen', rank: 1 },
  { type: 'book', title: 'CHERUB: Brigands M.C.', by: 'Robert Muchamore', cover: 9681785, status: 'seen', rank: 2 }, // read in French as 'Vandale'
  { type: 'book', title: 'Warriors: Into the Wild', by: 'Erin Hunter', cover: 12720669, status: 'seen', rank: 3 },
];
const KINDS = { book: ['Books', 'Reading', '📖'], film: ['Films', 'Watching', '🎬'], series: ['Series', 'Watching', '📺'] };
const current = SHELF.filter(s => s.status === 'now');
const coverImg = s => !s.cover ? `<span class="tile">${s.title}</span>`
  : `<img src="${typeof s.cover === 'number' ? `https://covers.openlibrary.org/b/id/${s.cover}-M.jpg` : s.cover}" alt="${s.title}, ${s.by}" loading="lazy">`;
console.assert(SHELF.every(s => KINDS[s.type] && (s.status === 'now' || s.status === 'seen' || Number.isInteger(s.status))), 'shelf: bad type or status');
