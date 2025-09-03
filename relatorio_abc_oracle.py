#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Relatório ABC com Análise de Vendas x Margem
Conecta ao Oracle WinThor DICON para dados reais
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as ttk_bs
from ttkbootstrap.constants import *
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

# Suprimir warnings do pandas sobre oracledb
warnings.filterwarnings("ignore", message="pandas only supports SQLAlchemy connectable")

class PDFRelatorioABCOracle(FPDF):
    """Classe para gerar PDF do relatório ABC com dados Oracle"""
    
    def __init__(self):
        super().__init__(orientation='L', unit='mm', format='A4')
        self.set_auto_page_break(auto=True, margin=20)
        
    def header(self):
        """Cabeçalho do PDF"""
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'RELATÓRIO ABC - ANÁLISE DE VENDAS E MARGEM', 0, 1, 'C')
        self.set_font('Arial', '', 10)
        self.cell(0, 8, f'Gerado em: {datetime.now().strftime("%d/%m/%Y às %H:%M")}', 0, 1, 'C')
        self.ln(10)
    
    def footer(self):
        """Rodapé do PDF"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')
    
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
    
    def adicionar_informacoes_relatorio(self, filtros, total_produtos):
        """Adiciona informações do relatório"""
        self.set_font('Arial', 'B', 12)
        self.cell(0, 8, 'INFORMAÇÕES DO RELATÓRIO', 0, 1, 'L')
        self.ln(5)
        
        # Informações em duas colunas
        info_data = [
            ['Período:', f"{filtros['data_inicio']} até {filtros['data_fim']}"],
            ['Departamento:', filtros.get('departamento', 'Todos')],
            ['Total de Produtos:', str(total_produtos)],
            ['Produto Específico:', filtros.get('produto_especifico', 'Todos')]
        ]
        
        self.set_font('Arial', '', 10)
        for label, valor in info_data:
            self.cell(80, 6, label, 0, 0, 'L')
            self.cell(0, 6, valor, 0, 1, 'L')
        
        self.ln(10)
    
    def adicionar_cabecalho_tabela(self):
        """Adiciona cabeçalho da tabela"""
        larguras = [20, 30, 80, 25, 35, 25, 40, 25]
        
        headers = [
            'Pos.', 'Código\nProduto', 'Nome do\nProduto', 
            'Qt. Est.\n(Caixas)', 'Vl. Entrada\n(R$ Comprado)', 
            'Qt. Venda\n(Caixas\nVendidas)', 'Vl. Venda\n(Faturamento\n- Devolução)', 
            'Margem\nLucro (%)'
        ]
        
        self.set_font('Arial', 'B', 8)
        self.set_fill_color(25, 25, 112)
        self.set_text_color(255, 255, 255)
        
        for i, (header, largura) in enumerate(zip(headers, larguras)):
            self.cell(largura, 15, header, 1, 0, 'C', True)
        
        self.ln()
        self.set_text_color(0, 0, 0)
        return larguras
    
    def adicionar_linha_dados(self, dados, larguras, is_total=False):
        """Adiciona linha de dados à tabela"""
        altura_linha = 8
        y_start = self.get_y()
        x_start = self.get_x()
        
        if y_start + altura_linha > self.h - 30:
            self.add_page()
            larguras = self.adicionar_cabecalho_tabela()
            y_start = self.get_y()
        
        alinhamentos = ['C', 'C', 'L', 'R', 'R', 'R', 'R', 'C']
        
        for i, (dado, largura, align) in enumerate(zip(dados, larguras, alinhamentos)):
            x = x_start + sum(larguras[:i])
            self.set_xy(x, y_start)
            self.cell(largura, altura_linha, str(dado)[:20], 1, 0, align, is_total)
        
        self.ln()
        return larguras
    
    def gerar_relatorio(self, df, filtros, arquivo_saida="relatorio_abc.pdf"):
        """Gera o relatório completo em PDF"""
        try:
            self.add_page()
            self.adicionar_informacoes_relatorio(filtros, len(df))
            larguras = self.adicionar_cabecalho_tabela()
            
            for _, row in df.iterrows():
                dados = [
                    str(row['posicao']),
                    str(row['codprod']),
                    str(row['nome_produto'])[:25],
                    self.formatar_numero_brasileiro(row['qt_estoque']),
                    self.formatar_valor_brasileiro(row['valor_entrada']),
                    self.formatar_numero_brasileiro(row['qt_venda']),
                    self.formatar_valor_brasileiro(row['valor_venda']),
                    f"{row['margem_lucro']:.1f}%"
                ]
                larguras = self.adicionar_linha_dados(dados, larguras)
            
            # Totais
            totais = [
                'TOTAIS',
                '',
                '',
                self.formatar_numero_brasileiro(df['qt_estoque'].sum()),
                self.formatar_valor_brasileiro(df['valor_entrada'].sum()),
                self.formatar_numero_brasileiro(df['qt_venda'].sum()),
                self.formatar_valor_brasileiro(df['valor_venda'].sum()),
                f"{(df['valor_contribuicao'].sum() / df['valor_venda'].sum() * 100):.1f}%"
            ]
            self.adicionar_linha_dados(totais, larguras, is_total=True)
            
            self.output(arquivo_saida)
            return True
            
        except Exception as e:
            print(f"Erro ao gerar PDF: {e}")
            return False


class RelatorioABCOracle:
    """Sistema principal do Relatório ABC conectado ao Oracle"""
    
    def __init__(self):
        self.root = ttk_bs.Window(themename="darkly")
        self.root.title("📊 Relatório ABC - Análise de Vendas e Margem (Oracle)")
        self.root.geometry("1400x800")
        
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
        
        self._criar_interface()
        self._carregar_departamentos()
        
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
        # Frame principal
        main_frame = ttk_bs.Frame(self.root, padding=20)
        main_frame.pack(fill=BOTH, expand=True)
        
        # Título
        title_frame = ttk_bs.Frame(main_frame)
        title_frame.pack(fill=X, pady=(0, 20))
        
        title_label = ttk_bs.Label(
            title_frame,
            text="📊 RELATÓRIO ABC - ANÁLISE DE VENDAS E MARGEM",
            font=("Arial", 16, "bold"),
            bootstyle="primary"
        )
        title_label.pack()
        
        subtitle_label = ttk_bs.Label(
            title_frame,
            text="Sistema conectado ao Oracle WinThor DICON",
            font=("Arial", 10),
            bootstyle="secondary"
        )
        subtitle_label.pack()
        
        # Frame de filtros
        filtros_frame = ttk_bs.LabelFrame(main_frame, text="🔧 Filtros", padding=15)
        filtros_frame.pack(fill=X, pady=(0, 20))
        
        # Primeira linha de filtros
        filtros_row1 = ttk_bs.Frame(filtros_frame)
        filtros_row1.pack(fill=X, pady=(0, 10))
        
        # Departamento
        ttk_bs.Label(filtros_row1, text="Departamento:").pack(side=LEFT)
        self.depto_combo = ttk_bs.Combobox(
            filtros_row1,
            textvariable=self.departamento_var,
            width=30,
            state="readonly"
        )
        self.depto_combo.pack(side=LEFT, padx=(5, 20))
        
        # Produto específico
        ttk_bs.Label(filtros_row1, text="Produto:").pack(side=LEFT)
        produto_entry = ttk_bs.Entry(
            filtros_row1,
            textvariable=self.produto_var,
            width=30
        )
        produto_entry.pack(side=LEFT, padx=(5, 20))
        
        # Segunda linha de filtros
        filtros_row2 = ttk_bs.Frame(filtros_frame)
        filtros_row2.pack(fill=X, pady=(0, 15))
        
        # Data início
        ttk_bs.Label(filtros_row2, text="Data Início:").pack(side=LEFT)
        data_inicio_entry = ttk_bs.DateEntry(
            filtros_row2,
            dateformat='%d/%m/%Y'
        )
        data_inicio_entry.pack(side=LEFT, padx=(5, 20))
        data_inicio_entry.entry.configure(textvariable=self.data_inicio_var)
        
        # Data fim
        ttk_bs.Label(filtros_row2, text="Data Fim:").pack(side=LEFT)
        data_fim_entry = ttk_bs.DateEntry(
            filtros_row2,
            dateformat='%d/%m/%Y'
        )
        data_fim_entry.pack(side=LEFT, padx=(5, 20))
        data_fim_entry.entry.configure(textvariable=self.data_fim_var)
        
        # Botões
        botoes_frame = ttk_bs.Frame(filtros_frame)
        botoes_frame.pack(fill=X)
        
        ttk_bs.Button(
            botoes_frame,
            text="🔍 Buscar Dados",
            command=self._buscar_dados,
            bootstyle="primary",
            width=15
        ).pack(side=LEFT, padx=(0, 10))
        
        ttk_bs.Button(
            botoes_frame,
            text="📄 Gerar PDF",
            command=self._gerar_pdf,
            bootstyle="success",
            width=15
        ).pack(side=LEFT, padx=(0, 10))
        
        ttk_bs.Button(
            botoes_frame,
            text="📊 Gerar Excel",
            command=self._gerar_excel,
            bootstyle="info",
            width=15
        ).pack(side=LEFT)
        
        # Frame da tabela
        tabela_frame = ttk_bs.LabelFrame(main_frame, text="📋 Resultados", padding=15)
        tabela_frame.pack(fill=BOTH, expand=True, pady=(0, 20))
        
        tree_frame = ttk_bs.Frame(tabela_frame)
        tree_frame.pack(fill=BOTH, expand=True)
        
        colunas = [
            ("pos", "Pos.", 50),
            ("codprod", "Código", 80),
            ("nome_produto", "Nome do Produto", 250),
            ("qt_estoque", "Qt. Est. (Caixas)", 120),
            ("vl_entrada", "Vl. Entrada (R$)", 120),
            ("qt_venda", "Qt. Venda (Caixas)", 120),
            ("vl_venda", "Vl. Venda (R$)", 120),
            ("margem", "Margem Lucro (%)", 120)
        ]
        
        self.tree = ttk_bs.Treeview(
            tree_frame,
            columns=[col[0] for col in colunas],
            show="headings",
            height=15
        )
        
        for col_id, col_text, col_width in colunas:
            self.tree.heading(col_id, text=col_text)
            self.tree.column(col_id, width=col_width, anchor='center')
        
        # Scrollbars
        v_scrollbar = ttk_bs.Scrollbar(tree_frame, orient=VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk_bs.Scrollbar(tree_frame, orient=HORIZONTAL, command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        v_scrollbar.pack(side=RIGHT, fill=Y)
        h_scrollbar.pack(side=BOTTOM, fill=X)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Pronto para buscar dados do Oracle")
        
        status_bar = ttk_bs.Label(
            main_frame,
            textvariable=self.status_var,
            bootstyle="secondary",
            font=("Arial", 9)
        )
        status_bar.pack(fill=X, pady=(10, 0))
    
    def _buscar_dados(self):
        """Busca dados do Oracle"""
        try:
            self.status_var.set("🔄 Buscando dados do Oracle...")
            self.root.update()
            
            # Validar datas
            if not self.data_inicio_var.get() or not self.data_fim_var.get():
                messagebox.showerror("Erro", "Por favor, selecione as datas de início e fim.")
                return
            
            # Obter filtros
            data_inicio = self.data_inicio_var.get()
            data_fim = self.data_fim_var.get()
            departamento_nome = self.departamento_var.get()
            departamento_codigo = self.departamentos.get(departamento_nome, "ALL")
            produto_filtro = self.produto_var.get().strip()
            
            # Carregar dados
            self.dados_oracle = self._carregar_dados_oracle(
                data_inicio, data_fim, departamento_codigo, produto_filtro
            )
            
            if self.dados_oracle.empty:
                messagebox.showinfo("Aviso", "Nenhum dado encontrado com os filtros selecionados.")
                self.status_var.set("Nenhum dado encontrado")
                return
            
            self.dados_filtrados = self.dados_oracle.copy()
            self._atualizar_tabela()
            
            self.status_var.set(f"✅ {len(self.dados_filtrados)} produtos carregados do Oracle")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao buscar dados: {e}")
            self.status_var.set("Erro ao buscar dados")
    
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
                f"{row['margem_lucro']:.1f}%"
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
        """Executa a aplicação"""
        self.root.mainloop()


if __name__ == "__main__":
    try:
        app = RelatorioABCOracle()
        app.executar()
    except Exception as e:
        print(f"Erro ao executar aplicação: {e}")
        input("Pressione Enter para sair...")
