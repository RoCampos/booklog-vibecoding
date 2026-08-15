# AGENTS.md

# BookLog

Aplicação web desenvolvida em Flask para permitir que usuários pesquisem livros
na Google Books API, registrem livros já lidos e adicionem comentários pessoais
sobre suas leituras.

Este arquivo define as regras que agentes de IA devem seguir ao trabalhar
neste projeto.

---

## 1. Objetivo do projeto

O sistema deve permitir:

- cadastro de usuários;
- autenticação;
- logout;
- pesquisa de livros utilizando a Google Books API;
- visualização dos resultados da pesquisa;
- registro de um livro como lido;
- inclusão de comentário sobre o livro;
- listagem dos livros lidos pelo usuário;
- edição de comentários;
- remoção de livros da lista de leitura.

Não adicionar novas funcionalidades sem solicitação explícita.

---

## 2. Stack tecnológica

Utilizar:

- Python 3
- Flask
- Flask-SQLAlchemy
- Flask-Login
- SQLite
- Jinja2
- Requests
- python-dotenv
- pytest

Frontend:

- HTML
- CSS
- JavaScript apenas quando necessário

Evitar frameworks JavaScript para este projeto.

---

## 3. Estrutura esperada

A aplicação deve seguir aproximadamente esta organização:

booklog/
│
├── app/
│   ├── __init__.py
│   ├── extensions.py
│   ├── models.py
│   │
│   ├── controllers/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   └── books.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── google_books.py
│   │
│   ├── templates/
│   │   ├── auth/
│   │   └── books/
│   │
│   └── static/
│
├── tests/
├── instance/
├── .env
├── .gitignore
├── AGENTS.md
├── requirements.txt
└── run.py

Não reorganizar a estrutura do projeto sem necessidade.

---

## 4. Arquitetura Flask

Utilizar Application Factory.

A criação da aplicação deve ocorrer em:

app/__init__.py

Preferir:

create_app()

Extensões Flask devem ser declaradas separadamente.

Exemplo de responsabilidades:

app/extensions.py
- SQLAlchemy
- LoginManager

Não instanciar extensões diretamente dentro das rotas.

---

## 5. Padrão arquitetural MVC

A aplicação segue o padrão MVC, mapeado para Flask da seguinte forma:

- **Controller** → Blueprints `auth` e `books`
  (`app/controllers/auth.py`, `app/controllers/books.py`)

  Recebem requisições HTTP, validam formulários, orquestram os Models,
  escolhem a View a renderizar e realizam redirects.

  Não devem:

  - conter SQL embutido além de consultas simples de apresentação;
  - realizar chamadas HTTP externas diretamente (utilizar o Service).

- **Model** → `app/models.py`

  Classes de domínio (User, Reading) mapeadas com SQLAlchemy.

  Responsabilidades:

  - persistência e regras de negócio ligadas aos dados.

  Não devem:

  - importar `request`, `redirect` ou outras entidades de HTTP;
  - renderizar templates.

- **View** → `app/templates/` + `app/static/`

  Apenas apresentação (Jinja2 e assets).

  Regras:

  - acessar dados somente pelas variáveis fornecidas pelo Controller;
  - evitar lógica de negócio nos templates.

- **Service** (exceção ao MVC) → `app/services/google_books.py`

  Única camada autorizada a comunicar-se com a Google Books API.

---

## 6. Blueprints (Controllers)

Separar as funcionalidades utilizando Blueprints.

Blueprint `auth`:

- cadastro;
- login;
- logout.

Blueprint `books`:

- pesquisa de livros;
- registro de livro lido;
- biblioteca do usuário;
- edição de comentário;
- remoção de leitura.

Evitar colocar todas as rotas em um único arquivo.

---

## 7. Banco de dados

Utilizar:

Flask-SQLAlchemy + SQLite.

O banco deve armazenar dados da aplicação.

Não utilizar o banco da Google Books API como fonte de persistência.

---

## 8. Modelo User

O modelo User deve possuir inicialmente:

- id
- name
- email
- password_hash

Regras:

- id deve ser chave primária;
- email deve ser único;
- senha nunca deve ser armazenada em texto puro;
- User deve funcionar com Flask-Login.

Não adicionar campos sem necessidade.

---

## 9. Modelo Reading

O modelo Reading representa um livro registrado como lido por um usuário.

Campos:

- id
- user_id
- google_volume_id
- title
- authors
- thumbnail_url
- comment
- read_at

Regras:

- Reading deve pertencer a um User;
- cada usuário pode registrar determinado google_volume_id apenas uma vez;
- usuários diferentes podem registrar o mesmo livro;
- comentários pertencem ao registro Reading.

Utilizar uma restrição de unicidade equivalente a:

(user_id, google_volume_id)

---

## 10. Autenticação

Utilizar Flask-Login.

As funcionalidades privadas devem utilizar autenticação.

Rotas privadas incluem:

- marcar livro como lido;
- visualizar biblioteca;
- editar comentário;
- excluir registro.

Utilizar `current_user` para identificar o usuário autenticado.

Nunca confiar em um user_id enviado pelo navegador para determinar o
proprietário de um registro.

---

## 11. Autorização

Ao consultar, editar ou excluir um Reading, verificar se o registro pertence
ao usuário autenticado.

Não utilizar apenas:

Reading.query.get(id)

seguido diretamente da alteração.

A consulta deve garantir que o Reading pertence ao `current_user`.

Um usuário nunca pode:

- visualizar dados privados de outro usuário;
- editar registros de outro usuário;
- excluir registros de outro usuário.

---

## 12. Senhas

Nunca armazenar senhas em texto puro.

Utilizar funções seguras de hash disponíveis no ecossistema Flask/Werkzeug.

O sistema deve:

- gerar hash durante o cadastro;
- verificar o hash durante o login.

Nunca registrar senhas em:

- logs;
- prints;
- mensagens de erro;
- banco em texto puro.

---

## 13. Google Books API

Toda comunicação com a Google Books API deve ficar isolada em:

app/services/google_books.py

Rotas Flask não devem implementar diretamente chamadas HTTP para a API.

Fluxo esperado:

route
    |
    v
google_books service
    |
    v
Google Books API

---

## 14. Dados retornados pela Google Books API

O restante da aplicação não deve depender diretamente da estrutura JSON
completa retornada pela API.

O serviço deve normalizar os dados.

Formato esperado:

{
    "volume_id": "...",
    "title": "...",
    "authors": [...],
    "description": "...",
    "thumbnail_url": "...",
    "published_date": "..."
}

Tratar campos ausentes.

Não assumir que todos os livros possuem:

- autores;
- descrição;
- imagem;
- data de publicação.

---

## 15. Configuração

Dados sensíveis e configurações devem utilizar variáveis de ambiente.

Exemplos:

SECRET_KEY
GOOGLE_BOOKS_API_KEY
DATABASE_URL

Nunca colocar chaves da API diretamente no código-fonte.

O arquivo `.env` não deve ser versionado.

Criar `.env.example` quando necessário.

---

## 16. Templates

Utilizar templates Jinja2.

Criar um template base:

templates/base.html

Os demais templates devem preferencialmente utilizar:

{% extends "base.html" %}

Evitar duplicação de HTML entre páginas.

---

## 17. Rotas previstas

Inicialmente considerar:

GET /
GET/POST /register
GET/POST /login
POST /logout

GET /books/search
POST /books/<volume_id>/read

GET /library
GET/POST /library/<id>/edit
POST /library/<id>/delete

Não criar endpoints adicionais sem necessidade.

---

## 18. Regras HTTP

GET:

- consultar;
- visualizar páginas;
- pesquisar.

POST:

- cadastrar;
- autenticar;
- alterar;
- excluir;
- registrar livro lido.

Não utilizar GET para exclusões ou alterações de estado.

Depois de operações POST bem-sucedidas, preferir o padrão:

POST
→ processamento
→ redirect
→ GET

---

## 19. Tratamento de erros

A aplicação deve tratar adequadamente:

- falha na conexão com Google Books;
- timeout;
- resposta HTTP inválida;
- livro inexistente;
- dados incompletos;
- registro duplicado;
- acesso não autorizado;
- usuário inexistente.

Evitar apresentar stack traces ao usuário final.

---

## 20. Testes

Utilizar pytest.

Os testes devem utilizar banco separado do banco de desenvolvimento.

Priorizar testes para:

### Autenticação

- cadastro;
- login correto;
- login incorreto;
- logout;
- acesso a rota protegida.

### Reading

- criação;
- duplicação;
- edição;
- exclusão;
- isolamento entre usuários.

### Google Books

Não realizar chamadas reais à Google Books API durante testes automatizados.

Utilizar mocks ou respostas simuladas.

---

## 21. Procedimento antes de modificar código

Antes de implementar uma funcionalidade:

1. analisar os arquivos existentes relacionados;
2. identificar as alterações necessárias;
3. apresentar um plano curto;
4. indicar os arquivos que serão modificados;
5. verificar possíveis impactos em funcionalidades existentes.

Não iniciar grandes refatorações sem solicitação.

---

## 22. Procedimento após modificar código

Depois da implementação:

1. executar os testes relacionados;
2. executar a suíte completa quando possível;
3. verificar erros de importação;
4. verificar se a aplicação inicia;
5. revisar alterações;
6. informar quais arquivos foram modificados;
7. informar quais testes foram executados.

Se algum teste falhar, investigar antes de considerar a tarefa concluída.

---

## 23. Escopo das alterações

Modificar somente arquivos relacionados à tarefa atual.

Não:

- refatorar código não relacionado;
- alterar nomes indiscriminadamente;
- trocar bibliotecas;
- mudar arquitetura;
- adicionar dependências desnecessárias;
- implementar funcionalidades futuras.

Se identificar uma melhoria fora do escopo, apenas mencioná-la.

---

## 24. Simplicidade

Este é um projeto pequeno.

Preferir soluções simples e legíveis.

Evitar:

- arquitetura excessivamente abstrata;
- Repository Pattern sem necessidade;
- Service Layer para operações triviais do banco;
- múltiplas camadas sem benefício claro;
- microsserviços;
- filas;
- containers obrigatórios;
- JavaScript complexo.

A integração externa com Google Books é uma exceção e deve utilizar um
Service dedicado.

---

## 25. Dependências

Antes de adicionar uma biblioteca:

1. verificar se o problema pode ser resolvido com as dependências existentes;
2. justificar a nova dependência;
3. atualizar requirements.txt.

Não instalar bibliotecas apenas para resolver operações triviais.

---

## 26. Git

Cada funcionalidade deve produzir mudanças pequenas e coerentes.

Exemplos de commits:

feat: add user registration
feat: add login authentication
feat: add Google Books search
feat: allow users to register read books
feat: add personal library
feat: allow editing reading comments
test: add reading authorization tests

Não realizar commit automaticamente, a menos que solicitado.

---

## 27. Prioridade das regras

Ao tomar decisões, seguir esta ordem:

1. solicitação atual do usuário;
2. regras deste AGENTS.md;
3. arquitetura existente;
4. simplicidade;
5. boas práticas do ecossistema Flask.

Quando houver dúvida arquitetural relevante, não assumir silenciosamente.

Apresentar a decisão e suas consequências antes de realizar uma alteração
estrutural.