# BookLog

Aplicação web para registrar livros lidos e adicionar comentários pessoais sobre as leituras.
Utiliza a Google Books API para buscar livros.

## Pré-requisitos

- Python 3.10+

## Instalação

1. Clonar o repositório:

```bash
git clone https://github.com/RoCampos/booklog-vibecoding.git
cd booklog-vibecoding
```

2. Criar ambiente virtual:

```bash
python -m venv venv
```

- Linux/Mac: `source venv/bin/activate`
- Windows: `venv\Scripts\activate`

3. Instalar dependências:

```bash
pip install -r requirements.txt
```

4. Criar arquivo `.env` a partir do exemplo:

```bash
cp .env.example .env
```

5. Configurar variáveis no `.env` (ver seção abaixo).

6. Iniciar a aplicação:

```bash
python run.py
```

7. Acessar: http://localhost:5000

## Configuração da Google Books API Key

A aplicação utiliza a Google Books API para buscar livros. É necessário obter uma chave de API gratuita.

### Passo a passo para obter a chave

1. Acessar https://console.cloud.google.com/
2. Criar uma nova conta ou fazer login
3. Criar um novo projeto (ex: "BookLog")
4. No menu, ir em **APIs e Serviços > Biblioteca**
5. Pesquisar **Google Books API** e ativá-la
6. Ir em **APIs e Serviços > Credenciais**
7. Clicar em **Criar credenciais > Chave de API**
8. Copiar a chave gerada

### Configurar no arquivo `.env`

```
SECRET_KEY=qualquer-texto-secreto
DATABASE_URL=sqlite:///booklog.db
GOOGLE_BOOKS_API_KEY=sua-chave-aqui
```

> **Nota:** A aplicação funciona sem a chave de API, mas com limite de requisições.
> Com a chave, os limites são maiores.

## Testes

```bash
pytest
```

## Funcionalidades

- Cadastro e login de usuários
- Busca de livros via Google Books API
- Registro de livros como lidos
- Comentários pessoais sobre leituras
- Edição de comentários
- Biblioteca pessoal do usuário
