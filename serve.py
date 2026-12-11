"""Local preview server for the portfolio.

Like `python -m http.server`, but it never lets the browser reuse old files.

Run:  python serve.py [port]     (default 5173)
"""
import functools, http.server, os, sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5173
ROOT = os.path.dirname(os.path.abspath(__file__))


class Preview(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


http.server.ThreadingHTTPServer(('127.0.0.1', PORT), functools.partial(Preview, directory=ROOT)).serve_forever()
