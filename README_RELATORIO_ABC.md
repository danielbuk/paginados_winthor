# 📊 Sistema de Relatório ABC - Venda e Margem por Produto/Fornecedor

## 🎯 Descrição

Sistema completo para geração de relatórios ABC de Venda e Margem por Produto/Fornecedor, similar ao relatório 123 do sistema WinThor. Permite filtrar dados por departamento, fornecedor, produto específico e gerar PDFs profissionais paginados.

## ✨ Funcionalidades

### 🔍 Filtros Disponíveis
- **Período**: Seleção de data início e fim
- **Departamento**: Filtro por departamento específico
- **Fornecedor**: Filtro por fornecedor específico
- **Produto Específico**: Busca por nome/código de produto
- **Ordenação**: Por valor de venda, entrada, margem de lucro ou contribuição

### 📊 Dados do Relatório
- **Código e Descrição do Produto**
- **Embalagem**
- **Qt. Est. (Caixas)**: Quantidade em estoque em caixas
- **Vl. Estoque (R$)**: Valor do estoque atual
- **Qt. Ent. (Caixas Compradas)**: Quantidade em caixas que foi comprada no período
- **Vl. Entrada (R$ Comprado)**: Valor em reais gasto na compra dos produtos
- **Qt. Venda (Caixas Vendidas)**: Quantidade em caixas que foi vendida no período
- **Vl. Venda (Faturamento - Devolução)**: Faturamento líquido (vendas menos devoluções)
- **Margem Lucro (%)**: Margem de lucro percentual nas vendas
- **Análise ABC (Classificação A, B, C)**

### 📄 Geração de PDF
- **Formato A4 Paisagem**: Otimizado para relatórios
- **Paginação Automática**: Quebra de páginas inteligente
- **Cabeçalhos Repetidos**: Cabeçalhos em todas as páginas
- **Formatação Profissional**: Cores, estilos e layout corporativo
- **Totais e Percentuais**: Cálculos automáticos

## 🚀 Como Executar

### Opção 1: Arquivo Batch (Recomendado)
1. Dê duplo clique no arquivo `executar_relatorio_abc.bat`
2. Aguarde a instalação das dependências (primeira execução)
3. O navegador abrirá automaticamente em `http://localhost:8501`

### Opção 2: Linha de Comando
```bash
cd relatorios-pag
pip install -r requirements_relatorio_abc.txt
streamlit run relatorio_abc_venda_margem.py
```

## 📋 Como Usar

### 1. Configurar Filtros
- Use a barra lateral para configurar os filtros desejados
- Selecione o período de análise
- Escolha departamento e fornecedor (ou deixe "Todos")
- Digite o nome de um produto específico (opcional)
- Escolha o tipo de ordenação

### 2. Aplicar Filtros
- Clique em "🔍 Aplicar Filtros"
- Os dados serão filtrados e exibidos na tela

### 3. Gerar PDF
- Clique em "📄 Gerar Relatório PDF"
- Aguarde a geração (pode demorar alguns segundos)
- Clique em "💾 Baixar PDF" para salvar o arquivo

### 4. Visualizar Análises
- **Métricas Principais**: Total de produtos, valores em estoque, vendas e margem
- **Gráficos**: Top 10 produtos, distribuição de margem
- **Análise ABC**: Classificação A, B e C dos produtos
- **Tabela de Dados**: Visualização completa dos dados filtrados

## 🏗️ Estrutura do Sistema

### Arquivos Principais
- `relatorio_abc_venda_margem.py` - Sistema principal
- `executar_relatorio_abc.bat` - Executável Windows
- `requirements_relatorio_abc.txt` - Dependências Python
- `README_RELATORIO_ABC.md` - Este arquivo

### Classes e Funções
- **`RelatorioABCVendaMargem`**: Classe principal do sistema
- **`_criar_dados_exemplo()`**: Gera dados de exemplo realistas
- **`aplicar_filtros()`**: Aplica filtros aos dados
- **`gerar_pdf()`**: Gera PDF profissional com ReportLab

## 📊 Exemplo de Dados

O sistema inclui dados de exemplo baseados no relatório real:
- **10 produtos** de batata congelada
- **3 departamentos**: Congelados, Refrigerados, Secos
- **3 fornecedores** fictícios
- **Dados realistas** de estoque, entrada, venda e margem

## 🔧 Personalização

### Adicionar Novos Produtos
Edite a função `_criar_dados_exemplo()` para incluir:
- Novos nomes de produtos
- Novas embalagens
- Novos departamentos
- Novos fornecedores

### Modificar Layout do PDF
Edite a função `gerar_pdf()` para:
- Alterar cores e estilos
- Modificar tamanhos de fonte
- Adicionar novos campos
- Personalizar cabeçalhos

### Conectar com Banco de Dados
Substitua `_criar_dados_exemplo()` por:
- Conexão com SQL Server (WinThor)
- Conexão com Oracle
- Conexão com MySQL/PostgreSQL
- Leitura de arquivos CSV/Excel

## 📱 Interface Web

### Tecnologias Utilizadas
- **Streamlit**: Interface web moderna e responsiva
- **Plotly**: Gráficos interativos e profissionais
- **Pandas**: Manipulação e análise de dados
- **ReportLab**: Geração de PDFs profissionais

### Características da Interface
- **Design Responsivo**: Funciona em desktop e mobile
- **Tema Escuro/Claro**: Adapta-se ao sistema
- **Navegação Intuitiva**: Sidebar com filtros organizados
- **Feedback Visual**: Indicadores de carregamento e sucesso

## 🚨 Solução de Problemas

### Erro: "Python não encontrado"
- Instale o Python 3.8+ do site oficial
- Adicione Python ao PATH do sistema

### Erro: "Dependências não encontradas"
- Execute: `pip install -r requirements_relatorio_abc.txt`
- Verifique se o pip está atualizado

### Erro: "Porta 8501 em uso"
- Feche outras instâncias do Streamlit
- Use: `streamlit run relatorio_abc_venda_margem.py --server.port 8502`

### PDF não gera
- Verifique se ReportLab está instalado
- Confirme permissões de escrita na pasta
- Verifique se há dados para gerar o relatório

## 📈 Próximas Funcionalidades

### Planejadas
- **Exportação Excel**: Relatórios em formato .xlsx
- **Agendamento**: Geração automática de relatórios
- **Email**: Envio automático por email
- **Dashboard**: Mais gráficos e análises

### Sugestões
- **Integração WinThor**: Conexão direta com o sistema
- **Múltiplos Períodos**: Comparação entre períodos
- **Alertas**: Notificações de produtos com baixa margem
- **Relatórios Customizados**: Templates personalizáveis

## 📞 Suporte

Para dúvidas ou sugestões:
- Verifique este README
- Analise o código fonte
- Teste com dados de exemplo
- Consulte a documentação das bibliotecas

## 📄 Licença

Este sistema foi desenvolvido para uso interno da empresa. Todas as bibliotecas utilizadas seguem suas respectivas licenças open source.

---

**Desenvolvido com ❤️ para otimizar a análise de vendas e margem de produtos**
