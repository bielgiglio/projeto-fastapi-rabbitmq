import pika
import os
import json
from fastapi import FastAPI
from pydantic import BaseModel

RABBITMQ_HOST = os.getenv('RABBITMQ_HOST', 'localhost')
RABBITMQ_USER = os.getenv('RABBITMQ_USER', 'user')
RABBITMQ_PASS = os.getenv('RABBITMQ_PASS', 'password')
RABBITMQ_QUEUE = os.getenv('RABBITMQ_QUEUE', 'minha_fila')

class Message(BaseModel):
    nome: str
    texto: str

app = FastAPI()

def get_rabbitmq_connection():
    credentials = pika.PlainCredentials(RABBITMQ_USER, RABBITMQ_PASS)
    parameters = pika.ConnectionParameters(host=RABBITMQ_HOST, credentials=credentials)
    return pika.BlockingConnection(parameters)

@app.post("/enviar")
def enviar_mensagem(message: Message):

    try:
        connection = get_rabbitmq_connection()
        channel = connection.channel()

        channel.queue_declare(queue=RABBITMQ_QUEUE, durable=True)

        message_body = message.model_dump_json()

        channel.basic_publish(
            exchange='',           
            routing_key=RABBITMQ_QUEUE, 
            body=message_body.encode('utf-8'), 
            properties=pika.BasicProperties(
                delivery_mode=2,  
            )
        )

        connection.close()

        return {"status": "sucesso", "mensagem_enviada": message.model_dump()}
    
    except pika.exceptions.AMQPConnectionError as e:
        print(f"Erro ao conectar com RabbitMQ: {e}")
        return {"status": "erro", "detalhe": "Não foi possível conectar ao RabbitMQ"}, 503
    except Exception as e:
        print(f"Erro inesperado: {e}")
        return {"status": "erro", "detalhe": str(e)}, 500

@app.get("/")
def read_root():
    return {"status": "API online"}