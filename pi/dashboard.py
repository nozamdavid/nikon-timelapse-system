#!/usr/bin/env python3
import json, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
STATUS = Path(os.getenv("NIKON_STATUS", "/var/lib/nikon-timelapse/status.json"))
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        data = STATUS.read_text() if STATUS.exists() else '{}'
        body = ('<html><meta http-equiv="refresh" content="5"><title>Nikon</title>'
                '<pre>'+data.replace('&','&amp;').replace('<','&lt;')+'</pre></html>').encode()
        self.send_response(200); self.send_header('Content-Type','text/html'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)
HTTPServer(("0.0.0.0", int(os.getenv("NIKON_PORT", "8080"))), Handler).serve_forever()
