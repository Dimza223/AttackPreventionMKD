
import os
import pika
from dotenv import load_dotenv


def create_connection():
    load_dotenv()

    username = os.getenv("RABBITMQ_DEFAULT_USER")
    password = os.getenv("RABBITMQ_DEFAULT_PASS")

    if not username or not password:
        raise ValueError("RabbitMQ credentials are missing")

    credentials = pika.PlainCredentials(username, password)

    parameters = pika.ConnectionParameters(
        host="127.0.0.1",
        port=5672,
        virtual_host="/",
        credentials=credentials
    )

    connection = pika.BlockingConnection(parameters)

    return connection


if __name__ == "__main__":
    connection = create_connection()
    print("Successfully connected to RabbitMQ!")
    connection.close()
    print("Connection closed.")
