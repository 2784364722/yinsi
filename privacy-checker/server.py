#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 隐私合规检测工具 - 局域网服务器
# 双击 启动服务器.bat 即可运行

import http.server, socketserver, json, time, hashlib, os, socket
import urllib.request, urllib.error

PORT = 8081
TIMEOUT = 10

# 缓存目录：与 server.py 同目录下的 .cache 文件夹
SCRIPT_DIR = os.path.dirname(os.path.abspath("__file__"))
CACHE_DIR = os.path.join(SCRIPT_DIR, ".cache")
if not os.path.exists(CACHE_DIR):
    os.makedirs(CACHE_DIR)

def get_ips():
    ips = ["127.0.0.1"]
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip not in ips:
                ips.append(ip)
    except:
        pass
    # 备用方法：连接外网获取本机 IP
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        if ip not in ips:
            ips.append(ip)
    except:
        pass
    return ips

def cpath(url):
    h = hashlib.md5(url.encode("utf-8")).hexdigest()
    return os.path.join(CACHE_DIR, h + ".json")

def read_cache(url):
    cp = cpath(url)
    if not os.path.exists(cp):
        return None
    try:
        with open(cp) as f:
            d = json.load(f)
        if time.time() - d.get("ts", 0) < 900:
            return d
    except:
        pass
    return None

def write_cache(url, data):
    try:
        data["ts"] = time.time()
        with open(cpath(url), "w") as f:
            json.dump(data, f, ensure_ascii=False)
    except:
        pass

def do_fetch(target_url):
    req = urllib.request.Request(target_url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0)",
        "Accept": "text/html,application/xhtml+xml",
        "Connection": "close",
    })
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        charset = "utf-8"
        ct = resp.headers.get("Content-Type", "")
        for part in ct.split(";"):
            part = part.strip().lower()
            if part.startswith("charset="):
                charset = part.split("=", 1)[1].strip().strip("\"'")
                break
        raw = resp.read()
        try:
            text = raw.decode(charset)
        except:
            for enc in ["utf-8", "gbk", "gb18030", "gb2312", "big5", "latin-1"]:
                try:
                    text = raw.decode(enc)
                    break
                except:
                    continue
            else:
                text = raw.decode("utf-8", errors="replace")
        return {"html": text, "url": target_url, "len": len(text)}

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,OPTIONS")
        self.end_headers()

    def do_GET(self):
        if self.path == "/fetch":
            self.sj(405, {"error": "use POST /fetch"})
        elif self.path == "/status":
            self.sj(200, {"status": "ok", "time": time.time()})
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == "/fetch":
            self.handle_fetch()
        else:
            self.sj(404, {"error": "not found"})

    def handle_fetch(self):
        try:
            cl = int(self.headers.get("Content-Length", 0))
            if cl <= 0:
                self.sj(400, {"error": "empty body"})
                return
            body = self.rfile.read(cl)
            data = json.loads(body)
            target_url = data.get("url", "").strip()
            if not target_url:
                self.sj(400, {"error": "missing url"})
                return
            if not (target_url.startswith("http://") or target_url.startswith("https://")):
                self.sj(400, {"error": "only http/https"})
                return
            # 检查缓存
            cached = read_cache(target_url)
            if cached:
                cached["from_cache"] = True
                self.sj(200, cached)
                return
            # 抓取
            result = do_fetch(target_url)
            if result["len"] < 50:
                self.sj(400, {"error": "content too short (%d chars)" % result["len"]})
                return
            write_cache(target_url, result)
            result["from_cache"] = False
            self.sj(200, result)
        except urllib.error.HTTPError as e:
            self.sj(e.code, {"error": "HTTP %d %s" % (e.code, e.reason)})
        except urllib.error.URLError as e:
            self.sj(502, {"error": "network: %s" % str(e.reason)})
        except socket.timeout:
            self.sj(504, {"error": "timeout (%ds)" % TIMEOUT})
        except Exception as e:
            self.sj(500, {"error": str(e)})

    def sj(self, code, data):
        # 永远返回 JSON，永远不会返回 HTML
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

class ThreadedServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True

def main():
    os.chdir(SCRIPT_DIR)
    ips = get_ips()
    print("=" * 60)
    print("  个人隐私合规检测工具 - 局域网服务器")
    print("=" * 60)
    print()
    print("  服务器已启动！")
    print()
    print("  访问地址（浏览器打开）：")
    print("    本机：   http://127.0.0.1:%d" % PORT)
    for ip in ips:
        if ip != "127.0.0.1":
            print("    局域网： http://%s:%d" % (ip, PORT))
    print()
    print("  按 Ctrl+C 停止")
    print("=" * 60)
    print()
    try:
        with ThreadedServer(("0.0.0.0", PORT), Handler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print()
        print("  服务器已停止。")

if __name__ == "__main__":
    main()
