import os
import sys
import time
import threading
import webbrowser
import http.server
import socketserver
import socket
import json
import tempfile
import ctypes
import functools
from pathlib import Path

PORT_START = 8766
APP_PATH   = "/testing/cb-sat-ap/graphing"
LOCK_FILE  = Path(tempfile.gettempdir()) / "desmos_offline.lock"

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


def hide_console():
    """隐藏 Windows 控制台窗口"""
    if sys.platform == "win32":
        whnd = ctypes.windll.kernel32.GetConsoleWindow()
        if whnd != 0:
            ctypes.windll.user32.ShowWindow(whnd, 0)


def get_base_dir():
    """兼容打包后（PyInstaller）和直接运行两种情况"""
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def is_port_listening(port):
    """检测指定端口是否已有服务在监听"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.5)
        try:
            s.connect(("127.0.0.1", port))
            return True
        except (ConnectionRefusedError, OSError):
            return False


def find_free_port(start=PORT_START):
    """自动找一个没被占用的端口（用 connect_ex 探测，避免 SO_REUSEADDR 误判），找不到则返回 None"""
    for port in range(start, start + 50):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(('localhost', port)) != 0:
                return port
    return None


def read_lock():
    """读取 lock 文件，返回已运行实例的端口，或 None"""
    if LOCK_FILE.exists():
        try:
            data = json.loads(LOCK_FILE.read_text())
            port = data.get("port")
            if port and is_port_listening(port):
                return port
        except Exception:
            pass
    return None


def write_lock(port):
    """写入 lock 文件"""
    LOCK_FILE.write_text(json.dumps({"port": port, "pid": os.getpid()}))


def remove_lock():
    try:
        LOCK_FILE.unlink(missing_ok=True)
    except Exception:
        pass


def stop_server():
    """通过读取 lock 文件杀掉后台进程"""
    if not LOCK_FILE.exists():
        print("\n  [提示] 未检测到运行中的服务器。")
        return
    try:
        data = json.loads(LOCK_FILE.read_text())
        pid = data.get("pid")
        if pid:
            import signal
            try:
                os.kill(pid, signal.SIGTERM)
                print(f"\n  [成功] 已关闭后台服务器进程 (PID: {pid})")
            except OSError:
                print("\n  [提示] 进程可能已经结束。")
        else:
            print("\n  [错误] 未能获取 PID。")
    except Exception as e:
        print(f"\n  [错误] 停止失败: {e}")
    finally:
        remove_lock()


def print_status():
    """打印当前服务器状态"""
    if LOCK_FILE.exists():
        try:
            data = json.loads(LOCK_FILE.read_text())
            port = data.get("port")
            pid  = data.get("pid")
            if port and is_port_listening(port):
                print(f"  [状态] [*] 运行中 (PID: {pid})")
                print(f"  [端口] {port}")
                print(f"  [网址] http://localhost:{port}{APP_PATH}")
                return
        except Exception:
            pass
    print("  [状态] [ ] 未启动")


def check_dir(path, name):
    """检查资源目录，找不到则弹窗报错并退出"""
    if not os.path.isdir(path):
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("错误", f"找不到 {name} 文件夹！\n请把文件夹放在：\n{path}")
        sys.exit(1)


class DesmosHandler(http.server.SimpleHTTPRequestHandler):

    def __init__(self, *args, directory=None, **kwargs):
        super().__init__(*args, directory=directory, **kwargs)

    def do_GET(self):
        """路由：应用路径 -> index.html；其余 -> 静态文件"""
        clean = self.path.split('?')[0].rstrip('/')
        if clean in ('', '/') or clean.startswith('/testing/'):
            self.path = '/index.html'
        super().do_GET()

    def do_POST(self):
        """静默吸收所有 POST（analytics/usage-stats 等）"""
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
        if args and len(args) >= 2 and str(args[1]) not in ("200", "204", "304", "206"):
            print(f"  [{args[1]}] {args[0]}")


def start_server(port, directory):
    """在子线程中运行服务器"""
    handler = functools.partial(DesmosHandler, directory=str(directory))
    socketserver.ThreadingTCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("", port), handler) as httpd:
        try:
            httpd.serve_forever()
        except Exception:
            pass
        finally:
            remove_lock()


def main():
    if len(sys.argv) > 1:
        if sys.argv[1] == "stop":
            stop_server()
            sys.exit(0)
        elif sys.argv[1] == "status":
            print_status()
            sys.exit(0)

    hide_console()

    base_dir = get_base_dir()
    offline_dir = os.path.join(base_dir, "offline")
    check_dir(offline_dir, "offline")

    # ── 单实例检测 ──
    existing_port = read_lock()
    if existing_port:
        webbrowser.open(f"http://localhost:{existing_port}{APP_PATH}")
        sys.exit(0)

    port = find_free_port(PORT_START)
    if port is None:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("错误", f"无法找到可用端口（{PORT_START}–{PORT_START + 49} 均被占用）。")
        sys.exit(1)
    write_lock(port)

    # 后台启动服务器
    t = threading.Thread(target=start_server, args=(port, offline_dir), daemon=True)
    t.start()

    # 延迟打开浏览器
    def open_browser():
        time.sleep(0.5)
        webbrowser.open(f"http://localhost:{port}{APP_PATH}")

    threading.Thread(target=open_browser, daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    finally:
        remove_lock()


if __name__ == "__main__":
    main()
