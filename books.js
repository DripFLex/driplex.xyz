// Books, used by index.html (covers), now.html (titles) and books.html (full list). Edit here only.
// status: 'reading' or the year it was finished; rating 1-5 once finished; cover = Open Library cover id
const BOOKS = [
  { title: "L'art subtil de s'en foutre", author: 'Mark Manson', cover: 13225684, status: 'reading' },
  { title: 'Des fleurs pour Algernon', author: 'Daniel Keyes', cover: 12947693, status: 'reading' },
];
const reading = BOOKS.filter(b => b.status === 'reading');
const coverImg = b => `<img src="https://covers.openlibrary.org/b/id/${b.cover}-M.jpg" alt="${b.title}, ${b.author}" loading="lazy">`;
