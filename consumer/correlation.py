
from datetime import datetime, timezone, timedelta


WINDOW_SECONDS = 120
MIN_NODES = 3

recent_events = {}


def correlate_event(event):
    try:
        source_ip = event["source_ip"]
        node_id = event["node_id"]
        event_id = event["event_id"]

        if not all(isinstance(value, str) and value
                   for value in (source_ip, node_id, event_id)):
            raise ValueError("Invalid event fields")

        timestamp = datetime.fromisoformat(event["timestamp"])

        if timestamp.tzinfo is None:
            raise ValueError("Timestamp must include timezone")

    except (KeyError, TypeError, ValueError) as error:
        raise ValueError("Invalid correlation event") from error

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(seconds=WINDOW_SECONDS)

    # Remove expired events
    for ip in list(recent_events):
        recent_events[ip] = {
            eid: data
            for eid, data in recent_events[ip].items()
            if cutoff <= data["timestamp"] <= now
        }

        if not recent_events[ip]:
            del recent_events[ip]

    # Ignore events outside the current time window
    if not cutoff <= timestamp <= now:
        return None

    # Create a record for this IP address
    events = recent_events.setdefault(source_ip, {})

    # Ignore duplicate events
    if event_id in events:
        return None

    previous_nodes = {
        data["node_id"] for data in events.values()
    }

    # Store the new event
    events[event_id] = {
        "node_id": node_id,
        "timestamp": timestamp
    }

    # Count distinct honeypot nodes
    nodes = {
        data["node_id"] for data in events.values()
    }

    print(f"[Correlation] IP: {source_ip}")
    print(f"[Correlation] Distinct nodes: {len(nodes)}")

    # Generate an alert when the threshold is reached
    if len(previous_nodes) < MIN_NODES <= len(nodes):
        return {
            "alert_type": "multi_node_reconnaissance",
            "source_ip": source_ip,
            "nodes": sorted(nodes),
            "node_count": len(nodes),
            "window_seconds": WINDOW_SECONDS,
            "severity": "high",
            "timestamp": now.isoformat()
        }

    return None
