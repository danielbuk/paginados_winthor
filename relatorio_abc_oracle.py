#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Relatório ABC com Análise de Vendas x Margem
Conecta ao Oracle WinThor DICON para dados reais
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pandas as pd
import numpy as np
import oracledb
from datetime import datetime, date
from dateutil.relativedelta import relativedelta
from fpdf import FPDF
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
import os
import sys
import warnings
from google_sheets_api import get_vilog_stock_data

# Suprimir warnings do pandas sobre oracledb
warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy connectable")

class PDFRelatorioABCOracle(FPDF):
    """Classe para gerar PDF profissional do relatório ABC"""
    
    def __init__(self):
        super().__init__(orientation='L', unit='mm', format='A4')
        self.set_auto_page_break(auto=True, margin=25)
        
    def header(self):
        """Cabeçalho profissional do PDF"""
        # Logo/Nome da empresa
        self.set_font('Arial', 'B', 18)
        self.cell(0, 12, 'DICON DISTRIBUIDORA', 0, 1, 'L')
        
        # Título do relatório
        self.set_font('Arial', 'B', 14)
        self.cell(0, 8, 'RELATORIO ABC - ANALISE DE PERFORMANCE DE PRODUTOS', 0, 1, 'L')
        
        # Data e hora
        self.set_font('Arial', '', 9)
        self.cell(0, 6, f'Gerado em: {datetime.now().strftime("%d/%m/%Y as %H:%M")}', 0, 1, 'L')
        
        # Linha separadora
        self.ln(3)
        self.set_draw_color(0, 0, 0)
        self.line(10, self.get_y(), 287, self.get_y())
        self.ln(8)
    
    def footer(self):
        """Rodapé profissional do PDF"""
        self.set_y(-20)
        self.set_draw_color(0, 0, 0)
        self.line(10, self.get_y(), 287, self.get_y())
        self.ln(3)
        self.set_font('Arial', '', 8)
        self.cell(0, 5, f'Pagina {self.page_no()} - Relatorio ABC DICON + VILOG', 0, 0, 'C')
        self.set_font('Arial', 'I', 8)
        self.cell(0, 5, 'Documento confidencial - Uso interno', 0, 0, 'R')
    
    def formatar_valor_brasileiro(self, valor):
        """Formatar valor em formato brasileiro"""
        if pd.isna(valor) or valor == 0:
            return "R$ 0,00"
        return f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    
    def formatar_numero_brasileiro(self, numero):
        """Formatar número em formato brasileiro"""
        if pd.isna(numero) or numero == 0:
            return "0"
        return f"{numero:,.0f}".replace(',', '.')
    
    def adicionar_resumo_executivo(self, df, filtros):
        """Adiciona resumo executivo com KPIs principais"""
        self.set_font('Arial', 'B', 12)
        self.cell(0, 8, 'RESUMO EXECUTIVO', 0, 1, 'L')
        self.ln(2)
        
        # Calcular KPIs
        total_produtos = len(df)
        faturamento_total = df['valor_venda'].sum()
        margem_media = (df['valor_contribuicao'].sum() / df['valor_venda'].sum() * 100) if df['valor_venda'].sum() > 0 else 0
        estoque_total_valor = (df['qt_estoque'] * df['valor_entrada'] / df['qt_entrada']).sum() if df['qt_entrada'].sum() > 0 else 0
        
        # Informações do período
        self.set_font('Arial', 'B', 10)
        self.cell(60, 6, 'PERIODO ANALISADO:', 0, 0, 'L')
        self.set_font('Arial', '', 10)
        self.cell(0, 6, f"{filtros['data_inicio']} ate {filtros['data_fim']}", 0, 1, 'L')
        
        self.set_font('Arial', 'B', 10)
        self.cell(60, 6, 'DEPARTAMENTO:', 0, 0, 'L')
        self.set_font('Arial', '', 10)
        self.cell(0, 6, filtros.get('departamento', 'Todos os Departamentos'), 0, 1, 'L')
        
        self.ln(3)
        
        # KPIs em caixas
        self.set_font('Arial', 'B', 11)
        self.cell(0, 6, 'INDICADORES PRINCIPAIS:', 0, 1, 'L')
        self.ln(2)
        
        # Primeira linha de KPIs
        kpi_width = 67
        self.set_font('Arial', 'B', 9)
        
        # KPI 1: Total de Produtos
        self.cell(kpi_width, 4, 'PRODUTOS ANALISADOS', 1, 0, 'C')
        self.cell(kpi_width, 4, 'FATURAMENTO TOTAL', 1, 0, 'C')
        self.cell(kpi_width, 4, 'MARGEM MÉDIA', 1, 0, 'C')
        self.cell(kpi_width, 4, 'ESTOQUE TOTAL (CX)', 1, 1, 'C')
        
        self.set_font('Arial', 'B', 14)
        self.cell(kpi_width, 8, f'{total_produtos:,}'.replace(',', '.'), 1, 0, 'C')
        self.cell(kpi_width, 8, self.formatar_valor_brasileiro(faturamento_total), 1, 0, 'C')
        self.cell(kpi_width, 8, f'{margem_media:.2f}%'.replace('.', ','), 1, 0, 'C')
        self.cell(kpi_width, 8, f'{df["qt_estoque"].sum():,.0f}'.replace(',', '.'), 1, 1, 'C')
        
        self.ln(8)
    
    def adicionar_cabecalho_tabela(self):
        """Adiciona cabeçalho profissional da tabela"""
        # Título da seção
        self.set_font('Arial', 'B', 12)
        self.cell(0, 8, 'DETALHAMENTO POR PRODUTO', 0, 1, 'L')
        self.ln(3)
        
        larguras = [18, 22, 73, 28, 38, 30, 42, 24]
        
        headers = [
            'Pos.', 'Código', 'Nome do Produto', 
            'Est. Total\n(Caixas)', 'Vl. Comprado\n(R$)', 
            'Qt. Venda\n(Caixas)', 'Faturamento\n(R$)', 
            'Margem\n(%)'
        ]
        
        # Cabeçalho simples e limpo
        self.set_font('Arial', 'B', 9)
        self.set_fill_color(240, 240, 240)  # Cinza claro
        self.set_text_color(0, 0, 0)
        
        for i, (header, largura) in enumerate(zip(headers, larguras)):
            self.cell(largura, 12, header, 1, 0, 'C', True)
        
        self.ln()
        self.set_fill_color(255, 255, 255)  # Volta para branco
        return larguras
    
    def adicionar_linha_dados(self, dados, larguras, is_total=False):
        """Adiciona linha de dados à tabela de forma profissional"""
        altura_linha = 6
        y_start = self.get_y()
        
        # Verificar se precisa de nova página
        if y_start + altura_linha > self.h - 35:
            self.add_page()
            larguras = self.adicionar_cabecalho_tabela()
            y_start = self.get_y()
        
        # Configurar fonte e cor para linha total
        if is_total:
            self.set_font('Arial', 'B', 9)
            self.set_fill_color(230, 230, 230)  # Cinza mais claro para totais
        else:
            self.set_font('Arial', '', 8)
            self.set_fill_color(255, 255, 255)  # Branco para dados normais
        
        alinhamentos = ['C', 'C', 'L', 'R', 'R', 'R', 'R', 'C']
        
        # Adicionar dados
        for i, (dado, largura, align) in enumerate(zip(dados, larguras, alinhamentos)):
            # Truncar texto longo para caber na célula
            texto = str(dado)
            if i == 2:  # Nome do produto - 73mm permite ~36-38 caracteres
                if len(texto) > 38:
                    texto = texto[:35] + "..."
            elif i == 7 and len(texto) > 8:  # Margem % - célula menor
                texto = texto[:8]
            elif len(texto) > 15:
                texto = texto[:15]
            
            self.cell(largura, altura_linha, texto, 1, 0, align, is_total)
        
        self.ln()
        return larguras
    
    def gerar_relatorio(self, df, filtros, arquivo_saida="relatorio_abc.pdf"):
        """Gera o relatório completo profissional em PDF"""
        try:
            self.add_page()
            
            # Resumo executivo com KPIs
            self.adicionar_resumo_executivo(df, filtros)
            
            # Cabeçalho da tabela
            larguras = self.adicionar_cabecalho_tabela()
            
            # Dados dos produtos
            for _, row in df.iterrows():
                dados = [
                    str(row['posicao']),
                    str(row['codprod']),
                    str(row['nome_produto']),
                    self.formatar_numero_brasileiro(row['qt_estoque']),
                    self.formatar_valor_brasileiro(row['valor_entrada']),
                    self.formatar_numero_brasileiro(row['qt_venda']),
                    self.formatar_valor_brasileiro(row['valor_venda']),
                    f"{row['margem_lucro']:.2f}%".replace('.', ',')
                ]
                larguras = self.adicionar_linha_dados(dados, larguras)
            
            # Linha de totais
            self.ln(2)
            totais = [
                'TOTAIS',
                '',
                f'{len(df)} produtos',
                self.formatar_numero_brasileiro(df['qt_estoque'].sum()),
                self.formatar_valor_brasileiro(df['valor_entrada'].sum()),
                self.formatar_numero_brasileiro(df['qt_venda'].sum()),
                self.formatar_valor_brasileiro(df['valor_venda'].sum()),
                f"{(df['valor_contribuicao'].sum() / df['valor_venda'].sum() * 100):.2f}%".replace('.', ',')
            ]
            self.adicionar_linha_dados(totais, larguras, is_total=True)
            
            # Adicionar observações importantes
            self.ln(8)
            self.set_font('Arial', 'B', 10)
            self.cell(0, 6, 'OBSERVACOES IMPORTANTES:', 0, 1, 'L')
            self.set_font('Arial', '', 9)
            self.cell(0, 5, '- Estoque Total = Estoque DICON + Estoque VILOG (integracao automatica)', 0, 1, 'L')
            self.cell(0, 5, '- Margem calculada sobre faturamento liquido (vendas - devolucoes)', 0, 1, 'L')
            self.cell(0, 5, '- Produtos ordenados por faturamento (maior para menor)', 0, 1, 'L')
            
            self.output(arquivo_saida)
            return True
            
        except Exception as e:
            print(f"Erro ao gerar PDF: {e}")
            return False


class RelatorioABCOracle:
    """Sistema principal do Relatório ABC conectado ao Oracle"""
    
    def __init__(self, master=None):
        # Se master for None, criar janela própria (modo standalone)
        # Se master for fornecido, usar como componente integrado
        if master is None:
            self.root = tk.Tk()
            self.root.title("📊 Relatório ABC - Análise de Vendas e Margem (Oracle)")
            self.root.geometry("1400x800")
            self.master = self.root
            self.is_standalone = True
        else:
            self.master = master
            self.root = master
            self.is_standalone = False
        
        # Configuração do Oracle
        self.oracle_config = {
            'host': '10.0.0.10',
            'port': 1521,
            'service': 'WINT',
            'user': 'dicon',
            'password': 'wdicon01'
        }
        
        # Inicializar Oracle Client
        try:
            oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_9")
        except Exception as e:
            messagebox.showerror("Erro Oracle Client", f"Erro ao inicializar Oracle Client: {e}")
        
        # Variáveis de filtro
        self.departamento_var = tk.StringVar()
        self.produto_var = tk.StringVar()
        self.data_inicio_var = tk.StringVar()
        self.data_fim_var = tk.StringVar()
        
        # Dados
        self.dados_oracle = pd.DataFrame()
        self.dados_filtrados = pd.DataFrame()
        self.departamentos = {}
        self.estoque_vilog = {}
        
        # Frame principal para o componente
        self.main_frame = ttk.Frame(self.master, padding="10")
        
        self._criar_interface()
        self._carregar_departamentos()
    
    def get_frame(self):
        """Retorna o frame principal da interface para integração"""
        return self.main_frame
        
    def _get_db_connection(self):
        """Conecta ao banco Oracle"""
        try:
            dsn = f"{self.oracle_config['host']}:{self.oracle_config['port']}/{self.oracle_config['service']}"
            print(f"🔗 Tentando conectar ao Oracle: {dsn}")
            
            conn = oracledb.connect(
                user=self.oracle_config['user'], 
                password=self.oracle_config['password'], 
                dsn=dsn
            )
            
            print("✅ Conexão Oracle estabelecida com sucesso!")
            return conn
            
        except oracledb.Error as e:
            error_msg = f"Erro Oracle: {e}"
            print(f"❌ {error_msg}")
            messagebox.showerror("Erro de Conexão Oracle", error_msg)
            return None
        except Exception as e:
            error_msg = f"Erro geral de conexão: {e}"
            print(f"❌ {error_msg}")
            messagebox.showerror("Erro de Conexão", error_msg)
            return None
    
    def _carregar_departamentos(self):
        """Carrega departamentos reais do Oracle"""
        conn = self._get_db_connection()
        if not conn:
            # Departamentos padrão se não conseguir conectar
            self.departamentos = {
                "Todos os Departamentos": "ALL",
                "Bem Brasil": "102",
                "Laticínios": "104", 
                "Frios": "105"
            }
            self.depto_combo['values'] = list(self.departamentos.keys())
            self.departamento_var.set("Todos os Departamentos")
            return
            
        try:
            sql = "SELECT CODEPTO, DESCRICAO FROM PCDEPTO ORDER BY DESCRICAO"
            
            # Usar cursor para evitar warning do pandas
            cursor = conn.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            self.departamentos = {"Todos os Departamentos": "ALL"}
            for row in rows:
                self.departamentos[row[1]] = row[0]  # DESCRICAO: CODEPTO
            
            cursor.close()
            
            # Atualizar combobox
            self.depto_combo['values'] = list(self.departamentos.keys())
            self.departamento_var.set("Todos os Departamentos")
            
            print(f"✅ {len(self.departamentos)-1} departamentos carregados do Oracle")
            
        except Exception as e:
            print(f"⚠️ Erro ao carregar departamentos: {e}")
            # Usar departamentos padrão
            self.departamentos = {
                "Todos os Departamentos": "ALL",
                "Bem Brasil": "102",
                "Laticínios": "104", 
                "Frios": "105"
            }
            self.depto_combo['values'] = list(self.departamentos.keys())
            self.departamento_var.set("Todos os Departamentos")
        finally:
            if conn:
                conn.close()
    
    def _carregar_dados_oracle(self, data_inicio, data_fim, departamento_codigo="ALL", produto_filtro=""):
        """Carrega dados reais do Oracle baseado nos dashboards"""
        conn = self._get_db_connection()
        if not conn:
            return pd.DataFrame()
        
        try:
            # Filtro de departamento
            filtro_depto = ""
            if departamento_codigo != "ALL":
                filtro_depto = f"AND P.CODEPTO = {departamento_codigo}"
            
            # Filtro de produto
            filtro_produto = ""
            if produto_filtro:
                filtro_produto = f"AND UPPER(P.DESCRICAO) LIKE UPPER('%{produto_filtro}%')"
            
            # Query principal baseada nos dashboards
            sql = f"""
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
                  {filtro_depto}
                  {filtro_produto}
            ),
            VENDAS AS (
                SELECT 
                    I.CODPROD,
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, ROUND(NVL(I.QT, 0) * NVL(I.PVENDA, 0), 2)) ELSE 0 END) AS VALOR_BRUTO,
                    SUM(CASE WHEN NVL(I.BONIFIC, 'N') = 'N' THEN DECODE(C.CONDVENDA, 5, 0, 6, 0, 11, 0, 12, 0, NVL(I.QT, 0) * NVL(I.VLCUSTOFIN, 0)) ELSE 0 END) AS CUSTO_BRUTO,
                    SUM(CASE WHEN C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99) THEN I.QT ELSE 0 END) AS QT_VENDIDA
                FROM PCPEDC C 
                JOIN PCPEDI I ON C.NUMPED = I.NUMPED
                WHERE C.DATA BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                 AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
                  AND C.CODFILIAL IN ('1', '98') 
                  AND C.POSICAO = 'F' 
                  AND C.DTCANCEL IS NULL
                  AND C.CONDVENDA NOT IN (4, 8, 10, 13, 20, 98, 99)
                GROUP BY I.CODPROD
            ),
            DEVOLUCOES AS (
                SELECT D.CODPROD,
                       SUM(NVL(D.VLDEVOLUCAO, 0)) AS VALOR_DEVOLVIDO,
                       SUM(NVL(D.VLCUSTOFIN, 0)) AS CUSTO_DEVOLVIDO
                FROM VIEW_DEVOL_RESUMO_FATURAMENTO D
                WHERE D.DTENT BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                   AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
                GROUP BY D.CODPROD
            ),
            COMPRAS AS (
                SELECT 
                    M.CODPROD,
                    SUM(M.QT) AS QT_COMPRADA,
                    SUM(M.QT * M.PUNIT) AS VALOR_COMPRADO
                FROM PCNFENT N 
                JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
                WHERE N.DTENT BETWEEN TO_DATE('{data_inicio}', 'DD/MM/YYYY') 
                                   AND TO_DATE('{data_fim}', 'DD/MM/YYYY')
                  AND N.VLTOTAL > 0
                GROUP BY M.CODPROD
            )
            SELECT 
                E.CODPROD,
                E.DESCRICAO,
                E.EMBALAGEM,
                E.DEPARTAMENTO,
                E.QTUNITCX,
                CASE 
                    WHEN E.QTUNITCX > 0 THEN E.ESTOQUE_UNIDADES / E.QTUNITCX 
                    ELSE 0 
                END AS QT_ESTOQUE_CAIXAS,
                E.ESTOQUE_UNIDADES * NVL(E.CUSTOFIN, 0) AS VALOR_ESTOQUE,
                CASE 
                    WHEN C.QT_COMPRADA IS NOT NULL AND E.QTUNITCX > 0 
                    THEN C.QT_COMPRADA / E.QTUNITCX 
                    ELSE 0 
                END AS QT_ENTRADA_CAIXAS,
                NVL(C.VALOR_COMPRADO, 0) AS VALOR_ENTRADA,
                CASE 
                    WHEN V.QT_VENDIDA IS NOT NULL AND E.QTUNITCX > 0 
                    THEN V.QT_VENDIDA / E.QTUNITCX 
                    ELSE 0 
                END AS QT_VENDA_CAIXAS,
                (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) AS VALOR_VENDA,
                (NVL(V.CUSTO_BRUTO, 0) - NVL(D.CUSTO_DEVOLVIDO, 0)) AS CUSTO_VENDA
            FROM ESTOQUE_BASE E
            LEFT JOIN VENDAS V ON E.CODPROD = V.CODPROD
            LEFT JOIN DEVOLUCOES D ON E.CODPROD = D.CODPROD
            LEFT JOIN COMPRAS C ON E.CODPROD = C.CODPROD
            WHERE ((NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) > 0 OR NVL(C.VALOR_COMPRADO, 0) > 0 OR E.ESTOQUE_UNIDADES > 0)
            ORDER BY (NVL(V.VALOR_BRUTO, 0) - NVL(D.VALOR_DEVOLVIDO, 0)) DESC
            """
            
            # Usar cursor para evitar warning do pandas
            cursor = conn.cursor()
            cursor.execute(sql)
            rows = cursor.fetchall()
            
            # Obter nomes das colunas
            columns = [desc[0].lower() for desc in cursor.description]
            cursor.close()
            
            # Criar DataFrame manualmente
            df = pd.DataFrame(rows, columns=columns)
            
            if not df.empty:
                # Garantir que valores numéricos são float/int
                numeric_columns = ['qtunitcx', 'qt_estoque_caixas', 'valor_estoque', 
                                 'qt_entrada_caixas', 'valor_entrada', 'qt_venda_caixas', 
                                 'valor_venda', 'custo_venda']
                
                for col in numeric_columns:
                    if col in df.columns:
                        df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
                
                # Cálculos adicionais
                df['valor_contribuicao'] = df['valor_venda'] - df['custo_venda']
                df['margem_lucro'] = np.where(
                    df['valor_venda'] > 0,
                    (df['valor_contribuicao'] / df['valor_venda']) * 100,
                    0
                )
                
                # Adicionar posição
                df = df.reset_index(drop=True)
                df['posicao'] = df.index + 1
                
                # Renomear colunas para compatibilidade
                df = df.rename(columns={
                    'codprod': 'codprod',
                    'descricao': 'nome_produto',
                    'qt_estoque_caixas': 'qt_estoque',
                    'qt_entrada_caixas': 'qt_entrada',
                    'qt_venda_caixas': 'qt_venda'
                })
                
                print(f"✅ {len(df)} produtos carregados do Oracle")
            
            return df
            
        except oracledb.Error as e:
            error_msg = f"Erro Oracle SQL: {e}"
            print(f"❌ {error_msg}")
            messagebox.showerror("Erro SQL Oracle", error_msg)
            return pd.DataFrame()
        except Exception as e:
            error_msg = f"Erro geral SQL: {e}"
            print(f"❌ {error_msg}")
            messagebox.showerror("Erro SQL", error_msg)
            return pd.DataFrame()
        finally:
            if conn:
                conn.close()
                print("🔒 Conexão Oracle fechada")
    
    def _criar_interface(self):
        """Cria a interface principal"""
        # Configurar grid do frame principal
        if self.is_standalone:
            self.main_frame.pack(fill=tk.BOTH, expand=True)
        else:
            self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
            self.master.columnconfigure(0, weight=1)
            self.master.rowconfigure(0, weight=1)
        
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(3, weight=1)
        
        # Título
        title_frame = ttk.Frame(self.main_frame)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        title_label = ttk.Label(
            title_frame,
            text="📊 RELATÓRIO ABC - ANÁLISE DE VENDAS E MARGEM",
            font=("Arial", 16, "bold")
        )
        title_label.pack()
        
        subtitle_label = ttk.Label(
            title_frame,
            text="Sistema conectado ao Oracle WinThor DICON",
            font=("Arial", 10)
        )
        subtitle_label.pack()
        
        # Frame de filtros
        filtros_frame = ttk.LabelFrame(self.main_frame, text="🔧 Filtros", padding="15")
        filtros_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        filtros_frame.columnconfigure(1, weight=1)
        
        # Primeira linha de filtros
        filtros_row1 = ttk.Frame(filtros_frame)
        filtros_row1.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Departamento
        ttk.Label(filtros_row1, text="Departamento:").pack(side=tk.LEFT)
        self.depto_combo = ttk.Combobox(
            filtros_row1,
            textvariable=self.departamento_var,
            width=30,
            state="readonly"
        )
        self.depto_combo.pack(side=tk.LEFT, padx=(5, 20))
        
        # Produto específico
        ttk.Label(filtros_row1, text="Produto:").pack(side=tk.LEFT)
        produto_entry = ttk.Entry(
            filtros_row1,
            textvariable=self.produto_var,
            width=30
        )
        produto_entry.pack(side=tk.LEFT, padx=(5, 20))
        
        # Segunda linha de filtros - Datas
        filtros_row2 = ttk.Frame(filtros_frame)
        filtros_row2.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Data início
        ttk.Label(filtros_row2, text="Data Início (DD/MM/AAAA):").pack(side=tk.LEFT)
        data_inicio_entry = ttk.Entry(
            filtros_row2,
            textvariable=self.data_inicio_var,
            width=12
        )
        data_inicio_entry.pack(side=tk.LEFT, padx=(5, 20))
        
        # Data fim
        ttk.Label(filtros_row2, text="Data Fim (DD/MM/AAAA):").pack(side=tk.LEFT)
        data_fim_entry = ttk.Entry(
            filtros_row2,
            textvariable=self.data_fim_var,
            width=12
        )
        data_fim_entry.pack(side=tk.LEFT, padx=(5, 20))
        
        # Definir datas padrão (últimos 30 dias)
        from datetime import datetime, timedelta
        hoje = datetime.now()
        data_fim = hoje.strftime("%d/%m/%Y")
        data_inicio = (hoje - timedelta(days=30)).strftime("%d/%m/%Y")
        self.data_inicio_var.set(data_inicio)
        self.data_fim_var.set(data_fim)
        
        # Botões
        botoes_frame = ttk.Frame(filtros_frame)
        botoes_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        ttk.Button(
            botoes_frame,
            text="🔍 Buscar Dados",
            command=self._buscar_dados,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            botoes_frame,
            text="📄 Gerar PDF",
            command=self._gerar_pdf,
            width=15
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(
            botoes_frame,
            text="📊 Gerar Excel",
            command=self._gerar_excel,
            width=15
        ).pack(side=tk.LEFT)
        
        # Frame da tabela
        tabela_frame = ttk.LabelFrame(self.main_frame, text="📋 Resultados", padding="15")
        tabela_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 20))
        tabela_frame.columnconfigure(0, weight=1)
        tabela_frame.rowconfigure(0, weight=1)
        
        tree_frame = ttk.Frame(tabela_frame)
        tree_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        colunas = [
            ("pos", "Pos.", 50),
            ("codprod", "Código", 80),
            ("nome_produto", "Nome do Produto", 250),
            ("qt_estoque", "Qt. Est. Total (CX)", 130),
            ("vl_entrada", "Vl. Entrada (R$)", 120),
            ("qt_venda", "Qt. Venda (Caixas)", 120),
            ("vl_venda", "Vl. Venda (R$)", 120),
            ("margem", "Margem Lucro (%)", 120)
        ]
        
        self.tree = ttk.Treeview(
            tree_frame,
            columns=[col[0] for col in colunas],
            show="headings",
            height=15
        )
        
        for col_id, col_text, col_width in colunas:
            self.tree.heading(col_id, text=col_text)
            self.tree.column(col_id, width=col_width, anchor='center')
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Status bar com indicador VILOG
        status_frame = ttk.Frame(self.main_frame)
        status_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        status_frame.columnconfigure(0, weight=1)
        
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto para buscar dados do Oracle")
        
        status_bar = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            font=("Arial", 9)
        )
        status_bar.grid(row=0, column=0, sticky=tk.W)
        
        # Indicador VILOG
        self.vilog_status_var = tk.StringVar()
        self.vilog_status_var.set("❌ VILOG não carregado")
        
        vilog_status = ttk.Label(
            status_frame,
            textvariable=self.vilog_status_var,
            font=("Arial", 9, "bold"),
            foreground="red"
        )
        vilog_status.grid(row=0, column=1, sticky=tk.E, padx=(10, 0))
    
    def _buscar_dados(self):
        """Busca dados do Oracle e integra com VILOG"""
        try:
            self.status_var.set("🔄 Buscando dados do Oracle...")
            self.root.update()
            
            # Validar datas
            if not self.data_inicio_var.get() or not self.data_fim_var.get():
                messagebox.showerror("Erro", "Por favor, selecione as datas de início e fim.")
                return
            
            # Carregar dados VILOG primeiro
            self.status_var.set("🔄 Carregando estoque VILOG...")
            self.root.update()
            
            try:
                self.estoque_vilog = get_vilog_stock_data()
                # Normalizar chaves como string
                self.estoque_vilog = {str(int(str(k).strip())): v for k, v in self.estoque_vilog.items() if k}
                self.vilog_status_var.set(f"✅ VILOG OK ({len(self.estoque_vilog)} produtos)")
                print(f"✅ VILOG carregado: {len(self.estoque_vilog)} produtos")
            except Exception as e:
                print(f"⚠️ Erro ao carregar VILOG: {e}")
                self.estoque_vilog = {}
                self.vilog_status_var.set("❌ VILOG falhou")
            
            # Obter filtros
            data_inicio = self.data_inicio_var.get()
            data_fim = self.data_fim_var.get()
            departamento_nome = self.departamento_var.get()
            departamento_codigo = self.departamentos.get(departamento_nome, "ALL")
            produto_filtro = self.produto_var.get().strip()
            
            # Carregar dados Oracle
            self.status_var.set("🔄 Buscando dados do Oracle...")
            self.root.update()
            
            self.dados_oracle = self._carregar_dados_oracle(
                data_inicio, data_fim, departamento_codigo, produto_filtro
            )
            
            if self.dados_oracle.empty:
                messagebox.showinfo("Aviso", "Nenhum dado encontrado com os filtros selecionados.")
                self.status_var.set("Nenhum dado encontrado")
                return
            
            # Integrar estoque VILOG
            self.status_var.set("🔄 Integrando estoque VILOG...")
            self.root.update()
            self._integrar_estoque_vilog()
            
            self.dados_filtrados = self.dados_oracle.copy()
            self._atualizar_tabela()
            
            self.status_var.set(f"✅ {len(self.dados_filtrados)} produtos carregados (Oracle + VILOG)")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao buscar dados: {e}")
            self.status_var.set("Erro ao buscar dados")
    
    def _integrar_estoque_vilog(self):
        """Integra estoque VILOG com os dados do Oracle"""
        if self.dados_oracle.empty or not self.estoque_vilog:
            return
        
        # Para cada produto, somar estoque Oracle + VILOG
        for index, row in self.dados_oracle.iterrows():
            codprod = str(row['codprod'])
            estoque_oracle_caixas = row['qt_estoque']
            estoque_vilog_caixas = self.estoque_vilog.get(codprod, 0)
            
            # Somar os estoques
            estoque_total_caixas = estoque_oracle_caixas + estoque_vilog_caixas
            
            # Atualizar o DataFrame
            self.dados_oracle.at[index, 'qt_estoque'] = estoque_total_caixas
            
        print(f"✅ Estoque VILOG integrado para {len(self.dados_oracle)} produtos")
    
    def _atualizar_tabela(self):
        """Atualiza dados da tabela"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for _, row in self.dados_filtrados.iterrows():
            valores = [
                str(row['posicao']),
                str(row['codprod']),
                row['nome_produto'][:35] + "..." if len(row['nome_produto']) > 35 else row['nome_produto'],
                f"{row['qt_estoque']:,.0f}".replace(',', '.'),
                f"R$ {row['valor_entrada']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"{row['qt_venda']:,.0f}".replace(',', '.'),
                f"R$ {row['valor_venda']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"{row['margem_lucro']:.2f}%".replace('.', ',')
            ]
            
            self.tree.insert("", "end", values=valores)
    
    def _gerar_pdf(self):
        """Gera relatório em PDF"""
        if self.dados_filtrados.empty:
            messagebox.showwarning("Aviso", "Nenhum dado para gerar PDF. Execute a busca primeiro.")
            return
        
        try:
            arquivo = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                title="Salvar Relatório PDF"
            )
            
            if arquivo:
                self.status_var.set("📄 Gerando PDF...")
                self.root.update()
                
                filtros = {
                    'data_inicio': self.data_inicio_var.get(),
                    'data_fim': self.data_fim_var.get(),
                    'departamento': self.departamento_var.get(),
                    'produto_especifico': self.produto_var.get() or "Todos"
                }
                
                pdf = PDFRelatorioABCOracle()
                if pdf.gerar_relatorio(self.dados_filtrados, filtros, arquivo):
                    messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\n{arquivo}")
                    self.status_var.set("✅ PDF gerado com sucesso")
                else:
                    messagebox.showerror("Erro", "Erro ao gerar PDF")
                    
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar PDF: {e}")
    
    def _gerar_excel(self):
        """Gera relatório em Excel"""
        if self.dados_filtrados.empty:
            messagebox.showwarning("Aviso", "Nenhum dado para gerar Excel. Execute a busca primeiro.")
            return
        
        try:
            arquivo = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                title="Salvar Relatório Excel"
            )
            
            if arquivo:
                self.status_var.set("📊 Gerando Excel...")
                self.root.update()
                
                # Preparar dados
                df_export = self.dados_filtrados[[
                    'posicao', 'codprod', 'nome_produto', 'qt_estoque',
                    'valor_entrada', 'qt_venda', 'valor_venda', 'margem_lucro'
                ]].copy()
                
                df_export.columns = [
                    'Posição', 'Código Produto', 'Nome do Produto',
                    'Qt. Estoque (Caixas)', 'Valor Entrada (R$)',
                    'Qt. Venda (Caixas)', 'Valor Venda (R$)', 'Margem Lucro (%)'
                ]
                
                df_export.to_excel(arquivo, index=False)
                
                messagebox.showinfo("Sucesso", f"Excel gerado com sucesso!\n{arquivo}")
                self.status_var.set("✅ Excel gerado com sucesso")
                
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar Excel: {e}")
    
    def executar(self):
        """Executa a aplicação (apenas em modo standalone)"""
        if self.is_standalone:
            self.root.mainloop()
        else:
            print("⚠️ Método executar() não deve ser chamado quando integrado ao sistema unificado")


if __name__ == "__main__":
    try:
        app = RelatorioABCOracle()
        app.executar()
    except Exception as e:
        print(f"Erro ao executar aplicação: {e}")
        input("Pressione Enter para sair...")
