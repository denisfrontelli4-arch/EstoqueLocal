# SGE-Farmácia - Sistema de Gerenciamento de Estoque

Sistema desktop desenvolvido em Python para gerenciamento de estoque de farmácias, com suporte a controle de lotes, validade e importação de notas fiscais (XML).

## 📋 Funcionalidades

*   **Controle de Acesso**: Login com diferentes perfis (ADM, GERENTE, OPERADOR).
*   **Gestão de Produtos**: Cadastro, edição e exclusão de produtos com definição de estoque mínimo.
*   **Entrada de Estoque**:
    *   Importação automática via XML de Nota Fiscal Eletrônica (NFe).
    *   Entrada manual de itens.
    *   Controle de Lote e Validade.
*   **Saída de Estoque**: Baixa de produtos por lote.
*   **Ajuste de Estoque**: Correção manual de quantidades (perdas, avarias, etc.).
*   **Relatórios e Consultas**:
    *   Estoque Atual (com filtros).
    *   Estoque Baixo (alerta de reposição).
    *   Histórico de Movimentações (Entradas, Saídas, Ajustes).
    *   Produtos Próximos ao Vencimento.
    *   **Exportação para Excel (CSV)** em todos os relatórios.
*   **Administração**: Gestão de usuários e alteração de senhas.

## 🛠️ Tecnologias Utilizadas

*   **Linguagem**: Python 3.x
*   **Interface Gráfica (GUI)**: Tkinter (Nativo do Python)
*   **Banco de Dados**: PostgreSQL
*   **Bibliotecas Principais**:
    *   `psycopg2`: Conector do PostgreSQL.
    *   `tkcalendar`: Componentes de calendário (se utilizado).

## 🚀 Como Instalar e Rodar (Guia para o Cliente)

Para instalar o sistema na máquina do cliente, siga os passos abaixo:

### 1. Instalar o Python
Baixe e instale a versão mais recente do Python (3.10 ou superior) no site oficial: [python.org](https://www.python.org/downloads/).
*   **Importante**: Durante a instalação, marque a opção **"Add Python to PATH"**.

### 2. Instalar o PostgreSQL
Baixe e instale o banco de dados PostgreSQL: [postgresql.org](https://www.postgresql.org/download/).
*   Anote a senha do usuário `postgres` definida durante a instalação.

### 3. Configurar o Banco de Dados
Abra o **pgAdmin** (que vem com o PostgreSQL) ou o terminal SQL Shell e crie um banco de dados chamado `sge_farmacia`:

```sql
CREATE DATABASE sge_farmacia;
```

### 4. Configurar o Projeto
1.  Baixe este código fonte.
2.  Abra um terminal (CMD ou PowerShell) na pasta do projeto.
3.  Instale as dependências:
    ```bash
    pip install -r requirements.txt
    ```
4.  Configure a conexão com o banco no arquivo `database.py` (se necessário, ajuste a senha do banco).

### 5. Inicializar o Banco de Dados
Execute o script para criar as tabelas e o usuário administrador padrão:

```bash
python setup_database.py
```
*   Isso criará o usuário **admin** com senha **admin123**.

Se necessário, execute a migração para adicionar colunas extras:
```bash
python add_estoque_minimo.py
```

### 6. Executar o Sistema
Para abrir o sistema, execute:

```bash
python main.py
```

## 📂 Estrutura do Projeto

*   `main.py`: Ponto de entrada da aplicação. Gerencia a janela principal e a navegação.
*   `database.py`: Gerencia a conexão com o PostgreSQL (Singleton).
*   `views/`: Contém as telas do sistema (Login, Produtos, Estoque, etc.).
*   `setup_database.py`: Script de criação da estrutura inicial do banco.

## 👤 Usuário Padrão

*   **Login**: admin
*   **Senha**: admin123

---
**Desenvolvido para fins de estudo e gerenciamento prático de estoque farmacêutico.**
