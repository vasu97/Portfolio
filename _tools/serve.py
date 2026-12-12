"""Local preview server for the portfolio.

Like `python -m http.server`, but the browser rechecks every file on each load (no stale files), and it serves
clean URLs the way GitHub Pages does: /info -> info.html, /projects/angel-one -> projects/angel-one.html.
Always serves the repo root (the folder above _tools/), whatever the current directory.

Run:  python _tools/serve.py [port]     (default 5173)
"""
import functools, http.server, os, sys, urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5173
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Preview(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        fs = super().translate_path(path)
        url_path = urllib.parse.urlsplit(path).path
        last = url_path.rstrip('/').rsplit('/', 1)[-1]
        if url_path != '/' and not url_path.endswith('/') and '.' not in last:
            if os.path.isfile(fs + '.html'):
                return fs + '.html'
            if os.path.isfile(os.path.join(fs, 'index.html')):
                return os.path.join(fs, 'index.html')
        return fs

    def send_error(self, code, message=None, explain=None):
        # Like GitHub Pages: a missing address shows the site's own 404.html.
        page = os.path.join(ROOT, '404.html')
        if code == 404 and os.path.isfile(page):
            body = open(page, 'rb').read()
            self.send_response(404)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            if self.command != 'HEAD':
                self.wfile.write(body)
            return
        super().send_error(code, message, explain)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')   # not no-store: Chrome skips page transitions on no-store pages
        super().end_headers()


http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Preview, directory=ROOT)).serve_forever()
