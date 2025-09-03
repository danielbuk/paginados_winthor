import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, date
import plotly.express as px
import plotly.graph_objects as go
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io
import os
from typing import List, Dict, Any
import json

# Configuração da página Streamlit
st.set_page_config(
    page_title="Relatório ABC - Venda e Margem por Produto/Fornecedor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilos CSS personalizados
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f77b4, #ff7f0e);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #1f77b4;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .filter-section {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

class RelatorioABCVendaMargem:
    def __init__(self):
        self.dados_exemplo = self._criar_dados_exemplo()
        
    def _criar_dados_exemplo(self) -> pd.DataFrame:
        """Cria dados de exemplo baseados no relatório fornecido"""
        produtos = [
            "70 BAT CONG 9MM UAI 7X2KG",
            "69 BAT CONG 9MM MAIS BATATA 7X2KG", 
            "64 BAT CONG 7MM BEM BATATA 7X2KG",
            "65 BAT CONG 8MM BATATA NATURAL 7X2KG",
            "66 BAT CONG 10MM BATATA ESPECIAL 7X2KG",
            "67 BAT CONG 6MM BATATA PREMIUM 7X2KG",
            "68 BAT CONG 11MM BATATA GOURMET 7X2KG",
            "71 BAT CONG 5MM BATATA SELECT 7X2KG",
            "72 BAT CONG 12MM BATATA EXCLUSIVA 7X2KG",
            "73 BAT CONG 4MM BATATA ROYAL 7X2KG"
        ]
        
        embalagens = ["7X2KG", "5X3KG", "10X1.5KG", "8X2.5KG", "6X4KG"]
        departamentos = ["102 - CONGELADOS", "101 - REFRIGERADOS", "103 - SECOS"]
        fornecedores = ["FORNECEDOR A", "FORNECEDOR B", "FORNECEDOR C"]
        
        dados = []
        for i, produto in enumerate(produtos):
            # Gera dados realistas baseados no relatório
            qt_estoque = np.random.randint(1000, 200000)
            valor_estoque = qt_estoque * np.random.uniform(15, 20)
            qt_entrada = np.random.randint(5000, 100000)
            valor_entrada = qt_entrada * np.random.uniform(15, 18)
            qt_venda = np.random.randint(20000, 100000)
            valor_venda = qt_venda * np.random.uniform(17, 22)
            valor_contribuicao = valor_venda - valor_entrada
            margem_lucro = (valor_contribuicao / valor_venda) * 100 if valor_venda > 0 else 0
            
            dados.append({
                'cod_produto': produto,
                'embalagem': np.random.choice(embalagens),
                'departamento': np.random.choice(departamentos),
                'fornecedor': np.random.choice(fornecedores),
                'qt_estoque': qt_estoque,
                'valor_estoque': valor_estoque,
                'qt_entrada': qt_entrada,
                'valor_entrada': valor_entrada,
                'qt_venda': qt_venda,
                'valor_venda': valor_venda,
                'valor_contribuicao': valor_contribuicao,
                'margem_lucro': margem_lucro
            })
        
        df = pd.DataFrame(dados)
        
        # Calcula percentuais
        total_entrada = df['valor_entrada'].sum()
        total_venda = df['valor_venda'].sum()
        total_contribuicao = df['valor_contribuicao'].sum()
        
        df['perc_entrada'] = (df['valor_entrada'] / total_entrada * 100).round(2)
        df['perc_venda'] = (df['valor_venda'] / total_venda * 100).round(2)
        df['perc_contribuicao'] = (df['valor_contribuicao'] / total_contribuicao * 100).round(2)
        
        # Ordena por valor de venda (decrescente)
        df = df.sort_values('valor_venda', ascending=False).reset_index(drop=True)
        
        # Adiciona posição
        df['posicao'] = range(1, len(df) + 1)
        
        # Calcula percentual acumulado
        df['perc_acumulado'] = df['perc_venda'].cumsum().round(2)
        
        return df
    
    def aplicar_filtros(self, df: pd.DataFrame, filtros: Dict[str, Any]) -> pd.DataFrame:
        """Aplica filtros aos dados"""
        df_filtrado = df.copy()
        
        if filtros.get('departamento') and filtros['departamento'] != 'Todos':
            df_filtrado = df_filtrado[df_filtrado['departamento'] == filtros['departamento']]
            
        if filtros.get('fornecedor') and filtros['fornecedor'] != 'Todos':
            df_filtrado = df_filtrado[df_filtrado['fornecedor'] == filtros['fornecedor']]
            
        if filtros.get('produto_especifico'):
            df_filtrado = df_filtrado[
                df_filtrado['cod_produto'].str.contains(
                    filtros['produto_especifico'], 
                    case=False, 
                    na=False
                )
            ]
            
        if filtros.get('tipo_ordenacao'):
            if filtros['tipo_ordenacao'] == 'valor_venda':
                df_filtrado = df_filtrado.sort_values('valor_venda', ascending=False)
            elif filtros['tipo_ordenacao'] == 'valor_entrada':
                df_filtrado = df_filtrado.sort_values('valor_entrada', ascending=False)
            elif filtros['tipo_ordenacao'] == 'margem_lucro':
                df_filtrado = df_filtrado.sort_values('margem_lucro', ascending=False)
            elif filtros['tipo_ordenacao'] == 'valor_contribuicao':
                df_filtrado = df_filtrado.sort_values('valor_contribuicao', ascending=False)
        
        # Recalcula posições e percentuais após filtros
        df_filtrado = df_filtrado.reset_index(drop=True)
        df_filtrado['posicao'] = range(1, len(df_filtrado) + 1)
        
        if len(df_filtrado) > 0:
            total_entrada = df_filtrado['valor_entrada'].sum()
            total_venda = df_filtrado['valor_venda'].sum()
            total_contribuicao = df_filtrado['valor_contribuicao'].sum()
            
            df_filtrado['perc_entrada'] = (df_filtrado['valor_entrada'] / total_entrada * 100).round(2)
            df_filtrado['perc_venda'] = (df_filtrado['valor_venda'] / total_venda * 100).round(2)
            df_filtrado['perc_contribuicao'] = (df_filtrado['valor_contribuicao'] / total_contribuicao * 100).round(2)
            df_filtrado['perc_acumulado'] = df_filtrado['perc_venda'].cumsum().round(2)
        
        return df_filtrado
    
    def _formatar_valor_brasileiro(self, valor: float) -> str:
        """Formata valor para formato brasileiro (R$ 1.234,56)"""
        if valor == 0:
            return "R$ 0,00"
        
        # Converte para string com 2 casas decimais
        valor_str = f"{valor:,.2f}"
        
        # Substitui vírgula por ponto e vice-versa para formato brasileiro
        partes = valor_str.split('.')
        if len(partes) == 2:
            inteiro = partes[0].replace(',', '')
            decimal = partes[1]
            
            # Adiciona pontos para milhares
            if len(inteiro) > 3:
                inteiro_formatado = ''
                for i, digito in enumerate(reversed(inteiro)):
                    if i > 0 and i % 3 == 0:
                        inteiro_formatado = '.' + inteiro_formatado
                    inteiro_formatado = digito + inteiro_formatado
            else:
                inteiro_formatado = inteiro
            
            return f"R$ {inteiro_formatado},{decimal}"
        else:
            return f"R$ {valor_str}"
    
    def _formatar_numero_brasileiro(self, valor: float) -> str:
        """Formata número para formato brasileiro (1.234)"""
        if valor == 0:
            return "0"
        
        valor_str = f"{valor:,.0f}"
        return valor_str.replace(',', '.')
    
    def gerar_pdf(self, df: pd.DataFrame, filtros: Dict[str, Any]) -> bytes:
        """Gera PDF do relatório com formatação brasileira e layout melhorado"""
        buffer = io.BytesIO()
        
        # Cria o documento PDF em A4 paisagem com margens otimizadas
        doc = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=1.5*cm,
            leftMargin=1.5*cm,
            topMargin=3*cm,  # Aumentado para dar mais espaço no topo
            bottomMargin=1.5*cm
        )
        
        # Estilos melhorados
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=18,  # Aumentado
            spaceAfter=25,  # Aumentado
            alignment=TA_CENTER,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
        
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Heading2'],
            fontSize=14,  # Aumentado
            spaceAfter=20,  # Aumentado
            alignment=TA_CENTER,
            textColor=colors.darkblue,
            fontName='Helvetica-Bold'
        )
        
        header_style = ParagraphStyle(
            'CustomHeader',
            parent=styles['Normal'],
            fontSize=11,  # Aumentado
            spaceAfter=8,  # Aumentado
            alignment=TA_LEFT,
            textColor=colors.darkblue,
            fontName='Helvetica'
        )
        
        # Conteúdo do PDF
        story = []
        
        # Título principal
        story.append(Paragraph("123 - ABC de Venda e Margem por Produto/Fornecedor", title_style))
        story.append(Paragraph("Distribuição e Varejo (Linha WinThor)", subtitle_style))
        
        # Informações do relatório em duas colunas
        info_data_esquerda = [
            f"Período de Faturamento: {filtros.get('data_inicio', '01/08/2025')} a {filtros.get('data_fim', '31/08/2025')}",
            f"Ordenado por: {filtros.get('tipo_ordenacao', 'Valor de Venda')}",
            f"Tipo: Por Produto",
            f"Observações: Produtos Ativos"
        ]
        
        info_data_direita = [
            f"Departamento: {filtros.get('departamento', 'Todos')}",
            f"Fornecedor: {filtros.get('fornecedor', 'Todos')}",
            f"Data de Geração: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            f"Total de Produtos: {len(df)}"
        ]
        
        # Cria tabela de informações
        info_table_data = []
        for i in range(max(len(info_data_esquerda), len(info_data_direita))):
            esq = info_data_esquerda[i] if i < len(info_data_esquerda) else ""
            dir = info_data_direita[i] if i < len(info_data_direita) else ""
            info_table_data.append([esq, dir])
        
        info_table = Table(info_table_data, colWidths=[doc.width/2-1*cm, doc.width/2-1*cm])
        info_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ('GRID', (0, 0), (-1, -1), 0, colors.white),  # Sem bordas
        ]))
        
        story.append(info_table)
        story.append(Spacer(1, 25))  # Espaçamento aumentado
        
        # Cabeçalho da tabela principal - Organizando conforme solicitado
        headers = [
            'Pos.', 'Cód. Produto', 'Embalagem', 
            'Qt. Est.\n(Caixas)', 'Vl. Estoque\n(R$)', 
            'Qt. Ent.\n(Caixas\nCompradas)', 'Vl. Entrada\n(R$ Comprado)', '%',
            'Qt. Venda\n(Caixas\nVendidas)', 'Vl. Venda\n(Faturamento\n- Devolução)', '%',
            'Vl. Contrib.\n(R$)', 'Margem\nLucro (%)', '% MC', '% Acum.'
        ]
        
        # Dados da tabela com formatação brasileira
        table_data = [headers]
        
        for _, row in df.iterrows():
            table_row = [
                str(row['posicao']),
                str(row['cod_produto'])[:35] + '...' if len(str(row['cod_produto'])) > 35 else str(row['cod_produto']),
                str(row['embalagem']),
                self._formatar_numero_brasileiro(row['qt_estoque']),
                self._formatar_valor_brasileiro(row['valor_estoque']),
                self._formatar_numero_brasileiro(row['qt_entrada']),
                self._formatar_valor_brasileiro(row['valor_entrada']),
                f"{row['perc_entrada']:.2f}%",
                self._formatar_numero_brasileiro(row['qt_venda']),
                self._formatar_valor_brasileiro(row['valor_venda']),
                f"{row['perc_venda']:.2f}%",
                self._formatar_valor_brasileiro(row['valor_contribuicao']),
                f"{row['margem_lucro']:.2f}%",
                f"{row['perc_contribuicao']:.2f}%",
                f"{row['perc_acumulado']:.2f}%"
            ]
            table_data.append(table_row)
        
        # Totais com formatação brasileira
        totais = [
            'TOTAIS',
            '',
            '',
            self._formatar_numero_brasileiro(df['qt_estoque'].sum()),
            self._formatar_valor_brasileiro(df['valor_estoque'].sum()),
            self._formatar_numero_brasileiro(df['qt_entrada'].sum()),
            self._formatar_valor_brasileiro(df['valor_entrada'].sum()),
            "100,00%",
            self._formatar_numero_brasileiro(df['qt_venda'].sum()),
            self._formatar_valor_brasileiro(df['valor_venda'].sum()),
            "100,00%",
            self._formatar_valor_brasileiro(df['valor_contribuicao'].sum()),
            f"{(df['valor_contribuicao'].sum() / df['valor_venda'].sum() * 100):.2f}".replace('.', ',') + "%",
            "100,00%",
            "100,00%"
        ]
        table_data.append(totais)
        
        # Cria a tabela principal com larguras otimizadas para os novos cabeçalhos
        col_widths = [
            0.8*cm,  # Pos.
            4.0*cm,  # Cód. Produto
            1.2*cm,  # Embalagem
            1.6*cm,  # Qt. Est. (Caixas)
            1.8*cm,  # Vl. Estoque (R$)
            1.8*cm,  # Qt. Ent. (Caixas Compradas)
            2.0*cm,  # Vl. Entrada (R$ Comprado)
            0.8*cm,  # %
            1.8*cm,  # Qt. Venda (Caixas Vendidas)
            2.2*cm,  # Vl. Venda (Faturamento - Devolução)
            0.8*cm,  # %
            1.8*cm,  # Vl. Contrib. (R$)
            1.4*cm,  # Margem Lucro (%)
            1.0*cm,  # % MC
            1.0*cm   # % Acum.
        ]
        
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        
        # Estilo da tabela melhorado
        table_style = TableStyle([
            # Cabeçalho com suporte a múltiplas linhas
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('VALIGN', (0, 0), (-1, 0), 'MIDDLE'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),  # Reduzido para caber melhor
            ('BOTTOMPADDING', (0, 0), (-1, 0), 18),  # Aumentado para cabeçalhos multi-linha
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            
            # Linha de totais
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 12),
            ('TOPPADDING', (0, -1), (-1, -1), 8),
            
            # Bordas e grid
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('LINEBELOW', (0, 0), (-1, 0), 1, colors.black),
            ('LINEABOVE', (0, -1), (-1, -1), 1, colors.black),
            
            # Dados
            ('FONTSIZE', (0, 1), (-1, -2), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -2), 8),
            ('TOPPADDING', (0, 1), (-1, -2), 6),
            
            # Alinhamentos específicos
            ('ALIGN', (0, 1), (0, -2), 'CENTER'),  # Posição
            ('ALIGN', (1, 1), (1, -2), 'LEFT'),     # Cód. Produto
            ('ALIGN', (2, 1), (2, -2), 'CENTER'),   # Embalagem
            ('ALIGN', (3, 1), (3, -2), 'RIGHT'),    # Qt. Est.
            ('ALIGN', (4, 1), (4, -2), 'RIGHT'),    # VI Est. Fin.
            ('ALIGN', (5, 1), (5, -2), 'RIGHT'),    # Qt. Ent.
            ('ALIGN', (6, 1), (6, -2), 'RIGHT'),    # VI Entrada
            ('ALIGN', (7, 1), (7, -2), 'CENTER'),  # %
            ('ALIGN', (8, 1), (8, -2), 'RIGHT'),    # Qt. Venda
            ('ALIGN', (9, 1), (9, -2), 'RIGHT'),    # VI Venda
            ('ALIGN', (10, 1), (10, -2), 'CENTER'), # %
            ('ALIGN', (11, 1), (11, -2), 'RIGHT'),  # VI Contrib.
            ('ALIGN', (12, 1), (12, -2), 'CENTER'), # % Luc.
            ('ALIGN', (13, 1), (13, -2), 'CENTER'), # % MC
            ('ALIGN', (14, 1), (14, -2), 'CENTER'), # % Acum.
            
            # Alinhamentos para totais
            ('ALIGN', (0, -1), (1, -1), 'LEFT'),
            ('ALIGN', (2, -1), (2, -1), 'CENTER'),
            ('ALIGN', (3, -1), (14, -1), 'RIGHT'),
        ])
        
        table.setStyle(table_style)
        story.append(table)
        
        # Gera o PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()

def main():
    # Cabeçalho principal
    st.markdown("""
    <div class="main-header">
        <h1>📊 Relatório ABC - Venda e Margem por Produto/Fornecedor</h1>
        <p>Sistema de Geração de Relatórios Paginados - Distribuição e Varejo (Linha WinThor)</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Inicializa o sistema
    if 'relatorio' not in st.session_state:
        st.session_state.relatorio = RelatorioABCVendaMargem()
    
    relatorio = st.session_state.relatorio
    
    # Sidebar com filtros
    with st.sidebar:
        st.header("🔍 Filtros de Pesquisa")
        
        # Filtros básicos
        st.subheader("Período")
        col1, col2 = st.columns(2)
        with col1:
            data_inicio = st.date_input("Data Início", value=date(2025, 8, 1))
        with col2:
            data_fim = st.date_input("Data Fim", value=date(2025, 8, 31))
        
        st.subheader("Filtros de Produto")
        departamento = st.selectbox(
            "Departamento",
            ["Todos"] + list(relatorio.dados_exemplo['departamento'].unique())
        )
        
        fornecedor = st.selectbox(
            "Fornecedor",
            ["Todos"] + list(relatorio.dados_exemplo['fornecedor'].unique())
        )
        
        produto_especifico = st.text_input("Produto Específico (opcional)")
        
        st.subheader("Ordenação")
        tipo_ordenacao = st.selectbox(
            "Ordenar por",
            [
                ("valor_venda", "Valor de Venda"),
                ("valor_entrada", "Valor de Entrada"),
                ("margem_lucro", "Margem de Lucro"),
                ("valor_contribuicao", "Valor de Contribuição")
            ],
            format_func=lambda x: x[1]
        )
        
        # Botão para aplicar filtros
        if st.button("🔍 Aplicar Filtros", type="primary", use_container_width=True):
            st.session_state.filtros_aplicados = True
        
        st.divider()
        
        # Informações do sistema
        st.info("💡 **Dicas de Uso:**\n\n"
                "• Use os filtros para refinar sua pesquisa\n"
                "• O relatório será ordenado conforme sua seleção\n"
                "• Clique em 'Gerar PDF' para baixar o relatório completo")
        
        st.markdown("📊 **Colunas do Relatório:**")
        st.markdown("""
        - **Qt. Est. (Caixas)**: Quantidade em estoque em caixas
        - **Qt. Ent. (Caixas Compradas)**: Quantidade em caixas que foi comprada
        - **Vl. Entrada (R$ Comprado)**: Valor em reais que foi gasto na compra
        - **Qt. Venda (Caixas Vendidas)**: Quantidade em caixas que foi vendida
        - **Vl. Venda (Faturamento - Devolução)**: Faturamento líquido (vendas menos devoluções)
        - **Margem Lucro (%)**: Margem de lucro nas vendas
        """)
    
    # Área principal
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total de Produtos",
            f"{len(relatorio.dados_exemplo):,}",
            help="Quantidade total de produtos no sistema"
        )
    
    with col2:
        st.metric(
            "Valor Total em Estoque",
            f"R$ {relatorio.dados_exemplo['valor_estoque'].sum():,.2f}",
            help="Valor total do estoque atual"
        )
    
    with col3:
        st.metric(
            "Valor Total de Vendas",
            f"R$ {relatorio.dados_exemplo['valor_venda'].sum():,.2f}",
            help="Valor total das vendas no período"
        )
    
    with col4:
        st.metric(
            "Margem Média",
            f"{(relatorio.dados_exemplo['valor_contribuicao'].sum() / relatorio.dados_exemplo['valor_venda'].sum() * 100):.2f}%",
            help="Margem de lucro média dos produtos"
        )
    
    # Aplicar filtros se solicitado
    if st.session_state.get('filtros_aplicados', False):
        filtros = {
            'data_inicio': data_inicio.strftime('%d/%m/%Y'),
            'data_fim': data_fim.strftime('%d/%m/%Y'),
            'departamento': departamento,
            'fornecedor': fornecedor,
            'produto_especifico': produto_especifico,
            'tipo_ordenacao': tipo_ordenacao[0]
        }
        
        dados_filtrados = relatorio.aplicar_filtros(relatorio.dados_exemplo, filtros)
        
        # Botão para gerar PDF
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("📄 Gerar Relatório PDF", type="primary", use_container_width=True):
                with st.spinner("Gerando PDF..."):
                    pdf_bytes = relatorio.gerar_pdf(dados_filtrados, filtros)
                    
                    # Nome do arquivo
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"Relatorio_ABC_Venda_Margem_{timestamp}.pdf"
                    
                    # Botão de download
                    st.download_button(
                        label="💾 Baixar PDF",
                        data=pdf_bytes,
                        file_name=filename,
                        mime="application/pdf",
                        use_container_width=True
                    )
        
        # Exibir dados filtrados
        st.subheader("📋 Dados Filtrados")
        
        # Formatação dos dados para exibição
        df_exibicao = dados_filtrados.copy()
        df_exibicao['valor_estoque'] = df_exibicao['valor_estoque'].apply(lambda x: f"R$ {x:,.2f}")
        df_exibicao['valor_entrada'] = df_exibicao['valor_entrada'].apply(lambda x: f"R$ {x:,.2f}")
        df_exibicao['valor_venda'] = df_exibicao['valor_venda'].apply(lambda x: f"R$ {x:,.2f}")
        df_exibicao['valor_contribuicao'] = df_exibicao['valor_contribuicao'].apply(lambda x: f"R$ {x:,.2f}")
        df_exibicao['margem_lucro'] = df_exibicao['margem_lucro'].apply(lambda x: f"{x:.2f}%")
        
        # Seleciona colunas para exibição
        colunas_exibicao = [
            'posicao', 'cod_produto', 'embalagem', 'qt_estoque', 'valor_estoque',
            'qt_entrada', 'valor_entrada', 'qt_venda', 'valor_venda', 
            'valor_contribuicao', 'margem_lucro'
        ]
        
        st.dataframe(
            df_exibicao[colunas_exibicao],
            use_container_width=True,
            hide_index=True
        )
        
        # Gráficos
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📈 Top 10 Produtos por Valor de Venda")
            top_10 = dados_filtrados.head(10)
            fig_vendas = px.bar(
                top_10,
                x='cod_produto',
                y='valor_venda',
                title="Top 10 - Valor de Vendas",
                labels={'valor_venda': 'Valor de Venda (R$)', 'cod_produto': 'Produto'}
            )
            fig_vendas.update_xaxes(tickangle=45)
            st.plotly_chart(fig_vendas, use_container_width=True)
        
        with col2:
            st.subheader("💰 Distribuição de Margem de Lucro")
            fig_margem = px.histogram(
                dados_filtrados,
                x='margem_lucro',
                nbins=20,
                title="Distribuição de Margem de Lucro (%)",
                labels={'margem_lucro': 'Margem de Lucro (%)'}
            )
            st.plotly_chart(fig_margem, use_container_width=True)
        
        # Análise ABC
        st.subheader("🎯 Análise ABC - Classificação por Valor de Venda")
        
        # Calcula classes ABC
        total_venda = dados_filtrados['valor_venda'].sum()
        dados_filtrados['perc_acumulado'] = (dados_filtrados['valor_venda'].cumsum() / total_venda * 100)
        
        def classificar_abc(perc_acumulado):
            if perc_acumulado <= 80:
                return 'A'
            elif perc_acumulado <= 95:
                return 'B'
            else:
                return 'C'
        
        dados_filtrados['classe_abc'] = dados_filtrados['perc_acumulado'].apply(classificar_abc)
        
        # Estatísticas por classe
        col1, col2, col3 = st.columns(3)
        
        with col1:
            classe_a = dados_filtrados[dados_filtrados['classe_abc'] == 'A']
            st.metric(
                "Classe A (≤80%)",
                f"{len(classe_a)} produtos",
                f"R$ {classe_a['valor_venda'].sum():,.2f}"
            )
        
        with col2:
            classe_b = dados_filtrados[dados_filtrados['classe_abc'] == 'B']
            st.metric(
                "Classe B (80-95%)",
                f"{len(classe_b)} produtos",
                f"R$ {classe_b['valor_venda'].sum():,.2f}"
            )
        
        with col3:
            classe_c = dados_filtrados[dados_filtrados['classe_abc'] == 'C']
            st.metric(
                "Classe C (>95%)",
                f"{len(classe_c)} produtos",
                f"R$ {classe_c['valor_venda'].sum():,.2f}"
            )
        
        # Gráfico de pizza das classes ABC
        fig_abc = px.pie(
            dados_filtrados.groupby('classe_abc')['valor_venda'].sum().reset_index(),
            values='valor_venda',
            names='classe_abc',
            title="Distribuição ABC por Valor de Venda",
            color_discrete_map={'A': '#FF6B6B', 'B': '#4ECDC4', 'C': '#45B7D1'}
        )
        st.plotly_chart(fig_abc, use_container_width=True)
        
        # Reset dos filtros
        if st.button("🔄 Limpar Filtros"):
            st.session_state.filtros_aplicados = False
            st.rerun()
    
    else:
        # Tela inicial
        st.info("👆 **Use a barra lateral para configurar os filtros e clicar em 'Aplicar Filtros'**")
        
        # Exibe dados de exemplo
        st.subheader("📊 Dados de Exemplo (Primeiros 5 registros)")
        st.dataframe(
            relatorio.dados_exemplo.head()[['posicao', 'cod_produto', 'embalagem', 'qt_estoque', 'valor_estoque', 'qt_venda', 'valor_venda', 'margem_lucro']],
            use_container_width=True,
            hide_index=True
        )

if __name__ == "__main__":
    main()
