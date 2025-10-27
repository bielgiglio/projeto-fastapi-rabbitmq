import pika
import os
import time
import sys

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')
RABBITMQ_USER = os.getenv('RABBITMQ_USER', 'user')
RABBITMQ_PASS = os.getenv('RABBITMQ_PASS', 'password')
RABBITMQ_QUEUE = os.getenv('RABBITMQ_QUEUE', 'minha_fila')

def on_message_callback(ch, method, properties, body):
    """
    Função callback executada quando uma mensagem é recebida.
    """
    print("-------------------------------------------------")
    print(f" [✔] Mensagem Recebida: {body.decode('utf-8')}")
    print("-------------------------------------------------")

    ch.basic_ack(delivery_tag=method.delivery_tag)

def connect_and_consume():

    while True:
        try:
            print("Tentando conectar ao RabbitMQ...")
            credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
            parameters = pika.ConnectionParameters(host=RABBITMQ_HOST, credentials=credentials)
            connection = pika.BlockingConnection(parameters)
            
            channel = connection.channel()

            channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)

            channel.basic_qos(prefetch_count=1)

            channel.basic_consume(
                queue=RABBITMQ_QUEUE,
                on_message_callback=on_message_callback
            )

            print(f" [*] Aguardando mensagens na fila '{RABBITMQ_QUEUE}'. Pressione CTRL+C para sair.")
            channel.start_consuming()

        except pika.exceptions.AMQPConnectionError as e:
            print(f"Falha ao conectar: {e}. Tentando novamente em 5 segundos...")
            time.sleep(5)
        except KeyboardInterrupt:
            print("Consumidor interrompido.")
            if 'connection' in locals() and connection.is_open:
                connection.close()
            sys.exit(0)
        except Exception as e:
            print(f"Erro inesperado: {e}. Reiniciando em 5 segundos...")
            time.sleep(5)

if __name__ == '__main__':
    connect_and_consume()