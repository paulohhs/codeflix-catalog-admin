# codeflix-catalog-admin

Tecnologias:
- Python 3.14.4
- Django 6.1.2

Intalação das dependências:

`pip install -r requirements.txt`

Configuração das variáveis de ambiente (`.env`):

Copie o arquivo de exemplo e preencha os valores:

`cp .env.example .env`

| Variável | Uso | Como preencher |
|---|---|---|
| `PYTHONPATH` | Resolução dos imports (`src...`) | Manter `.` |
| `AUTH_PUBLIC_KEY` | Validação dos tokens JWT (RS256) na aplicação | Chave pública do realm do Keycloak (Realm settings > Keys > RS256 > Public key) |
| `TEST_AUTH_PRIVATE_KEY` | Assinatura dos tokens JWT gerados nos testes | Chave privada RSA gerada localmente (veja abaixo) |
| `TEST_AUTH_PUBLIC_KEY` | Validação dos tokens nos testes | Chave pública correspondente à privada acima |

As chaves devem ser preenchidas **somente com o corpo base64, em uma única linha, sem as linhas `-----BEGIN ...-----` / `-----END ...-----`**, pois o código adiciona esses delimitadores.

Para gerar o par de chaves usado nos testes:

```bash
openssl genrsa -out test_private.pem 2048
openssl rsa -in test_private.pem -pubout -out test_public.pem

# imprime o corpo base64 em uma linha (copie para o .env)
grep -v '^-----' test_private.pem | tr -d '\n'; echo   # TEST_AUTH_PRIVATE_KEY
grep -v '^-----' test_public.pem  | tr -d '\n'; echo   # TEST_AUTH_PUBLIC_KEY
```

Observações:

* Os testes (`pytest`) exigem apenas `TEST_AUTH_PRIVATE_KEY` e `TEST_AUTH_PUBLIC_KEY`; sem elas falham com `RuntimeError`. Durante os testes `AUTH_PUBLIC_KEY` é substituída automaticamente pela `TEST_AUTH_PUBLIC_KEY`.
* `AUTH_PUBLIC_KEY` só é necessária para rodar o servidor com autenticação real (Keycloak).
* A chave privada gerada deve estar em formato PKCS#8 (`-----BEGIN PRIVATE KEY-----`, padrão do OpenSSL 3+). Se o seu arquivo começar com `BEGIN RSA PRIVATE KEY`, converta com `openssl pkcs8 -topk8 -nocrypt -in test_private.pem -out test_private_pkcs8.pem`.
* Não versione o `.env` nem os arquivos `.pem`.

Keycloak (necessário para as requisições da API durante a execução do servidor):

A API valida o JWT recebido usando a `AUTH_PUBLIC_KEY`, e o token é emitido pelo Keycloak. Para subir um Keycloak local:

`docker run -p 127.0.0.1:8080:8080 -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin quay.io/keycloak/keycloak:26.8.2 start-dev`

Depois:

1. Acesse `http://localhost:8080` (usuário `admin` / senha `admin`).
2. Crie o realm `codeflix` e a role de realm `admin` (usada para autorizar as rotas administrativas).
3. Copie a chave pública RS256 do realm (Realm settings > Keys) para `AUTH_PUBLIC_KEY` no `.env`.
4. Gere um token para um usuário do realm e envie nas requisições com o header `Authorization: Bearer <token>`.

Execução do servidor:

`python manage.py runserver`

Execução dos testes:

`pytest`

IMPORTANTE:

* Para executar o teste e2e do arquivo `src/tests_e2e/test_upload_audio_video_media_process_video.py` é necessário inicializar o server do rabbitmq e também o consumer. 
* Na inicialização do consumer também é necessário informar um `DB_NAME` para que o consumer consiga utilizar o mesmo banco do teste.

Comando para inicializar o server do rabbitmq: 

`docker run -d --hostname rabbitmq --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:3-management`

Comando para inicializar o consumer para teste: 

`DB_NAME=$PWD/db_e2e.sqlite3 python manage.py startconsumer`