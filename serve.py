# Static server for ai-server: like `python3 -m http.server`, hardened for the public web.
# Usage: python3 serve.py PORT DIR  (bound to 127.0.0.1; Tailscale Serve / Cloudflare Tunnel sit in front)
import functools, http.server, json, os, sys, threading, time, urllib.parse, urllib.request

# Messages from message.html: kept outside the served folder, and pushed to my phone through the sync's ntfy topic.
INBOX = os.path.expanduser('~/driplex-messages.jsonl')
TOPIC = os.path.expanduser('~/.config/driplex/ntfy-topic')
PER_HOUR, PER_DAY = 5, 50  # per visitor, and for the whole site: a spam bot cannot fill the disk or my phone
sent, lock = {}, threading.Lock()  # visitor (or '*') -> recent send times

# Only site files are served: no dotfiles (.git, .github), no sync.py/serve.py/README, no folder listings.
ALLOWED = {'.html', '.css', '.js', '.json', '.svg', '.jpg', '.jpeg', '.png', '.webp', '.txt', '.ico'}
# Every third party the pages load from (book covers redirect to archive.org; series posters from TVmaze, film posters from Wikipedia); anything else is blocked.
CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline' https://unpkg.com https://cdn.jsdelivr.net; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://unpkg.com; font-src https://fonts.gstatic.com; "
       "img-src 'self' data: https://covers.openlibrary.org https://archive.org https://*.archive.org https://static.tvmaze.com https://upload.wikimedia.org https://unpkg.com; connect-src 'self'; "
       "object-src 'none'; base-uri 'self'; form-action 'none'; frame-ancestors 'none'")
HEADERS = {
    'Cache-Control': 'no-cache',  # the daily data sync shows up at once; unchanged files still get a 304
    'Content-Security-Policy': CSP,
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
}

class Site(http.server.SimpleHTTPRequestHandler):
    server_version, sys_version = 'web', ''  # don't advertise the Python version
    timeout = 20  # seconds; a client that connects and then sends nothing must not hold a thread forever

    def end_headers(self):
        for k, v in HEADERS.items():
            self.send_header(k, v)
        super().end_headers()

    def send_head(self):
        path = self.translate_path(self.path)  # already strips ?query and resolves ..
        if os.path.isdir(path):
            path = os.path.join(path, 'index.html')
        hidden = any(p.startswith('.') for p in os.path.relpath(path, self.directory).split(os.sep))
        if hidden or os.path.splitext(path)[1].lower() not in ALLOWED or not os.path.isfile(path):
            self.send_error(404)
            return None
        return super().send_head()

    def do_POST(self):
        if self.path != '/message':
            return self.send_error(404)
        size = int(self.headers.get('Content-Length') or 0)
        if not 0 < size <= 8192:
            return self.answer(413)
        form = urllib.parse.parse_qs(self.rfile.read(size).decode('utf-8', 'replace'))
        field = lambda k, n: form.get(k, [''])[0].strip()[:n]
        text, contact = field('message', 2000), field('contact', 200)
        if field('website', 1):  # hidden field only bots fill in: pretend it worked
            return self.answer(204)
        if not text:
            return self.answer(400)
        who, now = self.headers.get('CF-Connecting-IP') or self.client_address[0], time.time()
        with lock:
            for k in list(sent):  # forget old visits, so the dict stays small
                sent[k] = [t for t in sent[k] if now - t < 86400]
                if not sent[k]: del sent[k]
            if sum(now - t < 3600 for t in sent.get(who, [])) >= PER_HOUR or len(sent.get('*', [])) >= PER_DAY:
                return self.answer(429)
            for k in (who, '*'): sent.setdefault(k, []).append(now)
            with open(INBOX, 'a', encoding='utf-8') as f:  # no IP stored, only what the visitor typed
                f.write(json.dumps({'at': time.strftime('%Y-%m-%d %H:%M'), 'contact': contact, 'message': text}, ensure_ascii=False) + '\n')
        threading.Thread(target=notify, args=(f'{text}\n\nFrom: {contact or "(no contact)"}',), daemon=True).start()
        self.answer(204)

    def answer(self, code):
        self.send_response(code)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def send_error(self, code, message=None, explain=None):
        page = os.path.join(self.directory, '404.html')
        if code != 404 or not os.path.isfile(page):
            return super().send_error(code, message, explain)
        with open(page, 'rb') as f:
            body = f.read()
        self.send_response(404)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

def parts(text, n=350):
    # a phone notification shows only ~10 lines, so a long message goes out in short numbered pushes
    out = []
    while len(text) > n:
        cut = max(text.rfind('\n', 0, n), text.rfind(' ', 0, n))
        cut = cut if cut > 0 else n
        out.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    return out + [text]

def notify(body):
    try:
        with open(TOPIC) as f:
            topic = f.read().strip()
        chunks = parts(body)
        for i, chunk in enumerate(chunks, 1):  # one after another, so they arrive in order
            title = 'New message on driplex' + (f' ({i}/{len(chunks)})' if len(chunks) > 1 else '')
            req = urllib.request.Request(f'https://ntfy.sh/{topic}', chunk.encode(), {'Title': title})
            urllib.request.urlopen(req, timeout=10).close()
    except Exception as e:  # the message is already saved in INBOX; a lost push is not lost data
        print('ntfy failed:', e, file=sys.stderr)

if __name__ == '__main__':
    port, root = int(sys.argv[1]), sys.argv[2]
    http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Site, directory=root)).serve_forever()
