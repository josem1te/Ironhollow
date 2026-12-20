"""Serve the repo for the 3D bake page and save the sheets it posts.

Usage (from the repo root):  python art/pipeline/bake_server.py
Then open http://127.0.0.1:8769/art/pipeline/warden3d_bake.html and press Bake.
POST /save?name=<file>.png|.json writes the body into game/<file>.png (letters, digits, - and _ only).
"""
import http.server, os, re, sys, urllib.parse

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
GAME = os.path.join(ROOT, 'game')


class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        name = (q.get('name') or [''])[0]
        if u.path != '/save' or not re.fullmatch(r'[\w\-]+\.(png|json)', name):
            self.send_error(400, 'bad save')
            return
        n = int(self.headers.get('Content-Length', 0))
        data = self.rfile.read(n)
        with open(os.path.join(GAME, name), 'wb') as f:
            f.write(data)
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'saved %d bytes' % len(data))


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8769
    http.server.ThreadingHTTPServer(('127.0.0.1', port), H).serve_forever()
