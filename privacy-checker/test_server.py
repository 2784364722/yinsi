import http.server, socketserver, json, time, os, sys
class H(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type","application/json")
        self.end_headers()
        self.wfile.write(json.dumps({"status":"ok"}).encode())
        sys.stdout.flush()
cd = os.path.dirname(os.path.abspath(r"test"))
os.chdir(cd)
print("test server on 8081")
sys.stdout.flush()
s = socketserver.TCPServer(("0.0.0.0",8081),H)
s.handle_request()
print("done")
