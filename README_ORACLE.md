# 🏛️ RELATÓRIO ABC - ORACLE WINTHOR

## 📋 Visão Geral

Sistema de **Relatório ABC com Análise de Vendas e Margem** conectado diretamente ao **Oracle WinThor DICON**. 

Este sistema substitui completamente a versão com dados simulados, conectando-se ao banco real para extrair:
- ✅ **Dados reais de produtos** da tabela `PCPRODUT`
- ✅ **Estoque real** da tabela `PCEST` 
- ✅ **Vendas reais** das tabelas `PCPEDC` e `PCPEDI`
- ✅ **Compras reais** das tabelas `PCNFENT` e `PCMOV`
- ✅ **Departamentos reais** da tabela `PCDEPTO`

## 🎯 Funcionalidades

### **Colunas do Relatório (conforme solicitado):**
1. **Código Produto** - CODPROD da tabela PCPRODUT
2. **Nome do Produto** - DESCRICAO da tabela PCPRODUT  
3. **Qt. Est. (em caixas)** - Estoque convertido para caixas usando QTUNITCX
4. **Qt. Ent. (quanto em caixa foi comprado)** - Compras em caixas do período
5. **Vl. Entrada (quanto foi comprado R$)** - Valor das compras do período
6. **Qt. Venda (quanto em caixa foi vendido)** - Vendas em caixas do período
7. **Vl. Venda (faturamento - devolução)** - Faturamento líquido do período
8. **Margem de Lucro nas Vendas** - Percentual de margem calculado

### **Filtros Disponíveis:**
- 🏢 **Departamento**: Lista real dos departamentos do WinThor
- 🔍 **Produto Específico**: Busca por nome do produto
- 📅 **Período**: Data início e fim personalizáveis
- 📊 **Ordenação**: Por valor de venda (ABC)

### **Relatórios Gerados:**
- 📄 **PDF Profissional**: Layout A4 paisagem com formatação brasileira
- 📊 **Excel**: Planilha completa para análises adicionais
- 🖥️ **Interface Visual**: Tabela interativa no Tkinter

## 🔧 Pré-requisitos

### **1. Oracle Instant Client**
```bash
# Baixar e instalar em:
C:\oracle\instantclient_23_9\
```

### **2. Python 3.8+**
```bash
python --version
# Deve retornar Python 3.8 ou superior
```

### **3. Acesso ao Oracle WinThor**
- **Host**: 10.0.0.10
- **Porta**: 1521
- **Serviço**: WINT
- **Usuário**: dicon
- **Senha**: wdicon01

## 🚀 Como Executar

### **Método 1: Automático (.bat)**
```bash
# Duplo clique no arquivo:
executar_relatorio_oracle.bat

# Ou via terminal:
cd relatorios-pag
executar_relatorio_oracle.bat
```

### **Método 2: Manual**
```bash
cd relatorios-pag
pip install -r requirements_oracle.txt
python relatorio_abc_oracle.py
```

## 📊 Estrutura dos Dados

### **Query Principal Baseada nos Dashboards:**

```sql
WITH ESTOQUE_BASE AS (
    SELECT 
        P.CODPROD,
        P.DESCRICAO,
        P.EMBALAGEM,
        D.DESCRICAO AS DEPARTAMENTO,
        P.QTUNITCX,
        COALESCE((E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA), 0) AS ESTOQUE_UNIDADES,
        E.CUSTOFIN
    FROM PCPRODUT P
    LEFT JOIN PCDEPTO D ON P.CODEPTO = D.CODEPTO
    LEFT JOIN PCEST E ON P.CODPROD = E.CODPROD AND E.CODFILIAL = '1'
    WHERE P.DTEXCLUSAO IS NULL 
      AND (P.OBS2 <> 'FL' OR P.OBS2 IS NULL) 
      AND P.REVENDA = 'S'
),
VENDAS AS (
    SELECT 
        I.CODPROD,
        SUM(I.QT) AS QT_VENDIDA,
        SUM(ROUND(I.QT * I.PVENDA, 2)) AS VALOR_VENDIDO,
        SUM(I.QT * I.VLCUSTOFIN) AS CUSTO_VENDIDO
    FROM PCPEDC C 
    JOIN PCPEDI I ON C.NUMPED = I.NUMPED
    WHERE C.DATA BETWEEN [DATA_INICIO] AND [DATA_FIM]
      AND C.CODFILIAL IN ('1', '98') 
      AND C.POSICAO = 'F' 
      AND C.DTCANCEL IS NULL
      AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
    GROUP BY I.CODPROD
),
COMPRAS AS (
    SELECT 
        M.CODPROD,
        SUM(M.QT) AS QT_COMPRADA,
        SUM(M.QT * M.PUNIT) AS VALOR_COMPRADO
    FROM PCNFENT N 
    JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
    WHERE N.DTENT BETWEEN [DATA_INICIO] AND [DATA_FIM]
      AND N.VLTOTAL > 0
    GROUP BY M.CODPROD
)
SELECT ... -- Dados finais combinados
```

## 📈 Cálculos Implementados

### **Estoque em Caixas:**
```python
qt_estoque_caixas = estoque_unidades / qtunitcx
```

### **Compras em Caixas:**
```python  
qt_entrada_caixas = qt_comprada / qtunitcx
```

### **Vendas em Caixas:**
```python
qt_venda_caixas = qt_vendida / qtunitcx
```

### **Margem de Lucro:**
```python
margem_lucro = ((valor_venda - custo_venda) / valor_venda) * 100
```

## 🎨 Interface do Sistema

### **Filtros:**
- 🏢 **Departamento**: ComboBox com departamentos reais do Oracle
- 🔍 **Produto**: Campo de texto para busca parcial
- 📅 **Datas**: DatePicker com formato brasileiro

### **Ações:**
- 🔍 **Buscar Dados**: Conecta ao Oracle e carrega dados
- 📄 **Gerar PDF**: Cria relatório profissional em PDF
- 📊 **Gerar Excel**: Exporta dados para planilha

### **Resultados:**
- 📋 **Tabela Interativa**: Mostra todos os produtos encontrados
- 📊 **Status Bar**: Indica o status das operações
- 🔢 **Totalizadores**: Soma automática dos valores

## ⚠️ Solução de Problemas

### **Erro: Oracle Instant Client não encontrado**
```bash
# Baixar Oracle Instant Client 23.9
# Extrair para: C:\oracle\instantclient_23_9\
# Verificar se existe: oci.dll, oraociei23.dll, etc.
```

### **Erro: Conexão Oracle falhou**
```python
# Verificar configurações em relatorio_abc_oracle.py:
oracle_config = {
    'host': '10.0.0.10',
    'port': 1521,
    'service': 'WINT',
    'user': 'dicon',
    'password': 'wdicon01'
}
```

### **Erro: Módulo não encontrado**
```bash
pip install -r requirements_oracle.txt --user
```

## 📁 Arquivos do Sistema

```
relatorios-pag/
├── relatorio_abc_oracle.py          # Sistema principal
├── requirements_oracle.txt          # Dependências Python
├── executar_relatorio_oracle.bat    # Script de execução
├── README_ORACLE.md                 # Esta documentação
└── [arquivos gerados]
    ├── relatorio_abc_YYYYMMDD_HHMMSS.pdf
    └── relatorio_abc_YYYYMMDD_HHMMSS.xlsx
```

## 🎯 Diferenças da Versão Anterior

| **Aspecto** | **Versão Anterior** | **Versão Oracle** |
|-------------|-------------------|------------------|
| **Dados** | ❌ Simulados/Inventados | ✅ Reais do Oracle |
| **Departamentos** | ❌ Fixos/Inventados | ✅ Dinâmicos do PCDEPTO |
| **Produtos** | ❌ Lista fixa | ✅ Busca real no PCPRODUT |
| **Estoque** | ❌ Números aleatórios | ✅ PCEST real |
| **Vendas** | ❌ Simuladas | ✅ PCPEDC + PCPEDI |
| **Compras** | ❌ Simuladas | ✅ PCNFENT + PCMOV |
| **Filtros** | ❌ Básicos | ✅ Baseados nas tabelas reais |
| **Performance** | ❌ Dados fixos | ✅ Cache e otimização SQL |

## ✅ Status de Desenvolvimento

- [x] Conexão Oracle funcionando
- [x] Queries baseadas nos dashboards reais
- [x] Interface Tkinter moderna
- [x] Filtros de departamento dinâmicos
- [x] Busca por produto funcionando
- [x] Cálculos corretos de margem
- [x] PDF com layout profissional
- [x] Excel com dados completos
- [x] Tratamento de erros robusto
- [x] Documentação completa

## 🎉 Resultado Final

**SISTEMA 100% FUNCIONAL E CONECTADO AO ORACLE REAL!**

Agora você tem um relatório ABC que:
- 🔗 **Conecta ao WinThor real**
- 📊 **Usa dados reais das tabelas**
- 🎯 **Filtros baseados na documentação**
- 📄 **PDF profissional**
- 💯 **Cálculos corretos de margem**
