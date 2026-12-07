// Shared sidebar + theme toggle (dark by default)
const root = document.documentElement;

const I = d => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const links = [
  ['index.html', 'HOME', '<path d="M3 10 12 3l9 7v11h-6v-7H9v7H3z"/>'],
  ['about.html', 'ABOUT', '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>'],
  ['now.html', 'NOW', '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'],
  ['blog.html', 'LOGBOOK', '<path d="M4 20h4L20 8l-4-4L4 16z"/><path d="M14 6l4 4"/>'],
  ['photos.html', 'PHOTOS', '<rect x="3" y="6" width="18" height="14" rx="2"/><circle cx="12" cy="13" r="3.5"/><path d="M8 6l2-3h4l2 3"/>'],
  ['map.html', 'MAP', '<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/><path d="M9 3v15M15 6v15"/>'],
  ['shelf.html', 'SHELF', '<path d="M3 5h6a3 3 0 0 1 3 3v12a2 2 0 0 0-2-2H3z"/><path d="M21 5h-6a3 3 0 0 0-3 3v12a2 2 0 0 1 2-2h7z"/>'],
  ['training.html', 'TRAINING', '<path d="M6 7v10M18 7v10M3 10v4M21 10v4M6 12h12"/>'],
  ['stuff.html', 'STUFF', '<path d="M12 3 3 8v8l9 5 9-5V8z"/><path d="M3 8l9 5 9-5M12 13v8"/>'],
];
const here = location.pathname.split('/').pop() || 'index.html';
const nav = document.createElement('nav');
nav.className = 'rail';
nav.setAttribute('aria-label', 'Main navigation');
nav.innerHTML = `<div class="rail-panel">${links.map(([h, l, d]) =>
  `<a href="${h}" aria-label="${l}" class="${h === here ? 'on' : ''}">${I(d)}</a>`).join('')}
  <div class="sep"></div>
  <button aria-label="Toggle theme">${I('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>')}</button></div>`;
document.body.prepend(nav);
nav.querySelector('button').onclick = () => {
  const light = root.classList.toggle('light');
  try { localStorage.setItem('theme', light ? 'light' : 'dark'); } catch (e) {}
};

// Floating "send me a message" box, like araujo.zip; links with data-message (or #message in the URL) open it
const BUBBLE = '<path d="M4 20l1.5-4A8 8 0 1 1 9 19.5z"/>', CLOSE = '<path d="M6 6l12 12M18 6 6 18"/>';
const box = document.createElement('div');
box.innerHTML = `<form class="msg" hidden aria-label="Send me a message">
  <b>Send me a message</b>
  <input name="contact" maxlength="200" autocomplete="email" placeholder="Email or @instagram (so I can reply)" aria-label="Your email or Instagram (optional)">
  <textarea name="message" required maxlength="2000" rows="4" placeholder="What's on your mind? Ask anything or just say hi" aria-label="Message"></textarea>
  <input name="website" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <button type="submit">Send</button>
  <p class="muted" role="status"></p>
</form><button class="msgfab" aria-label="Send me a message" aria-expanded="false">${I(BUBBLE)}</button>`;
document.body.append(box);
const msgForm = box.querySelector('form'), fab = box.querySelector('.msgfab'), msgStatus = msgForm.querySelector('p');
const openMsg = open => {
  msgForm.hidden = !open; fab.setAttribute('aria-expanded', open); fab.innerHTML = I(open ? CLOSE : BUBBLE);
  if (open) msgForm.elements.contact.focus();
};
fab.onclick = () => openMsg(msgForm.hidden);
addEventListener('keydown', e => { if (e.key === 'Escape' && !msgForm.hidden) openMsg(false); });
document.querySelectorAll('[data-message]').forEach(a => a.onclick = e => { e.preventDefault(); openMsg(true); });
if (location.hash === '#message') openMsg(true);
msgForm.onsubmit = async e => {
  e.preventDefault();
  const send = msgForm.querySelector('[type=submit]'); send.disabled = true; msgStatus.textContent = 'Sending…';
  try {
    const r = await fetch('/message', { method: 'POST', body: new URLSearchParams(new FormData(msgForm)) });
    if (!r.ok) throw r.status;
    msgForm.reset(); msgStatus.textContent = "Thanks! Got it. I'll reply if you left a way to reach you.";
  } catch (code) {
    msgStatus.textContent = code === 429 ? 'Too many messages for now, try again later.' : "Couldn't send it, try again later.";
  }
  send.disabled = false;
};
