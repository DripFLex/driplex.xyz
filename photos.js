// Photo albums, used by photos.html (grid by year) and map.html (stacks + visited countries).
// Image files live in photos/ on the server only (git-ignored); strip GPS/EXIF before adding one.
// country: ISO 3166 numeric code, as in data/countries-110m.json
const ALBUMS = [
  { year: 2026, title: 'Namur', where: 'Belgium', country: '056', at: [50.4674, 4.8718], photos: [
    ['namur-1.jpg', 'Two friends in sunglasses at a student party'], ['namur-2.jpg', 'Four friends at night in the street'],
    ['namur-3.jpg', 'Four friends outside a bar at night'], ['namur-4.jpg', 'Three friends at a party'],
    ['namur-5.jpg', 'Two friends in front of a stone wall'],
  ] },
  { year: 2026, title: 'Lac du Mont-Cenis', where: 'Alps, France · on the road to Turin', country: '250', at: [45.2386, 6.9245], photos: [
    ['mont-cenis.jpg', 'Friends looking over the Lac du Mont-Cenis'],
  ] },
];
// Album anchor on photos.html; map.html links to it, so both must use this one rule
const slug = t => t.toLowerCase().replace(/\W+/g, '-');
