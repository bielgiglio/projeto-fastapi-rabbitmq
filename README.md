Trabalho de FastAPI, RabbitMQ e Docker

E aí! Esse aqui foi um projeto feito para a faculdade.

O objetivo era bem direto: criar um sisteminha usando Docker Compose que fizesse uma API (feita com FastAPI) enviar uma mensagem para um Consumidor (um script Python separado), mas sem eles se falarem diretamente. Para fazer essa "ponte", a gente usa o RabbitMQ como um sistema de fila/mensageria.

O que o projeto faz?

O fluxo é bem simples:

A gente sobe 3 serviços com o Docker: a api, o consumer e o rabbitmq.

Você manda um JSON (com "nome" e "texto") para o endpoint /enviar da API.

A API pega esse JSON e, em vez de processar, ela o publica em uma fila do RabbitMQ.

O serviço do consumer, que estava o tempo todo "ouvindo" essa fila, pega a mensagem assim que ela chega.

O consumidor finalmente printa a mensagem que ele recebeu no terminal.

Basicamente, é um exemplo clássico de padrão Produtor/Consumidor.

🛠️ Tecnologias Usadas

Docker / Docker Compose: Pra "encaixotar" cada serviço (API, Consumer, Rabbit) e fazer todos eles rodarem juntos com um comando só.

FastAPI: Pra fazer a API web que recebe a mensagem (o Produtor).

RabbitMQ: O "carteiro" que gerencia a fila de mensagens.

Pika: A biblioteca do Python que deixa o nosso código falar com o RabbitMQ.

bora rodar isso aí!

Beleza, pra fazer funcionar na sua máquina:

1. Pré-requisitos

Você precisa ter o Docker Desktop instalado (ou Docker + Docker Compose, se estiver no Linux).

2. Subindo os contêineres

Depois de clonar o projeto, é só rodar o comando mágico na pasta raiz:

docker-compose up --build -d


O --build força o Docker a (re)construir as imagens lendo os Dockerfile.

O -d faz tudo rodar em segundo plano (detached).

3. Vendo a mágica acontecer (o Consumidor)

O passo mais importante! Para ver o consumidor recebendo as mensagens, você precisa "seguir" os logs dele.

Abra um terminal e rode:

docker-compose logs -f consumer


O terminal vai ficar "preso", mostrando os logs. Você deve ver uma mensagem tipo:
[*] Aguardando mensagens na fila 'minha_fila'...

Deixe esse terminal aberto!

4. Enviando uma Mensagem (o Produtor)

Agora, abra OUTRO terminal (mantendo o dos logs aberto). Vamos enviar a mensagem para a API.

Se você usa PowerShell (que nem eu tive problema):
O curl normal dá erro. Use o Invoke-WebRequest que é mais garantido:

Invoke-WebRequest -Uri "http://localhost:8000/enviar" -Method POST -ContentType "application/json" -Body '{"nome": "Fulano", "texto": "Deu certo!"}'


Se você usa Linux, macOS ou Git Bash:
O curl padrão funciona de boa:

curl -X POST "http://localhost:8000/enviar" \
     -H "Content-Type: application/json" \
     -d '{"nome": "Fulano", "texto": "Deu certo!"}'


5. O Resultado

No momento em que você apertar Enter no terminal do curl/Invoke-WebRequest, olhe para o primeiro terminal (o dos logs do consumidor).

Você vai ver a mensagem aparecer na hora:

consumer    | -------------------------------------------------
consumer    |  [✔] Mensagem Recebida: {"nome": "Fulano", "texto": "Deu certo!"}
consumer    | -------------------------------------------------


Pronto! A API enviou pro RabbitMQ e o Consumidor pegou. Sucesso!

Links úteis (pra fuçar)

API (Swagger UI): http://localhost:8000/docs

Painel do RabbitMQ: http://localhost:15672

Login: user

Senha: password

Pra desligar tudo

Quando cansar de brincar, só rodar:

docker-compose down
