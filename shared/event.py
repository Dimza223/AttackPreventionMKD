
import json
import uuid
from datetime import datetime, timezone


def create_event(node_id, source_ip, service,
                 event_type, severity="low"):

    event = {
        "event_id": str(uuid.uuid4()),
        "node_id": node_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "source_ip": source_ip,
        "service": service,
        "event_type": event_type,
        "severity": severity,
        "schema_version": "1.0.0"
    }

    return event


if __name__ == "__main__":
    event = create_event(
        node_id="honeypot-http-01",
        source_ip="192.0.2.10",
        service="http",
        event_type="failed_auth",
        severity="medium"
    )

    print(json.dumps(event, indent=4))
