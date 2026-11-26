# Avaliação prática — SW II: API de gerenciamento de tarefas

## Integrantes
- **Eduardo** (fiz sozinho)

## Desafio
API REST para organizar tarefas, com login, consulta e cadastro de tarefas
protegida por JWT. Dados em memória (nada é persistido em banco de dados);
não há interface gráfica nem cadastro de usuários.

## Preparação (Windows / PowerShell)
Abra esta pasta no VS Code e execute no terminal:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

A API ficará em http://127.0.0.1:5000. Mantenha esse terminal aberto para usar
Bruno/Postman. Para parar, pressione Ctrl+C. Não é necessário ativar o ambiente.

Em Linux/macOS, use `python3 -m venv .venv` e substitua o executável dos
comandos seguintes por `.venv/bin/python`.

## Executar os testes
Em outro terminal, na mesma pasta:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

Os testes criam sua própria aplicação: não precisam do servidor aberto.
Resultado esperado: **8 passed** (os seis cenários obrigatórios; o teste de
título executa três exemplos via `pytest.mark.parametrize`, mais o teste de
consulta já pronto).

## Captura de tela do resultado do Pytest
- `pytest-resultado.png` — captura de tela do `pytest -v` com todos os testes passando.
- `pytest-resultado.txt` — mesma saída em texto puro.

## Credenciais de demonstração
- Usuário: `aluno`
- Senha: `123456`

A senha é armazenada como hash (`werkzeug.security.generate_password_hash`) e
verificada com `check_password_hash`; nunca se compara a senha digitada
diretamente com o hash. A chave JWT local é apenas didática; em produção,
configure `JWT_SECRET_KEY` por variável de ambiente.

## Contrato da API

| Método | Rota | Autenticação | Resultado |
| --- | --- | --- | --- |
| POST | `/login` | Não | 200 e `access_token`, ou 401 para credenciais incorretas |
| GET | `/tarefas` | Não | 200 e lista de tarefas |
| POST | `/tarefas` | Sim (JWT) | 201 e tarefa criada; 400 título ausente/vazio; 401 sem token válido |

Todas as respostas são JSON com códigos HTTP adequados.

### POST /login — corpo JSON
```json
{"usuario": "aluno", "senha": "123456"}
```
Credenciais corretas → `200 {"access_token": "<JWT>"}`.
Credenciais incorretas (usuário inexistente ou senha errada) → `401`, sem token.
Corpo não-objeto ou campos não-texto → `400`.

### GET /tarefas
`200` com a lista de tarefas, no formato
`{"id": 1, "titulo": "Estudar Flask", "situacao": "pendente"}`.
A lista inicial contém a tarefa `Estudar Flask`. Tarefas são compartilhadas
entre usuários autenticados; não há separação por proprietário.

### POST /tarefas — corpo JSON
```json
{"titulo": "Revisar os testes da API"}
```
Cabeçalho obrigatório: `Authorization: Bearer SEU_TOKEN`
(obtido em `POST /login`; no Bruno/Postman, selecione corpo JSON e
`Content-Type: application/json`).

- `201` com a tarefa criada: `{"id": ..., "titulo": ..., "situacao": "pendente"}`;
- identificador único gerado automaticamente (maior id atual + 1);
- situação inicial sempre `"pendente"`;
- **título obrigatório**: `400` se ausente, vazio, só com espaços, ou não for texto;
- `401` sem token ou com token inválido/expirado;
- `400` se o corpo não for um objeto JSON.

## Códigos de status
| Situação | Código |
| --- | --- |
| Login realizado ou consulta concluída | 200 |
| Tarefa cadastrada | 201 |
| Título ausente ou vazio (ou corpo inválido) | 400 |
| Credenciais incorretas ou ausência de token | 401 |

## Testes automatizados
`test_app.py` implementa os seis testes obrigatórios com Pytest:

1. `test_login_correto` — credenciais corretas → 200 e token não vazio;
2. `test_login_senha_incorreta` — senha errada → 401 e sem `access_token`;
3. `test_consulta_tarefas` — `GET /tarefas` → 200 e lista;
4. `test_cadastro_sem_token` — cadastro sem token → 401 e lista inalterada;
5. `test_cadastro_com_token` — cadastro com token → 201, dados da tarefa,
   id único e persistência confirmada em `GET /tarefas`;
6. `test_cadastro_titulo_vazio` — título ausente (`{}`), vazio (`""`) ou só
   com espaços (`"   "`) → 400 e lista inalterada.

## Decisões de implementação
- **Flask + Flask-JWT-Extended**: rota `/login` emite JWT com
  `create_access_token(identity=usuario)`; `POST /tarefas` protegida com
  `@jwt_required()`. Erros do JWT retornam JSON `{"erro": ...}` com 401
  (`unauthorized_loader`, `invalid_token_loader`, `expired_token_loader`).
- **Hash da senha**: `check_password_hash(hash, senha)`; usuário inexistente
  não gera exceção, retorna 401 como senha errada.
- **Validação de título**: `titulo` deve ser `str`; aplica-se `strip()` e
  rejeita-se título vazio ou só com espaços (400); o título armazenado é o
  texto sem espaços nas pontas. Corpo não-objeto → 400 (`request.get_json(silent=True)`).
- **Identificador único**: `max(ids) + 1` sobre a lista atual (nunca repete id
  de tarefas existentes); situação inicial fixa `"pendente"`.
- **Dados em memória**: cada `create_app()` cria sua própria lista `tarefas`
  e seu próprio usuário; os testes não compartilham dados entre si; dados são
  perdidos ao reiniciar o servidor.
- **`JWT_SECRET_KEY`**: lida de variável de ambiente com padrão local de
  demonstração; `JWT_ACCESS_TOKEN_EXPIRES` de 30 minutos.

## O que já estava pronto na base
Configuração Flask/JWT, hash do usuário, dados iniciais, `GET /tarefas`
pronto, tratamento de erros do JWT, fixtures de teste. Os TODOs foram
completados e os testes pendentes implementados sem apagar cenários.

## Limites deste projeto didático
Dados em memória são perdidos ao reiniciar. Credenciais e chave local são
apenas para demonstração; não publicar como serviço de produção. O modo debug
é destinado à execução local. Não incluir a pasta do ambiente virtual
(`.venv/`/`venv/`) no repositório — ela já está no `.gitignore`.
