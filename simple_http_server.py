# Start:    python3 simple_http_server.py
# Upload:   curl -T file.txt http://<IP>:8000/
# Download: wget http://<IP>:8000/file.txt
# Browse:   http://<IP>:8000/

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Handler(SimpleHTTPRequestHandler):
    def do_PUT(self):
        filename = Path(unquote(urlsplit(self.path).path)).name
        if not filename or filename in ('.', '..') or '\0' in filename:
            return self.send_error(400, 'Invalid filename')

        try:
            length = int(self.headers['Content-Length'])
            if length < 0:
                raise ValueError
        except (TypeError, ValueError):
            return self.send_error(400, 'Invalid Content-Length')

        if Path(filename).exists():
            return self.send_error(409, 'File already exists')

        data = self.rfile.read(length)
        if len(data) != length:
            return self.send_error(400, 'Incomplete upload')

        try:
            with open(filename, 'xb') as file:
                file.write(data)
        except FileExistsError:
            return self.send_error(409, 'File already exists')

        self.send_response(201)
        self.end_headers()
        self.wfile.write(b'Uploaded\n')


if __name__ == '__main__':
    with ThreadingHTTPServer(('', 8000), Handler) as server:
        print('Serving HTTP on port 8000...')
        server.serve_forever()
