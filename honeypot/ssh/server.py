
import socketserver

from shared.event import create_event
from shared.publisher import publish_event


HOST = "127.0.0.1"
PORT = 2222
NODE_ID = "honeypot-ssh-01"


class SSHHoneypotHandler(socketserver.BaseRequestHandler):

    def handle(self):
        source_ip = self.client_address[0]

        print(f"SSH connection attempt from {source_ip}")

        event = create_event(
            node_id=NODE_ID,
            source_ip=source_ip,
            service="ssh",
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
                b"SSH-2.0-AttackPreventionMKD\r\n"
            )
        except OSError:
            print("Client disconnected.")


class SSHHoneypotServer(socketserver.ThreadingTCPServer):
    daemon_threads = True


def start_server():
    with SSHHoneypotServer(
        (HOST, PORT), SSHHoneypotHandler
    ) as server:

        print("SSH Honeypot started.")
        print(f"Listening on {HOST}:{PORT}")

        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print("\nSSH Honeypot stopped.")


if __name__ == "__main__":
    start_server()
