# M² AI

Assistente de IA para apoiar o planejamento e a organização de um apartamento. O projeto consulta dados estruturados armazenados em SQLite e usa a API Groq para conversar em português brasileiro.

## Estado atual

- Repositório SQLite para consultar apartamento, ambientes e espaços disponíveis.
- Verificação determinística preliminar de compatibilidade dimensional.
- Operações para cadastrar, listar e totalizar itens da wishlist.
- Cliente Groq integrado por meio de `langchain-groq`.
- Histórico de conversa mantido em memória durante a execução, com limite de mensagens.

O agente ainda não usa ferramentas para chamar as funções do repositório. A compatibilidade dimensional é preliminar e não confirma circulação, passagem por portas ou condições de instalação.

## Requisitos

- Python 3.11 ou superior.
- Uma chave de API da Groq e acesso aos modelos habilitados na conta.

## Configuração

No PowerShell, crie e ative um ambiente virtual:

```powershell
py -m venv .venv
\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

Crie um arquivo `.env` na raiz do projeto:

```text
GROQ_API_KEY=sua_chave_da_groq
GROQ_MODEL=openai/gpt-oss-20b
```

O arquivo `.env` está no `.gitignore`. Mantenha sua chave nele e não a compartilhe.

## Banco de dados

Inicialize as tabelas SQLite:

```powershell
python database/init_db.py
```

O banco local fica em `data/m2.db` e é ignorado pelo Git.

## Executar

Na raiz do projeto:

```powershell
python main.py
```

O exemplo faz duas chamadas à API Groq na mesma sessão para demonstrar o uso do histórico.

## Testes

Execute os testes automatizados com:

```powershell
python -m unittest discover -s tests -v
```

Os testes de escrita usam um banco temporário.
