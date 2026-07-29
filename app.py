import sys
import os
import threading
import socket
import socketserver
import http.server
import webview
from pathlib import Path

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

if getattr(sys, 'frozen', False):
    # 软件版已打包执行
    # 优先检测是否内置打包了 offline 文件夹 (单文件 EXE 模式下，PyInstaller 会解压到 sys._MEIPASS)
    if hasattr(sys, '_MEIPASS') and (Path(sys._MEIPASS) / "offline").exists():
        SERVE_DIR = Path(sys._MEIPASS) / "offline"
    else:
        # 如果没有解压在 _MEIPASS（说明没有打包进 EXE），则在 EXE 同级目录下寻找
        SERVE_DIR = Path(sys.executable).parent / "offline"
else:
    # 源码运行时，在源码（app.py）同级目录下寻找
    SERVE_DIR = Path(__file__).parent / "offline"
APP_PATH = "/testing/cb-sat-ap/graphing"

MIME_TYPES = {
    ".html":  "text/html; charset=utf-8",
    ".js":    "application/javascript; charset=utf-8",
    ".css":   "text/css; charset=utf-8",
    ".json":  "application/json; charset=utf-8",
    ".woff":  "font/woff",
    ".woff2": "font/woff2",
    ".ttf":   "font/ttf",
    ".otf":   "font/otf",
    ".eot":   "application/vnd.ms-fontobject",
    ".svg":   "image/svg+xml",
    ".png":   "image/png",
    ".jpg":   "image/jpeg",
    ".jpeg":  "image/jpeg",
    ".gif":   "image/gif",
    ".webp":  "image/webp",
    ".ico":   "image/x-icon",
    ".map":   "application/json",
}

class DesmosHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(SERVE_DIR), **kwargs)

    def do_GET(self):
        clean = self.path.split('?')[0].rstrip('/')
        if clean in ('', '/') or clean.startswith('/testing/'):
            self.path = '/index.html'
        super().do_GET()

    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        if length > 0:
            self.rfile.read(length)
        self.send_response(204)
        self.end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def guess_type(self, path):
        if not isinstance(path, str):
            path = str(path)
        ext = os.path.splitext(path)[1].lower()
        return MIME_TYPES.get(ext, super().guess_type(path))

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "*")
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format, *args):
        pass

def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def run_server(port):
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), DesmosHandler) as httpd:
        httpd.serve_forever()

def main():
    if not (SERVE_DIR / "index.html").exists():
        print("[错误] 找不到离线文件！请先下载资源。")
        sys.exit(1)

    port = find_free_port()
    t = threading.Thread(target=run_server, args=(port,), daemon=True)
    t.start()

    url = f"http://127.0.0.1:{port}{APP_PATH}"
    
    # Create the webview window
    webview.create_window(
        title="Desmos 图形计算器",
        url=url,
        width=410,     # <--- 在这里修改启动时的窗口宽度
        height=550,    # <--- 在这里修改启动时的窗口高度
        frameless=False,
    )
    
    webview.start(private_mode=False)

if __name__ == "__main__":
    main()
