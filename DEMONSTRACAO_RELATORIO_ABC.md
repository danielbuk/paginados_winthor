# 📊 Demonstração do Relatório ABC Integrado

## 🎯 **O que é o Relatório ABC?**

O **Relatório ABC** é uma ferramenta de análise de produtos que classifica automaticamente os itens em três categorias:

- **🟢 Categoria A**: Produtos de alto valor (80% do faturamento)
- **🟡 Categoria B**: Produtos de médio valor (15% do faturamento)  
- **🔴 Categoria C**: Produtos de baixo valor (5% do faturamento)

## 🚀 **Como Usar no Sistema Unificado**

### **Passo 1: Abrir o Sistema**
```bash
cd paginados_winthor
python main.py
```

### **Passo 2: Ir para a Aba "📊 Relatório ABC"**
- Clique na terceira aba do sistema
- Interface completa do relatório ABC

### **Passo 3: Configurar Filtros**
- **Departamento**: Selecione "Todos" ou um específico
- **Período**: Escolha entre 7, 15, 30, 60 ou 90 dias

### **Passo 4: Gerar Relatório**
- Clique em "🔄 Gerar Relatório"
- Aguarde o processamento (Oracle + VILOG)

## 📊 **Colunas do Relatório**

| Coluna | Descrição | Fonte |
|--------|-----------|-------|
| **Pos.** | Posição no ranking | Calculado |
| **Código** | Código do produto | Oracle |
| **Produto** | Nome do produto | Oracle |
| **Estoque VILOG (CX)** | Estoque em caixas | VILOG |
| **Valor Entrada** | Valor de compra total | Oracle |
| **Qtd. Venda** | Quantidade vendida | Oracle |
| **Valor Venda** | Faturamento total | Oracle |
| **Margem %** | Margem de lucro | Calculado |
| **Class. ABC** | Categoria A/B/C | Automático |

## 🔍 **Exemplos de Uso**

### **Análise de Produtos A (Alto Valor)**
- Identificar produtos mais lucrativos
- Planejar estoque para produtos prioritários
- Focar estratégias de venda

### **Análise de Produtos C (Baixo Valor)**
- Identificar produtos com baixa performance
- Avaliar necessidade de reposição
- Otimizar mix de produtos

### **Análise por Departamento**
- Filtrar por "Bem Brasil", "Laticínios", "Frios"
- Comparar performance entre departamentos
- Planejamento específico por área

## 📈 **Funcionalidades Avançadas**

### **Exportação Excel**
- Clique em "📊 Exportar Excel"
- Escolha local para salvar
- Arquivo com todos os dados formatados

### **Integração VILOG**
- Estoque em tempo real
- Dados em caixas (não unidades)
- Atualização automática via Google Sheets

### **Cálculos Automáticos**
- Margem de lucro percentual
- Classificação ABC baseada em faturamento
- Ranking por valor de venda

## ⚡ **Vantagens do Sistema Integrado**

1. **✅ Dados Reais**: Oracle WinThor em tempo real
2. **✅ Estoque Atual**: VILOG integrado automaticamente
3. **✅ Classificação Automática**: ABC calculado instantaneamente
4. **✅ Filtros Flexíveis**: Departamento e período personalizáveis
5. **✅ Exportação**: Excel com formatação profissional
6. **✅ Interface Unificada**: Tudo em uma única janela

## 🔧 **Configuração Técnica**

### **Conexão Oracle**
- Host: 10.0.0.10
- Service: WINT
- Usuário: dicon
- Tabelas: PCVEND, PCCOMPR, PCPRODUT, PCDEPTO

### **Conexão VILOG**
- Google Sheets: "VILOG" > "CALCULADO"
- Coluna A: Código do produto
- Coluna E: Estoque em caixas

## 💡 **Dicas de Uso**

1. **Comece com período de 30 dias** para análise inicial
2. **Use filtros de departamento** para análises específicas
3. **Exporte para Excel** para análises detalhadas
4. **Monitore produtos C** para otimização de estoque
5. **Compare períodos** para análise de tendências

## 🎉 **Resultado Esperado**

Após gerar o relatório, você terá:
- **Ranking completo** de produtos por valor
- **Classificação ABC** automática
- **Estoque VILOG** integrado
- **Margens de lucro** calculadas
- **Dados exportáveis** para Excel

---

**O Relatório ABC agora é uma ferramenta poderosa de análise de produtos integrada ao sistema unificado!** 🚀
