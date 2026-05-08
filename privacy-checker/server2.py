#!/usr/bin/env python3
import http.server, socketserver, os, json, time, hashlib, socket
import urllib.request, urllib.error

PORT = 8081
FETCH_TIMEOUT = 10
CD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '.cache')
if not os.path.exists(CD):
    os.makedirs(CD)

def get_ips():
    ips = ['127.0.0.1']
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip not in ips:
                ips.append(ip)
    except:
        pass
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        if ip not in ips:
            ips.append(ip)
    except:
        pass
    return ips

def cpath(url):
    return os.path.join(CD, hashlib.md5(url.encode('utf-8')).hexdigest() + '.json')

def rcache(url):
    cp = cpath(url)
    if not os.path.exists(cp):
        return None
    try:
        with open(cp, 'r', encoding='utf-8') as f:
            d = json.load(f)
        if time.time() - d.get('ts', 0) < 900:
            return d
    except:
        pass
    return None

def wcache(url, data):
    try:
        data['ts'] = time.time()
        with open(cpath(url), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False)
    except:
        pass

def do_fetch(target_url):
    req = urllib.request.Request(target_url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0)',
        'Accept': 'text/html,application/xhtml+xml',
        'Connection': 'close'})
    with urllib.request.urlopen(req, timeout=FETCH_TIMEOUT) as resp:
        cs = 'utf-8'
        ct = resp.headers.get('Content-Type', '')
        for p in ct.split(';'):
            p = p.strip().lower()
            if p.startswith('charset='):
                cs = p.split('=', 1)[1].strip()
                break
        raw = resp.read()
        try:
            text = raw.decode(cs)
        except:
            for enc in ['utf-8', 'gbk', 'gb18030', 'gb2312', 'big5', 'latin-1']:
                try:
                    text = raw.decode(enc)
                    break
                except:
                    continue
            else:
                text = raw.decode('utf-8', errors='replace')
        return {'html': text, 'url': target_url, 'charset': cs, 'len': len(text)}

class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *a):
        print('  [%s] %s' % (self.address_string(), fmt % a))

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET,POST,OPTIONS')
        self.send_header('Access-Control-Allow-Headers', '*')
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_GET(self):
        if self.path == '/fetch':
            self.sj(405, {'error': 'use POST'})
        elif self.path == '/status':
            self.sj(200, {'status': 'ok', 'time': time.time()})
        else:
            super().do_GET()

    def do_POST(self):
        if self.path == '/fetch':
            self.hf()
        else:
            self.sj(404, {'error': 'not found'})

    def hf(self):
        cl = int(self.headers.get('Content-Length', 0))
        if cl <= 0:
            self.sj(400, {'error': 'empty'})
            return
        try:
            body = self.rfile.read(cl)
            data = json.loads(body.decode('utf-8'))
            url = data.get('url', '').strip()
        except Exception as e:
            self.sj(400, {'error': 'bad json: ' + str(e)})
            return
        if not url:
            self.sj(400, {'error': 'missing url'})
            return
        if not (url.startswith('http://') or url.startswith('https://')):
            self.sj(400, {'error': 'https only'})
            return
        c = rcache(url)
        if c:
            c['from_cache'] = True
            self.sj(200, c)
            return
        try:
            r = do_fetch(url)
            if r['len'] < 200:
                self.sj(400, {'error': 'too short'})
                return
            wcache(url, r)
            r['from_cache'] = False
            self.sj(200, r)
        except urllib.error.HTTPError as e:
            self.sj(e.code, {'error': 'HTTP ' + str(e.code)})
        except urllib.error.URLError as e:
            self.sj(502, {'error': 'net: ' + str(e.reason)})
        except socket.timeout:
            self.sj(504, {'error': 'timeout'})
        except Exception as e:
            self.sj(500, {'error': str(e)})

    def sj(self, code, data):
        b = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

class TS(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    ips = get_ips()
    print('=' * 60)
    print('  Server started!')
    print('  Local: http://127.0.0.1:' + str(PORT))
    for ip in ips:
        if ip != '127.0.0.1':
            print('  LAN:  http://' + ip + ':' + str(PORT))
    print('  Ctrl+C to stop')
    print('=' * 60)
    with TS(('0.0.0.0', PORT), H) as s:
        try:
            s.serve_forever()
        except KeyboardInterrupt:
            print('  Stopped.')

if __name__ == '__main__':
    main()
