
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

from shared.event import create_event
from shared.publisher import publish_event


HOST = "127.0.0.1"
PORT = 8080
NODE_ID = "honeypot-http-01"


class HoneypotHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        source_ip = self.client_address[0]
        path = self.path.split("?", 1)[0]

        if path in ["/admin", "/login", "/config"]:
            event_type = "restricted_path_access"
            severity = "medium"
            status_code = 403
            response = b"Access denied"
        else:
            event_type = "http_request"
            severity = "low"
            status_code = 200
            response = b"Welcome to the server"

        event = create_event(
            node_id=NODE_ID,
            source_ip=source_ip,
            service="http",
            event_type=event_type,
            severity=severity
        )

        try:
            publish_event(event)
        except Exception as error:
            print("Publishing failed:", type(error).__name__)
            status_code = 503
            response = b"Service unavailable"

        self.send_response(status_code)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


def start_server():
    with ThreadingHTTPServer((HOST, PORT), HoneypotHandler) as server:
        print("HTTP Honeypot started.")
        print(f"Listening on http://{HOST}:{PORT}")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nHTTP Honeypot stopped.")


if __name__ == "__main__":
    start_server()
