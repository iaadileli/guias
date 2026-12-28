"""Servidor de pruebas que manda «Vary: Accept-Encoding», como GitHub Pages: python3 servidor.py PUERTO CARPETA"""
import functools, http.server, sys
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self): self.send_header('Vary', 'Accept-Encoding'); super().end_headers()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), functools.partial(H, directory=sys.argv[2])).serve_forever()
