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

Para executar a aplicação:<br>
Acessar http://localhost:8000/docs
<br>

Ou<br><br>
Abra outro terminal e digite:<br>

curl -X PUT http://localhost:8000/accounts -H "Content-Type: application/json" -d '{"id": 1,"name": "Marcos","email": "marcos@example.com"}'
<br>

Resultado esperado:<br>
{"id":1,"name":"Marcos","email":"marcos@example.com"}<br><br>
Resultado esperado no primeiro terminal:<br>
"PUT /accounts HTTP/1.1" 201 Created<br>
<br>

Teste: conflito ao tentar criar conta com mesmo id<br>
No segundo terminal digite novamente:<br>

curl -X PUT http://localhost:8000/accounts -H "Content-Type: application/json" -d '{"id": 1,"name": "Marcos","email": "marcos@example.com"}'
<br>

Resultado esperado:<br>
{"detail":"Account already exists."}<br><br>
Resultado esperado no primeiro terminal:<br>
"PUT /accounts HTTP/1.1" 409 Conflict<br>
<br>

## Ex03
Para executar o pytest:<br>
`pytest . -v`<br><br>
Para executar a aplicação:<br>
`uvicorn api:app --reload `<br>

Abra outro terminal e digite:<br>

curl -X PUT http://localhost:8000/accounts -H "Content-Type: application/json" -d '{"id": 2,"name": "Marcos 2","email": "marcos2@example.com"}'
<br>
curl -X PUT http://localhost:8000/accounts -H "Content-Type: application/json" -d '{"id": 3,"name": "Marcos 3","email": "marcos3@example.com"}'
<br>
curl -X GET http://localhost:8000/accounts -H "Content-Type: application/json"<br>

Resultado esperado após GET sem id:<br>
[{"id":1,"name":"Marcos","email":"marcos@example.com"},{"id":2,"name":"Marcos 2","email":"marcos2@example.com"},{"id":3,"name":"Marcos 3","email":"marcos3@example.com"}]<br><br>
Resultado esperado no primeiro terminal:<br>
"GET /accounts HTTP/1.1" 200 OK<br>

<br>

Teste: GET com id<br>
No segundo terminal digite novamente:<br>
curl -X GET http://localhost:8000/accounts/1 -H "Content-Type: application/json"<br>

Resultado esperado:<br>
{"id":1,"name":"Marcos","email":"marcos@example.com"}<br><br>
Resultado esperado no primeiro terminal:<br>
"GET /accounts/1 HTTP/1.1" 200 OK<br>
<br>

Teste: GET com id não existente<br>
No segundo terminal digite novamente:<br>
curl -X GET http://localhost:8000/accounts/100 -H "Content-Type: application/json"<br>

Resultado esperado:<br>
{"detail":"Not Found"}<br><br>
Resultado esperado no primeiro terminal:<br>
"GET /accounts/100 HTTP/1.1" 404 Not Found<br>
<br>

## Ex04
Para executar o pytest:<br>
`pytest . -v`<br><br>
Para executar a aplicação:<br>
Acessar http://localhost:8000/docs
<br>
## Ex05
Para executar o pytest:<br>
`pytest . -v`<br><br>
Para executar a aplicação:<br>

## Ex06

torne o script executável:<br>
`chmod +x run.sh`<br>
`./run.sh`<br><br>

`chmod +x restart.sh`<br>
`./restart.sh`<br><br>
Verifique os containers:<br>
`docker ps`<br><br>

Acessar no navegador:<br>
`http://localhost:8000/docs`


