# Sistema Unificado de Gestão de Produtos

Este sistema unifica duas aplicações Tkinter em uma única interface com abas, permitindo gerenciar produtos de forma mais eficiente.

## Estrutura do Projeto

### Arquivos Principais

- **`main.py`** - Script principal que unifica as duas interfaces
- **`produtos_semvenda_interface.py`** - Interface para análise de produtos sem venda
- **`falta_produtos_interface.py`** - Interface para análise de falta de produtos

### Arquivos de Suporte

- **`google_sheets_api.py`** - API para integração com Google Sheets
- **`requirements.txt`** - Dependências do projeto

## Funcionalidades

### Aba 1: Produtos Sem Venda

Esta aba permite analisar produtos que não tiveram vendas recentes:

- **Filtros disponíveis:**
  - Departamento
  - Dias mínimos sem venda
  - Estoque mínimo (em caixas)
  - Compras mínimas (em caixas)
  - Limite de produtos

- **Funcionalidades:**
  - Filtrar produtos baseado em critérios
  - Selecionar produtos individualmente ou em lote
  - Gerar relatórios em PDF
  - Visualizar estoque DICON e VILOG

### Aba 2: Falta de Produtos

Esta aba permite buscar e analisar produtos específicos:

- **Tipos de busca:**
  - Por departamento
  - Por nome do produto

- **Funcionalidades:**
  - Busca em tempo real
  - Seleção de produtos
  - Geração de relatórios em PDF
  - Visualização de estoques e compras

## Como Executar

### Pré-requisitos

1. **Python 3.7+** instalado
2. **Oracle Instant Client** configurado
3. **Dependências** instaladas

### Instalação das Dependências

```bash
pip install -r requirements.txt
```

### Execução

Para executar o sistema unificado:

```bash
python main.py
```

### Execução Individual

Cada interface também pode ser executada individualmente:

```bash
# Interface de Produtos Sem Venda
python produtos_semvenda_interface.py

# Interface de Falta de Produtos
python falta_produtos_interface.py
```

## Configuração do Banco de Dados

O sistema utiliza conexão Oracle. Certifique-se de que as configurações em ambos os arquivos de interface estejam corretas:

```python
DB_CONFIG = dict(
    host='10.0.0.10',
    port=1521,
    service='WINT',
    user='dicon',
    password='wdicon01'
)
```

## Configuração do Oracle Instant Client

Certifique-se de que o Oracle Instant Client esteja configurado corretamente:

```python
oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_9")
```

## Estrutura das Classes

### SistemaUnificado (main.py)

- **`__init__()`** - Inicializa a janela principal e o notebook
- **`criar_abas()`** - Cria as abas e instancia as interfaces
- **`criar_botao_sair()`** - Cria o botão de sair
- **`executar()`** - Executa a aplicação

### ProdutosSemVendaInterface

- **`__init__(master)`** - Inicializa a interface com o widget pai
- **`get_frame()`** - Retorna o frame principal
- **`carregar_dados()`** - Carrega dados do banco e planilhas
- **`filtrar_produtos()`** - Aplica filtros aos produtos
- **`gerar_pdf()`** - Gera relatórios em PDF

### FaltaProdutosInterface

- **`__init__(master)`** - Inicializa a interface com o widget pai
- **`get_frame()`** - Retorna o frame principal
- **`carregar_dados()`** - Carrega dados do banco e planilhas
- **`filtrar_produtos()`** - Filtra produtos baseado na busca
- **`gerar_pdf()`** - Gera relatórios em PDF

## Vantagens da Unificação

1. **Interface Única** - Acesso a ambas as funcionalidades em uma janela
2. **Navegação por Abas** - Fácil alternância entre funcionalidades
3. **Reutilização de Código** - Classes modulares e reutilizáveis
4. **Manutenção Simplificada** - Código organizado e bem estruturado
5. **Experiência do Usuário** - Interface mais intuitiva e profissional

## Personalização

### Adicionando Novas Abas

Para adicionar uma nova funcionalidade:

1. Criar uma nova classe de interface seguindo o padrão das existentes
2. Implementar o método `get_frame()` que retorna o frame principal
3. Adicionar a nova aba no método `criar_abas()` do `main.py`

### Modificando Estilo

O sistema utiliza `ttk` para widgets, permitindo fácil personalização de temas e estilos.

## Suporte

Para dúvidas ou problemas, verifique:

1. Configuração do Oracle Instant Client
2. Conectividade com o banco de dados
3. Dependências instaladas corretamente
4. Permissões de acesso ao banco de dados

## Logs e Debug

O sistema exibe mensagens de erro e sucesso através de `messagebox`. Para debug adicional, verifique o console onde a aplicação foi executada.
