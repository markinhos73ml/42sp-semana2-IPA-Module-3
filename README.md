## source ~/virtual_env/bin/activate # Ativa (Linux)

## Para melhor visualização deste arquivo instale a extensão 
## README Markdown Viewer

## Ex01
export POSTGRES_PASSWORD=pwdNingi123<br>
`docker run --name postgres `
`  -v postgres-data:/var/lib/postgresql/data `
`  -p 5432:5432 `
`  -e POSTGRES_DB=ningipoints `
`  -e POSTGRES_USER=postgres `
`  -e POSTGRES_PASSWORD=${POSTGRES_PASSWORD} `
`  -d postgres:17`
<br>

Em caso de erro no POSTGRES:<br>
`docker stop postgres`<br>
`docker rm postgres`<br>
`docker volume rm postgres-data`<br>


export POSTGRES_PASSWORD=pwdNingi123<br>
python build_tables.py
<br>

## Ex02
Para executar o pytest:<br>
`pytest . -v`<br><br>
Para executar a aplicação:<br>
`uvicorn api:app --reload `<br>

Abra outro terminal e digite:<br>
export POSTGRES_PASSWORD=pwdNingi123<br>
curl -X PUT http://localhost:8000/accounts -H "Content-Type: application/json" -d '{"id": 1,"name": "Marcos","email": "marcos@example.com"}'
<br>

Resultado esperado:<br>
{"id":1,"name":"Marcos","email":"marcos@example.com"}<br><br>
Resultado esperado no primeiro terminal:<br>
"PUT /accounts HTTP/1.1" 201 Created<br>
<br>

Teste: conflito ao tentar criar conta com mesmo id<br>
No segundo terminal digite novamente:<br>
export POSTGRES_PASSWORD=pwdNingi123<br>
curl -X PUT http://localhost:8000/accounts -H "Content-Type: application/json" -d '{"id": 1,"name": "Marcos","email": "marcos@example.com"}'
<br>

Resultado esperado:<br>
{"detail":"Account already exists."}<br><br>
Resultado esperado no primeiro terminal:<br>
"PUT /accounts HTTP/1.1" 409 Conflict<br>
<br>

## Ex03
Utilizar os comandos:<br>
`python3 response.py https://www.google.com`<br>
200 OK<br>
`python3 response.py https://42.fr/unknown`<br>
404 Not Found<br>
`python3 response.py https://invalidaddress`<br>
Error: ConnectError<br>

## Ex04
Para executar o pytest:<br>
`pytest . -v`<br><br>
Para executar a aplicação:<br>
`uvicorn converter:app --reload --reload-include 'static/*.html'`<br>
1. Abra o navegador na URL http://127.0.0.1:8000/ e realize algumas conversões.<br>
2. Digitar ’NDIK’ e clicar em Decode, o HTML exibirá ’42’.<br>
3. Digitar 'Hello word' e clicar em Encode, o HTML exibirá ’SGVsbG8gd29yZA==’<br>
4. Digitar 'aaaaaaa$$$$' e clicar em Decode, o HTML exibirá a mensagem de erro ’Error 422: Failed to convert to base64’<br>
5. Para sair digite: <CTRL+C><br>

## Ex05
Para executar o pytest:<br>
`pytest . -v`<br><br>
Para executar a aplicação:<br>
`uvicorn api:app`<br><br>
Testar os endpoint via http://127.0.0.1:8000/docs<br>
GET /<br>
Retorna 200 OK com uma mensagem como<br>
"message": "Bem-vindo à minha API!"<br>
Abra outro terminal e digite:<br>
curl -X 'GET' 'http://127.0.0.1:8000/' -H 'accept: application/json'<br>

Resultado esperado:<br>
{"message":"Bem-vindo à minha API!"}<br><br>

POST /<br>
 Se houverem dados json no corpo, retorne código 201.<br>
No outro terminal digite:<br>
curl -X 'POST' 'http://127.0.0.1:8000/' -H 'accept: application/json' -d '{"teste":"teste"}'
<br>
Resultado esperado no primeiro terminal:<br>
POST / HTTP/1.1" 201 Created<br>

POST /<br>
 Se não houverem dados ou não estiverem em um formato json válido, retorne o código 400.<br>
No outro terminal digite:<br>
curl -X 'POST' 'http://127.0.0.1:8000/' -H 'accept: application/json' -d ''<br>
Resultado esperado:<br>
{"detail":"Invalid or empty JSON body"}<br>
Resultado esperado no primeiro terminal:<br>
POST / HTTP/1.1" 400 Bad Request<br><br>

GET /info<br>
 Deve retornar o código 200, retornando um json com a hora atual e informações da versão do python sendo utilizada:<br>
No outro terminal digite:<br>
curl -X 'GET' 'http://127.0.0.1:8000/info' -H 'accept: application/json'<br>
Resultado esperado:<br>
{"now":"2025-11-04 16:13:27.452969","version":"3.10.12 (main, Aug 15 2025, 14:32:43) [GCC 11.4.0]"}<br>
<br>

## Ex06
Para executar o pytest:<br>
`pytest . -v`<br><br>

## Ex07

Criar a imagem docker:<br>
`docker build -t api .`<br>
Depois rodar a imagem criada:<br>
`docker run --rm -d -p 8000:8000 api`<br>

Acessar http://localhost:8000/docs
