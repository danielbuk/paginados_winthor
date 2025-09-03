# 📊 Sistema de Relatórios PAG

Esta pasta contém o sistema unificado de relatórios de produtos com interface gráfica.

## 🚀 Como Executar

### Opção 1: Sistema Unificado (Recomendado)
```bash
python main.py
```
- Abre uma janela com duas abas
- "Produtos Sem Venda" - Analisa produtos sem vendas recentes
- "Falta de Produtos" - Busca produtos específicos

### Opção 2: Interfaces Individuais
```bash
# Apenas Produtos Sem Venda
python produtos_semvenda_interface.py

# Apenas Falta de Produtos  
python falta_produtos_interface.py
```

## 📁 Arquivos

- **`main.py`** - Sistema unificado com abas
- **`produtos_semvenda_interface.py`** - Interface de produtos sem venda
- **`falta_produtos_interface.py`** - Interface de falta de produtos
- **`google_sheets_api.py`** - Integração com Google Sheets
- **`requirements.txt`** - Dependências do projeto
- **`README_SISTEMA_UNIFICADO.md`** - Documentação completa

## ⚙️ Pré-requisitos

1. Python 3.7+
2. Oracle Instant Client configurado
3. Dependências instaladas: `pip install -r requirements.txt`

## 🎯 Funcionalidades

### Produtos Sem Venda
- Filtros por departamento, dias sem venda, estoque
- Geração de relatórios PDF
- Visualização de estoques DICON e VILOG

### Falta de Produtos  
- Busca por departamento ou nome
- Seleção de produtos
- Relatórios personalizados

## 💡 Dica
Use sempre o `main.py` para ter acesso a ambas as funcionalidades em uma única janela!



