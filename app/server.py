import json
import sys
import threading

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from api import get_viewer_count
from config import load_config, get_setting


if getattr(sys, "frozen", False):
    PROJECT_DIR = Path(sys._MEIPASS)
else:
    PROJECT_DIR = Path(__file__).resolve().parent.parent

WIDGET_DIR = PROJECT_DIR / "widget"
ASSETS_DIR = PROJECT_DIR / "assets"


class ViewerRequestHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/viewers":
            self.handle_viewers()

        elif path == "/config":
            self.handle_config()

        elif path in ("/", "/index.html"):
            self.handle_widget()

        elif path == "/assets/starvios.png":
            self.handle_asset()

        elif path == "/health":
            self.send_json({
                "ok": True,
                "service": "Starvios Viewer Counter"
            })

        else:
            self.send_json({
                "ok": False,
                "error": "Endpoint não encontrado"
            }, status=404)

    def handle_viewers(self):
        config = load_config()
        stream_id = get_setting(config, "stream_id")

        if not stream_id:
            self.send_json({
                "ok": False,
                "error": "ID da transmissão não configurado"
            }, status=400)
            return

        try:
            viewers = get_viewer_count(stream_id)

            self.send_json({
                "ok": True,
                "viewers": viewers
            })

        except Exception as error:
            self.send_json({
                "ok": False,
                "error": str(error)
            }, status=502)

    def handle_config(self):
        config = load_config()

        settings = {
            "font_family": get_setting(config, "font_family"),
            "font_size": int(get_setting(config, "font_size")),
            "font_color": get_setting(config, "font_color"),
            "background_mode": get_setting(config, "background_mode"),
            "background_color": get_setting(config, "background_color"),
            "show_logo": get_setting(config, "show_logo").lower() == "true",
            "logo_size": int(get_setting(config, "logo_size")),
            "logo_counter_gap": int(get_setting(config, "logo_counter_gap"))
        }

        self.send_json(settings)

    def handle_widget(self):
        widget_path = WIDGET_DIR / "index.html"
        self.send_file(widget_path, "text/html; charset=utf-8")

    def handle_asset(self):
        asset_path = ASSETS_DIR / "starvios.png"
        self.send_file(asset_path, "image/png")

    def send_file(self, file_path, content_type):
        if not file_path.is_file():
            self.send_json({
                "ok": False,
                "error": "Arquivo não encontrado"
            }, status=404)
            return

        content = file_path.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)

    def send_json(self, data, status=200):
        response = json.dumps(data).encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(response)

    def log_message(self, format, *args):
        pass


class ViewerServer:

    def __init__(self, host="127.0.0.1", port=8766):
        self.host = host
        self.port = port
        self.httpd = None
        self.thread = None

    def start(self, stream_id=None):
        if self.httpd is not None:
            return

        self.httpd = ThreadingHTTPServer(
            (self.host, self.port),
            ViewerRequestHandler
        )

        self.thread = threading.Thread(
            target=self.httpd.serve_forever,
            daemon=True
        )

        self.thread.start()

    def stop(self):
        if self.httpd is not None:
            self.httpd.shutdown()
            self.httpd.server_close()
            self.httpd = None
            self.thread = None

    def is_running(self):
        return self.httpd is not None
