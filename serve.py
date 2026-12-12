# Static server for ai-server: like `python3 -m http.server`, hardened for the public web.
# Usage: python3 serve.py PORT DIR  (bound to 127.0.0.1; Tailscale Serve / Cloudflare Tunnel sit in front)
import functools, http.server, os, sys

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

if __name__ == '__main__':
    port, root = int(sys.argv[1]), sys.argv[2]
    http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(Site, directory=root)).serve_forever()
