# -*- coding: utf-8 -*-
"""局域网预览服务：把本文件夹（含 assets）通过 HTTP 提供给同一 WiFi 下的手机/平板/电脑访问。

用法：
    python serve.py          # 默认 8080 端口
    python serve.py 9000     # 指定端口
访问：http://<本机局域网IP>:<端口>/   （根路径直接打开《圆锥曲线笔记》）
"""
import http.server
import os
import socket
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PAGE = "/圆锥曲线笔记.html"
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8080


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def do_GET(self):
        clean = self.path.split("?", 1)[0].split("#", 1)[0]
        if clean in ("/", "/index.html", ""):
            self.path = PAGE
        super().do_GET()

    def send_head(self):
        # 让刷新页面能拿到最新内容，避免手机端缓存旧的笔记
        path = self.translate_path(self.path)
        if os.path.isfile(path):
            self.send_response(200)
            ctype = self.guess_type(path)
            self.send_header("Content-Type", ctype)
            with open(path, "rb") as f:
                data = f.read()
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-cache")
            self.end_headers()
            import io

            return io.BytesIO(data)
        return super().send_head()

    def log_message(self, fmt, *args):
        sys.stdout.write("%s - %s\n" % (self.address_string(), fmt % args))


def lan_ips():
    ips = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ips.append(s.getsockname()[0])
        s.close()
    except OSError:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
    except OSError:
        pass
    return ips


if __name__ == "__main__":
    http.server.ThreadingHTTPServer.allow_reuse_address = True
    with http.server.ThreadingHTTPServer(("0.0.0.0", PORT), Handler) as server:
        print("服务已启动，根目录：%s" % ROOT)
        print("本机访问：  http://127.0.0.1:%d/" % PORT)
        for ip in lan_ips():
            print("局域网访问：http://%s:%d/" % (ip, PORT))
        print("按 Ctrl+C 停止服务。")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\n已停止。")
