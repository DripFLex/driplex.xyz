# Static server for ai-server: like `python3 -m http.server`, but tells browsers to
# revalidate every file, so the daily data sync (activities.js, body.js...) shows up at once.
# Usage: python3 serve.py PORT DIR  (bound to 127.0.0.1; Tailscale Serve sits in front)
import functools, http.server, sys

class NoCache(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')  # cheap: unchanged files still get a 304
        super().end_headers()

    def list_directory(self, path):  # no folder listings: /photos/ must not reveal every file name
        self.send_error(404)

port, root = int(sys.argv[1]), sys.argv[2]
http.server.ThreadingHTTPServer(('127.0.0.1', port), functools.partial(NoCache, directory=root)).serve_forever()
