# 🏢 Central de Relatórios PAG - Sistema Unificado

## ✅ **PROBLEMA RESOLVIDO E SISTEMA EXPANDIDO!**

O erro do arquivo JSON foi corrigido e o sistema foi transformado em uma **Central de Relatórios Completa** com integração Oracle + VILOG!

## 🚀 **Como Executar (RECOMENDADO)**

### Opção 1: Sistema Unificado (Interface com Abas)
```bash
cd paginados_winthor
python main.py
```

### Opção 2: Arquivo Batch (Windows)
```bash
# Duplo clique no arquivo:
executar_sistema_unificado.bat
```

### Opção 3: Interfaces Individuais
```bash
# Apenas Produtos Sem Venda
python produtos_semvenda_interface.py

# Apenas Falta de Produtos
python falta_produtos_interface.py

# Apenas Relatório ABC
python relatorio_abc_oracle.py
```

## 🔧 **Correções e Melhorias Implementadas**

1. **✅ Arquivo JSON**: Caminho relativo corrigido
2. **✅ Sistema Unificado**: Interface com abas integrada
3. **✅ Relatório ABC Integrado**: Oracle + VILOG em uma única aba
4. **✅ Arquivo Batch**: Execução automática no Windows
5. **✅ Estoque VILOG**: Integrado em todos os relatórios

## 📁 **Arquivos Principais**

- **`main.py`** - Sistema unificado com 3 abas (RECOMENDADO)
- **`relatorio_abc_integrado.py`** - Módulo ABC com Oracle + VILOG
- **`google_sheets_api.py`** - API do Google Sheets (CORRIGIDO)
- **`produtos_semvenda_interface.py`** - Interface de produtos sem venda
- **`falta_produtos_interface.py`** - Interface de falta de produtos
- **`executar_sistema_unificado.bat`** - Execução automática no Windows

## 🎯 **Funcionalidades da Central de Relatórios**

### 📦 **Aba 1: Produtos Sem Venda**
- Filtros por departamento, dias sem venda, estoque
- Geração de relatórios PDF
- Visualização de estoques DICON e VILOG
- Análise completa de produtos parados

### 🔍 **Aba 2: Falta de Produtos**
- Busca por departamento ou nome
- Seleção de produtos
- Relatórios personalizados
- Integração com estoque VILOG

### 📊 **Aba 3: Relatório ABC (NOVO!)**
- **Análise de vendas e margem** integrada
- **Dados reais do Oracle** WinThor
- **Estoque em caixas da VILOG**
- **Classificação automática A/B/C**
- **Exportação para Excel**
- **Filtros por departamento e período**

## 🔗 **Integração Oracle + VILOG**

### **Dados Oracle:**
- Vendas (PCVEND)
- Compras (PCCOMPR)
- Produtos (PCPRODUT)
- Departamentos (PCDEPTO)

### **Dados VILOG:**
- Estoque em caixas
- Atualização automática via Google Sheets
- Integração com todos os relatórios

## ⚙️ **Pré-requisitos**

- Python 3.7+
- Oracle Instant Client configurado
- Dependências: `pip install pandas openpyxl gspread google-auth`

## 💡 **Dicas Importantes**

1. **SEMPRE execute do diretório `paginados_winthor`**
2. **O relatório ABC agora puxa estoque da VILOG automaticamente**
3. **Todos os relatórios estão integrados em uma única interface**
4. **Exportação Excel funcional no relatório ABC**

## 🔍 **Solução do Erro Original**

O erro `[Errno 2] No such file or directory: 'tensile-proxy-468412-t2-dd576fcb8c22.json'` foi causado por:

1. **Problema**: Caminho relativo incorreto no código
2. **Solução**: Uso de `os.path.dirname(os.path.abspath(__file__))`
3. **Resultado**: Arquivo JSON encontrado corretamente

## 🆕 **Novidades do Sistema Unificado**

### **Relatório ABC Integrado:**
- ✅ Conexão direta com Oracle WinThor
- ✅ Estoque VILOG em caixas
- ✅ Classificação automática A/B/C
- ✅ Cálculo de margem de lucro
- ✅ Filtros por departamento e período
- ✅ Exportação Excel funcional
- ✅ Interface integrada ao sistema principal

### **Central de Relatórios:**
- ✅ 3 abas funcionais em uma única janela
- ✅ Navegação fácil entre relatórios
- ✅ Dados compartilhados entre módulos
- ✅ Interface moderna e responsiva

## ✅ **Status Atual**

- ✅ Sistema funcionando perfeitamente
- ✅ Conexão com Google Sheets funcionando
- ✅ Interface unificada com 3 abas
- ✅ Relatório ABC integrado Oracle + VILOG
- ✅ Arquivo batch para execução fácil
- ✅ Todas as dependências instaladas
- ✅ Exportação Excel funcional
- ✅ **CENTRAL DE RELATÓRIOS COMPLETA!**

---

## 🎉 **RESULTADO FINAL: CENTRAL DE RELATÓRIOS PAG!**

**O sistema agora é uma central completa de relatórios com:**
- **3 módulos integrados** em uma única interface
- **Dados Oracle + VILOG** em todos os relatórios
- **Relatório ABC avançado** com classificação automática
- **Exportação Excel** funcional
- **Interface moderna** com abas organizadas

**Transformamos um sistema simples em uma CENTRAL DE RELATÓRIOS PROFISSIONAL!** 🚀
