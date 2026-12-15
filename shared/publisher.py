
import json
import pika

from shared.event import create_event
from shared.rabbitmq_connection import create_connection


def publish_event(event):
    connection = create_connection()

    try:
        channel = connection.channel()

        channel.exchange_declare(
            exchange="apmkd.events",
            exchange_type="topic",
            durable=True
        )

        channel.queue_declare(
            queue="apmkd.consumer",
            durable=True,
            arguments={"x-queue-type": "classic"}
        )

        channel.queue_bind(
            exchange="apmkd.events",
            queue="apmkd.consumer",
            routing_key="honeypot.*"
        )

        channel.confirm_delivery()

        routing_key = f"honeypot.{event['service']}"

        channel.basic_publish(
            exchange="apmkd.events",
            routing_key=routing_key,
            body=json.dumps(event).encode("utf-8"),
            properties=pika.BasicProperties(
                content_type="application/json",
                delivery_mode=2
            ),
            mandatory=True
        )

        print("Event successfully published!")
        print("Routing key:", routing_key)
        print(json.dumps(event, indent=4))

    finally:
        connection.close()


if __name__ == "__main__":
    event = create_event(
        node_id="honeypot-http-01",
        source_ip="192.0.2.10",
        service="http",
        event_type="failed_auth",
        severity="medium"
    )

    publish_event(event)
