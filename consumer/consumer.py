
import json
from consumer.correlation import correlate_event

from shared.rabbitmq_connection import create_connection



def process_event(channel, method, properties, body):
    try:
        event = json.loads(body.decode("utf-8"))

        if not isinstance(event, dict) or "event_id" not in event:
            raise ValueError("Invalid event structure")

        alert = correlate_event(event)

    except ValueError as error:
        print("Invalid message:", error)

        channel.basic_reject(
            delivery_tag=method.delivery_tag,
            requeue=False
        )
        return

    print("\nNew event received:")
    print("Routing key:", method.routing_key)
    print(json.dumps(event, indent=4))

    if alert:
        print("\n================================")
        print("SECURITY ALERT!")
        print(json.dumps(alert, indent=4))
        print("================================\n")

    channel.basic_ack(
        delivery_tag=method.delivery_tag
    )

    print("Event acknowledged!")


def start_consumer():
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

        channel.basic_qos(prefetch_count=1)

        channel.basic_consume(
            queue="apmkd.consumer",
            on_message_callback=process_event,
            auto_ack=False
        )

        print("Consumer started.")
        print("Waiting for events... Press CTRL+C to exit.")

        channel.start_consuming()

    except KeyboardInterrupt:
        print("\nConsumer stopped.")

    finally:
        if connection.is_open:
            connection.close()


if __name__ == "__main__":
    start_consumer()
