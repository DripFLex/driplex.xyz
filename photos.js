// Photo albums, used by photos.html (grid by year) and map.html (stacks + visited countries).
// Image files live in photos/ on the server only (git-ignored); strip GPS/EXIF before adding one.
// note: optional line shown in the map's album panel
// country: ISO 3166 numeric code, as in data/countries-110m.json
const ALBUMS = [
  { year: 2025, title: 'Barcelona', where: 'July · Spain', country: '724', at: [41.3830, 2.1770], photos: [
    ['barcelona-1.jpg', 'A narrow street in the old town, balconies full of plants'],
  ] },
  { year: 2024, title: 'Lac du Mont-Cenis', where: 'September · Alps, France · on the road to Turin', country: '250', at: [45.2386, 6.9245], note: 'Quick stop at a stylish spot with the boys, on the way to Turin.', photos: [
    ['mont-cenis.jpg', 'Friends looking over the Lac du Mont-Cenis'],
    ['mont-cenis-2.jpg', 'The Lac du Mont-Cenis and its small ponds under a cloudy blue sky'],
    ['mont-cenis-3.jpg', 'The road along the lake, mountains in the clouds'],
    ['mont-cenis-4.jpg', 'Turquoise lake water and the mountain slope behind it'],
  ] },
  { year: 2024, title: 'Turin', where: 'September · Italy', country: '380', at: [45.0703, 7.6869], note: '#tourist', photos: [
    ['turin-3.jpg', 'Equestrian statue on Piazza San Carlo'],
    ['turin-4.jpg', 'The Chiesa di San Massimo at night'],
    ['turin-1.jpg', 'A busy crossroads under a bright cloudy sky'],
    ['turin-2.jpg', 'A quiet street at night, a palace lit up behind'],
  ] },
];
// Album anchor on photos.html (photos.html#turin links straight to an album)
const slug = t => t.toLowerCase().replace(/\W+/g, '-');
