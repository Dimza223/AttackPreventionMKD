
import socketserver

from shared.event import create_event
from shared.publisher import publish_event


HOST = "127.0.0.1"
PORT = 5433
NODE_ID = "honeypot-db-01"


class DatabaseHoneypotHandler(socketserver.BaseRequestHandler):

    def handle(self):
        source_ip = self.client_address[0]

        print(f"Database connection attempt from {source_ip}")

        event = create_event(
            node_id=NODE_ID,
            source_ip=source_ip,
            service="db",
            event_type="connection_attempt",
            severity="medium"
        )

        try:
            publish_event(event)
        except Exception as error:
            print("Publishing failed:", type(error).__name__)
            return

        try:
            self.request.sendall(
                b"Database simulation: access denied\r\n"
            )
        except OSError:
            print("Client disconnected.")


class DatabaseHoneypotServer(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


def start_server():
    with DatabaseHoneypotServer(
        (HOST, PORT), DatabaseHoneypotHandler
    ) as server:

        print("Database Honeypot started.")
        print(f"Listening on {HOST}:{PORT}")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nDatabase Honeypot stopped.")


if __name__ == "__main__":
    start_server()
