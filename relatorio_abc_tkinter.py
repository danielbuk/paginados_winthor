# -*- coding: utf-8 -*-
"""
Sistema de Relatório ABC - Versão Tkinter
Muito mais eficiente e com PDF profissional usando FPDF
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as ttk_bs
from ttkbootstrap.constants import *
import pandas as pd
import numpy as np
from datetime import datetime, date
from fpdf import FPDF
import os
from typing import Dict, List, Any, Optional
import threading
import json

class PDFRelatorioABC(FPDF):
    """Classe para gerar PDF profissional do relatório ABC"""
    
    def __init__(self):
        super().__init__(orientation='L', unit='mm', format='A4')
        self.set_auto_page_break(auto=True, margin=15)
        
    def header(self):
        """Cabeçalho do PDF"""
        # Logo ou título
        self.set_font('Arial', 'B', 18)
        self.set_text_color(25, 25, 112)  # Azul escuro
        self.cell(0, 15, '123 - ABC de Venda e Margem por Produto/Fornecedor', 0, 1, 'C')
        
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, 'Distribuição e Varejo (Linha WinThor)', 0, 1, 'C')
        
        self.ln(5)
        
    def footer(self):
        """Rodapé do PDF"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')
        
    def formatar_valor_brasileiro(self, valor: float) -> str:
        """Formata valor para formato brasileiro"""
        if valor == 0:
            return "R$ 0,00"
        return f"R$ {valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')
    
    def formatar_numero_brasileiro(self, valor: float) -> str:
        """Formata número para formato brasileiro"""
        if valor == 0:
            return "0"
        return f"{valor:,.0f}".replace(',', '.')
    
    def adicionar_informacoes_relatorio(self, filtros: Dict[str, Any], total_produtos: int):
        """Adiciona informações do relatório"""
        self.set_font('Arial', '', 11)
        self.set_text_color(0, 0, 0)
        
        # Informações em duas colunas
        col_width = (self.w - 40) / 2
        
        # Coluna esquerda
        x_esq = 20
        y_start = self.get_y()
        
        self.set_xy(x_esq, y_start)
        self.cell(col_width, 6, f"Período: {filtros.get('data_inicio', '01/08/2025')} a {filtros.get('data_fim', '31/08/2025')}", 0, 1, 'L')
        self.set_x(x_esq)
        self.cell(col_width, 6, f"Ordenado por: {filtros.get('tipo_ordenacao', 'Valor de Venda')}", 0, 1, 'L')
        self.set_x(x_esq)
        self.cell(col_width, 6, "Tipo: Por Produto", 0, 1, 'L')
        self.set_x(x_esq)
        self.cell(col_width, 6, "Observações: Produtos Ativos", 0, 1, 'L')
        
        # Coluna direita
        x_dir = x_esq + col_width + 10
        self.set_xy(x_dir, y_start)
        self.cell(col_width, 6, f"Departamento: {filtros.get('departamento', 'Todos')}", 0, 1, 'L')
        self.set_x(x_dir)
        self.cell(col_width, 6, f"Fornecedor: {filtros.get('fornecedor', 'Todos')}", 0, 1, 'L')
        self.set_x(x_dir)
        self.cell(col_width, 6, f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", 0, 1, 'L')
        self.set_x(x_dir)
        self.cell(col_width, 6, f"Total de Produtos: {total_produtos}", 0, 1, 'L')
        
        self.ln(10)
    
    def adicionar_cabecalho_tabela(self):
        """Adiciona cabeçalho da tabela"""
        # Larguras das colunas (em mm)
        larguras = [15, 55, 20, 25, 30, 25, 30, 12, 25, 35, 12, 30, 20, 15, 15]
        
        # Cabeçalhos
        headers = [
            'Pos.', 'Cód. Produto', 'Embalagem', 
            'Qt. Est.\n(Caixas)', 'Vl. Estoque\n(R$)', 
            'Qt. Ent.\n(Caixas\nCompradas)', 'Vl. Entrada\n(R$ Comprado)', '%',
            'Qt. Venda\n(Caixas\nVendidas)', 'Vl. Venda\n(Faturamento\n- Devolução)', '%',
            'Vl. Contrib.\n(R$)', 'Margem\nLucro (%)', '% MC', '% Acum.'
        ]
        
        # Estilo do cabeçalho
        self.set_font('Arial', 'B', 8)
        self.set_fill_color(25, 25, 112)  # Azul escuro
        self.set_text_color(255, 255, 255)  # Branco
        
        # Altura das células do cabeçalho
        altura_cabecalho = 15
        
        x_start = 10
        y_start = self.get_y()
        
        # Desenha cabeçalhos
        for i, (header, largura) in enumerate(zip(headers, larguras)):
            x = x_start + sum(larguras[:i])
            self.set_xy(x, y_start)
            
            # Quebra linhas no cabeçalho
            linhas = header.split('\n')
            altura_linha = altura_cabecalho / len(linhas)
            
            for j, linha in enumerate(linhas):
                self.set_xy(x, y_start + (j * altura_linha))
                self.cell(largura, altura_linha, linha, 1, 0, 'C', True)
        
        self.set_y(y_start + altura_cabecalho)
        self.set_text_color(0, 0, 0)  # Volta para preto
        
        return larguras
    
    def adicionar_linha_dados(self, dados: List[str], larguras: List[float], is_total: bool = False):
        """Adiciona uma linha de dados"""
        if is_total:
            self.set_font('Arial', 'B', 8)
            self.set_fill_color(220, 220, 220)  # Cinza claro
        else:
            self.set_font('Arial', '', 7)
            self.set_fill_color(255, 255, 255)  # Branco
        
        altura_linha = 8
        x_start = 10
        y_start = self.get_y()
        
        # Verifica se precisa de nova página
        if y_start + altura_linha > self.h - 30:
            self.add_page()
            larguras = self.adicionar_cabecalho_tabela()
            y_start = self.get_y()
        
        # Alinhamentos por coluna
        alinhamentos = ['C', 'L', 'C', 'R', 'R', 'R', 'R', 'C', 'R', 'R', 'C', 'R', 'C', 'C', 'C']
        
        for i, (dado, largura, align) in enumerate(zip(dados, larguras, alinhamentos)):
            x = x_start + sum(larguras[:i])
            self.set_xy(x, y_start)
            self.cell(largura, altura_linha, str(dado)[:20], 1, 0, align, is_total)
        
        self.set_y(y_start + altura_linha)
        return larguras
    
    def gerar_relatorio(self, df: pd.DataFrame, filtros: Dict[str, Any], arquivo_saida: str):
        """Gera o relatório completo"""
        try:
            # Primeira página
            self.add_page()
            
            # Informações do relatório
            self.adicionar_informacoes_relatorio(filtros, len(df))
            
            # Cabeçalho da tabela
            larguras = self.adicionar_cabecalho_tabela()
            
            # Dados
            for _, row in df.iterrows():
                dados = [
                    str(row['posicao']),
                    str(row['cod_produto'])[:35],
                    str(row['embalagem']),
                    self.formatar_numero_brasileiro(row['qt_estoque']),
                    self.formatar_valor_brasileiro(row['valor_estoque']),
                    self.formatar_numero_brasileiro(row['qt_entrada']),
                    self.formatar_valor_brasileiro(row['valor_entrada']),
                    f"{row['perc_entrada']:.1f}%",
                    self.formatar_numero_brasileiro(row['qt_venda']),
                    self.formatar_valor_brasileiro(row['valor_venda']),
                    f"{row['perc_venda']:.1f}%",
                    self.formatar_valor_brasileiro(row['valor_contribuicao']),
                    f"{row['margem_lucro']:.1f}%",
                    f"{row['perc_contribuicao']:.1f}%",
                    f"{row['perc_acumulado']:.1f}%"
                ]
                larguras = self.adicionar_linha_dados(dados, larguras)
            
            # Linha de totais
            totais = [
                'TOTAIS', '', '',
                self.formatar_numero_brasileiro(df['qt_estoque'].sum()),
                self.formatar_valor_brasileiro(df['valor_estoque'].sum()),
                self.formatar_numero_brasileiro(df['qt_entrada'].sum()),
                self.formatar_valor_brasileiro(df['valor_entrada'].sum()),
                "100,0%",
                self.formatar_numero_brasileiro(df['qt_venda'].sum()),
                self.formatar_valor_brasileiro(df['valor_venda'].sum()),
                "100,0%",
                self.formatar_valor_brasileiro(df['valor_contribuicao'].sum()),
                f"{(df['valor_contribuicao'].sum() / df['valor_venda'].sum() * 100):.1f}%",
                "100,0%",
                "100,0%"
            ]
            self.adicionar_linha_dados(totais, larguras, is_total=True)
            
            # Salva o PDF
            self.output(arquivo_saida)
            return True
            
        except Exception as e:
            print(f"Erro ao gerar PDF: {e}")
            return False

class RelatorioABCApp:
    """Aplicação principal com Tkinter"""
    
    def __init__(self):
        # Cria janela principal com ttkbootstrap
        self.root = ttk_bs.Window(
            title="📊 Relatório ABC - Venda e Margem por Produto/Fornecedor",
            themename="cosmo",
            size=(1200, 800),
            position=(100, 50)
        )
        
        self.dados_exemplo = self._criar_dados_exemplo()
        self.dados_filtrados = self.dados_exemplo.copy()
        
        self._criar_interface()
        
    def _criar_dados_exemplo(self) -> pd.DataFrame:
        """Cria dados de exemplo realistas"""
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
            "73 BAT CONG 4MM BATATA ROYAL 7X2KG",
            "74 BAT CONG 6MM BATATA DELUXE 7X2KG",
            "75 BAT CONG 8MM BATATA SUPREMA 7X2KG"
        ]
        
        embalagens = ["7X2KG", "5X3KG", "10X1.5KG", "8X2.5KG", "6X4KG"]
        departamentos = ["102 - CONGELADOS", "101 - REFRIGERADOS", "103 - SECOS"]
        fornecedores = ["FORNECEDOR A", "FORNECEDOR B", "FORNECEDOR C"]
        
        dados = []
        for i, produto in enumerate(produtos):
            qt_estoque = np.random.randint(5000, 150000)
            valor_estoque = qt_estoque * np.random.uniform(15, 25)
            qt_entrada = np.random.randint(10000, 80000)
            valor_entrada = qt_entrada * np.random.uniform(12, 20)
            qt_venda = np.random.randint(15000, 100000)
            valor_venda = qt_venda * np.random.uniform(18, 28)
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
        
        # Ordena por valor de venda
        df = df.sort_values('valor_venda', ascending=False).reset_index(drop=True)
        df['posicao'] = range(1, len(df) + 1)
        df['perc_acumulado'] = df['perc_venda'].cumsum().round(2)
        
        return df
    
    def _criar_interface(self):
        """Cria a interface principal"""
        # Frame principal
        main_frame = ttk_bs.Frame(self.root, padding=20)
        main_frame.pack(fill=BOTH, expand=True)
        
        # Título
        title_label = ttk_bs.Label(
            main_frame,
            text="📊 Relatório ABC - Venda e Margem por Produto/Fornecedor",
            font=("Arial", 18, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 20))
        
        # Frame para filtros e botões
        controls_frame = ttk_bs.Frame(main_frame)
        controls_frame.pack(fill=X, pady=(0, 20))
        
        self._criar_filtros(controls_frame)
        self._criar_tabela(main_frame)
        self._criar_botoes(main_frame)
        
    def _criar_filtros(self, parent):
        """Cria seção de filtros"""
        # LabelFrame para filtros
        filtros_frame = ttk_bs.LabelFrame(
            parent,
            text="🔍 Filtros",
            padding=15,
            bootstyle="info"
        )
        filtros_frame.pack(fill=X, pady=(0, 10))
        
        # Grid para organizar filtros
        filtros_grid = ttk_bs.Frame(filtros_frame)
        filtros_grid.pack(fill=X)
        
        # Linha 1: Período
        ttk_bs.Label(filtros_grid, text="Período:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=W, padx=(0, 10))
        
        periodo_frame = ttk_bs.Frame(filtros_grid)
        periodo_frame.grid(row=0, column=1, sticky=W, padx=(0, 20))
        
        ttk_bs.Label(periodo_frame, text="De:").pack(side=LEFT, padx=(0, 5))
        self.data_inicio = ttk_bs.DateEntry(periodo_frame, dateformat="%d/%m/%Y")
        self.data_inicio.pack(side=LEFT, padx=(0, 10))
        
        ttk_bs.Label(periodo_frame, text="Até:").pack(side=LEFT, padx=(0, 5))
        self.data_fim = ttk_bs.DateEntry(periodo_frame, dateformat="%d/%m/%Y")
        self.data_fim.pack(side=LEFT)
        
        # Linha 2: Departamento e Fornecedor
        ttk_bs.Label(filtros_grid, text="Departamento:", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky=W, padx=(0, 10), pady=(10, 0))
        
        self.departamento_var = tk.StringVar(value="Todos")
        departamentos = ["Todos"] + list(self.dados_exemplo['departamento'].unique())
        self.departamento_combo = ttk_bs.Combobox(
            filtros_grid,
            textvariable=self.departamento_var,
            values=departamentos,
            state="readonly",
            width=25
        )
        self.departamento_combo.grid(row=1, column=1, sticky=W, padx=(0, 20), pady=(10, 0))
        
        ttk_bs.Label(filtros_grid, text="Fornecedor:", font=("Arial", 10, "bold")).grid(row=1, column=2, sticky=W, padx=(0, 10), pady=(10, 0))
        
        self.fornecedor_var = tk.StringVar(value="Todos")
        fornecedores = ["Todos"] + list(self.dados_exemplo['fornecedor'].unique())
        self.fornecedor_combo = ttk_bs.Combobox(
            filtros_grid,
            textvariable=self.fornecedor_var,
            values=fornecedores,
            state="readonly",
            width=25
        )
        self.fornecedor_combo.grid(row=1, column=3, sticky=W, pady=(10, 0))
        
        # Linha 3: Produto específico e Ordenação
        ttk_bs.Label(filtros_grid, text="Produto:", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=W, padx=(0, 10), pady=(10, 0))
        
        self.produto_var = tk.StringVar()
        self.produto_entry = ttk_bs.Entry(
            filtros_grid,
            textvariable=self.produto_var,
            width=30
        )
        
        # Simula placeholder manualmente
        def on_focus_in(event):
            if self.produto_var.get() == "Digite parte do nome do produto...":
                self.produto_var.set("")
                self.produto_entry.config(foreground='black')
        
        def on_focus_out(event):
            if self.produto_var.get() == "":
                self.produto_var.set("Digite parte do nome do produto...")
                self.produto_entry.config(foreground='grey')
        
        # Configura placeholder inicial
        self.produto_var.set("Digite parte do nome do produto...")
        self.produto_entry.config(foreground='grey')
        self.produto_entry.bind("<FocusIn>", on_focus_in)
        self.produto_entry.bind("<FocusOut>", on_focus_out)
        self.produto_entry.grid(row=2, column=1, sticky=W, padx=(0, 20), pady=(10, 0))
        
        ttk_bs.Label(filtros_grid, text="Ordenar por:", font=("Arial", 10, "bold")).grid(row=2, column=2, sticky=W, padx=(0, 10), pady=(10, 0))
        
        self.ordenacao_var = tk.StringVar(value="valor_venda")
        ordenacoes = [
            ("valor_venda", "Valor de Venda"),
            ("valor_entrada", "Valor de Entrada"),
            ("margem_lucro", "Margem de Lucro"),
            ("valor_contribuicao", "Valor de Contribuição")
        ]
        self.ordenacao_combo = ttk_bs.Combobox(
            filtros_grid,
            textvariable=self.ordenacao_var,
            values=[desc for _, desc in ordenacoes],
            state="readonly",
            width=25
        )
        self.ordenacao_combo.grid(row=2, column=3, sticky=W, pady=(10, 0))
        
        # Mapear valores para exibição
        self.ordenacao_map = {desc: val for val, desc in ordenacoes}
        
        # Botão aplicar filtros
        btn_filtrar = ttk_bs.Button(
            filtros_grid,
            text="🔍 Aplicar Filtros",
            command=self._aplicar_filtros,
            bootstyle="success",
            width=15
        )
        btn_filtrar.grid(row=3, column=1, pady=(15, 0), sticky=W)
        
    def _criar_tabela(self, parent):
        """Cria tabela para exibir dados"""
        # Frame para tabela
        tabela_frame = ttk_bs.LabelFrame(
            parent,
            text="📋 Dados do Relatório",
            padding=10,
            bootstyle="secondary"
        )
        tabela_frame.pack(fill=BOTH, expand=True, pady=(0, 20))
        
        # Treeview com scrollbars
        tree_frame = ttk_bs.Frame(tabela_frame)
        tree_frame.pack(fill=BOTH, expand=True)
        
        # Colunas da tabela
        colunas = [
            ("pos", "Pos.", 50),
            ("produto", "Produto", 200),
            ("embalagem", "Embalagem", 80),
            ("qt_estoque", "Qt. Est.", 80),
            ("vl_estoque", "Vl. Estoque", 100),
            ("qt_entrada", "Qt. Ent.", 80),
            ("vl_entrada", "Vl. Entrada", 100),
            ("qt_venda", "Qt. Venda", 80),
            ("vl_venda", "Vl. Venda", 120),
            ("margem", "Margem %", 80)
        ]
        
        self.tree = ttk_bs.Treeview(
            tree_frame,
            columns=[col[0] for col in colunas],
            show="headings",
            height=15,
            bootstyle="info"
        )
        
        # Configurar colunas
        for col_id, col_name, col_width in colunas:
            self.tree.heading(col_id, text=col_name)
            self.tree.column(col_id, width=col_width, anchor="center")
        
        # Scrollbars
        v_scrollbar = ttk_bs.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk_bs.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack scrollbars e treeview
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        self.tree.pack(side="left", fill="both", expand=True)
        
        # Carregar dados iniciais
        self._atualizar_tabela()
        
    def _criar_botoes(self, parent):
        """Cria botões de ação"""
        botoes_frame = ttk_bs.Frame(parent)
        botoes_frame.pack(fill=X)
        
        # Botão gerar PDF
        self.btn_pdf = ttk_bs.Button(
            botoes_frame,
            text="📄 Gerar Relatório PDF",
            command=self._gerar_pdf,
            bootstyle="primary",
            width=20
        )
        self.btn_pdf.pack(side=LEFT, padx=(0, 10))
        
        # Botão exportar Excel
        btn_excel = ttk_bs.Button(
            botoes_frame,
            text="📊 Exportar Excel",
            command=self._exportar_excel,
            bootstyle="success",
            width=15
        )
        btn_excel.pack(side=LEFT, padx=(0, 10))
        
        # Label de status
        self.status_label = ttk_bs.Label(
            botoes_frame,
            text="Pronto",
            font=("Arial", 10),
            bootstyle="info"
        )
        self.status_label.pack(side=RIGHT)
        
    def _aplicar_filtros(self):
        """Aplica filtros aos dados"""
        try:
            self.status_label.config(text="Aplicando filtros...")
            self.root.update()
            
            df = self.dados_exemplo.copy()
            
            # Filtro por departamento
            if self.departamento_var.get() != "Todos":
                df = df[df['departamento'] == self.departamento_var.get()]
            
            # Filtro por fornecedor
            if self.fornecedor_var.get() != "Todos":
                df = df[df['fornecedor'] == self.fornecedor_var.get()]
            
            # Filtro por produto (ignora placeholder)
            produto_texto = self.produto_var.get().strip()
            if produto_texto and produto_texto != "Digite parte do nome do produto...":
                df = df[df['cod_produto'].str.contains(
                    produto_texto, 
                    case=False, 
                    na=False
                )]
            
            # Ordenação
            ordenacao_valor = self.ordenacao_map.get(
                self.ordenacao_combo.get(), 
                'valor_venda'
            )
            df = df.sort_values(ordenacao_valor, ascending=False)
            
            # Recalcular posições e percentuais
            df = df.reset_index(drop=True)
            df['posicao'] = range(1, len(df) + 1)
            
            if len(df) > 0:
                total_entrada = df['valor_entrada'].sum()
                total_venda = df['valor_venda'].sum()
                total_contribuicao = df['valor_contribuicao'].sum()
                
                df['perc_entrada'] = (df['valor_entrada'] / total_entrada * 100).round(2)
                df['perc_venda'] = (df['valor_venda'] / total_venda * 100).round(2)
                df['perc_contribuicao'] = (df['valor_contribuicao'] / total_contribuicao * 100).round(2)
                df['perc_acumulado'] = df['perc_venda'].cumsum().round(2)
            
            self.dados_filtrados = df
            self._atualizar_tabela()
            
            self.status_label.config(text=f"Filtros aplicados - {len(df)} produtos")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao aplicar filtros: {e}")
            self.status_label.config(text="Erro ao aplicar filtros")
    
    def _atualizar_tabela(self):
        """Atualiza dados da tabela"""
        # Limpar tabela
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Adicionar dados
        for _, row in self.dados_filtrados.iterrows():
            valores = [
                str(row['posicao']),
                row['cod_produto'][:30] + "..." if len(row['cod_produto']) > 30 else row['cod_produto'],
                row['embalagem'],
                f"{row['qt_estoque']:,.0f}".replace(',', '.'),
                f"R$ {row['valor_estoque']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"{row['qt_entrada']:,.0f}".replace(',', '.'),
                f"R$ {row['valor_entrada']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"{row['qt_venda']:,.0f}".replace(',', '.'),
                f"R$ {row['valor_venda']:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                f"{row['margem_lucro']:.1f}%"
            ]
            
            self.tree.insert("", "end", values=valores)
    
    def _gerar_pdf(self):
        """Gera relatório em PDF"""
        if len(self.dados_filtrados) == 0:
            messagebox.showwarning("Aviso", "Nenhum dado para gerar relatório!")
            return
        
        # Escolher local para salvar
        arquivo = filedialog.asksaveasfilename(
            title="Salvar Relatório PDF",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialname=f"Relatorio_ABC_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        )
        
        if not arquivo:
            return
        
        def gerar_em_thread():
            try:
                self.btn_pdf.config(state="disabled")
                self.status_label.config(text="Gerando PDF...")
                self.root.update()
                
                # Preparar filtros
                filtros = {
                    'data_inicio': self.data_inicio.entry.get(),
                    'data_fim': self.data_fim.entry.get(),
                    'departamento': self.departamento_var.get(),
                    'fornecedor': self.fornecedor_var.get(),
                    'tipo_ordenacao': self.ordenacao_combo.get(),
                    'produto_especifico': self.produto_var.get() if self.produto_var.get() != "Digite parte do nome do produto..." else ""
                }
                
                # Gerar PDF
                pdf = PDFRelatorioABC()
                sucesso = pdf.gerar_relatorio(self.dados_filtrados, filtros, arquivo)
                
                if sucesso:
                    self.status_label.config(text=f"PDF gerado: {os.path.basename(arquivo)}")
                    messagebox.showinfo("Sucesso", f"Relatório gerado com sucesso!\n\n{arquivo}")
                    
                    # Abrir PDF automaticamente
                    if messagebox.askyesno("Abrir PDF", "Deseja abrir o relatório agora?"):
                        os.startfile(arquivo)
                else:
                    self.status_label.config(text="Erro ao gerar PDF")
                    messagebox.showerror("Erro", "Erro ao gerar relatório PDF!")
                
            except Exception as e:
                self.status_label.config(text="Erro ao gerar PDF")
                messagebox.showerror("Erro", f"Erro ao gerar PDF: {e}")
            
            finally:
                self.btn_pdf.config(state="normal")
        
        # Executar em thread separada
        thread = threading.Thread(target=gerar_em_thread, daemon=True)
        thread.start()
    
    def _exportar_excel(self):
        """Exporta dados para Excel"""
        if len(self.dados_filtrados) == 0:
            messagebox.showwarning("Aviso", "Nenhum dado para exportar!")
            return
        
        arquivo = filedialog.asksaveasfilename(
            title="Salvar em Excel",
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialname=f"Relatorio_ABC_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
        
        if not arquivo:
            return
        
        try:
            self.status_label.config(text="Exportando Excel...")
            self.root.update()
            
            # Preparar dados para exportação
            df_export = self.dados_filtrados.copy()
            
            # Formatar colunas
            df_export['valor_estoque'] = df_export['valor_estoque'].apply(lambda x: f"R$ {x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
            df_export['valor_entrada'] = df_export['valor_entrada'].apply(lambda x: f"R$ {x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
            df_export['valor_venda'] = df_export['valor_venda'].apply(lambda x: f"R$ {x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
            df_export['valor_contribuicao'] = df_export['valor_contribuicao'].apply(lambda x: f"R$ {x:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'))
            
            # Renomear colunas
            df_export = df_export.rename(columns={
                'posicao': 'Posição',
                'cod_produto': 'Código Produto',
                'embalagem': 'Embalagem',
                'departamento': 'Departamento',
                'fornecedor': 'Fornecedor',
                'qt_estoque': 'Qt. Estoque (Caixas)',
                'valor_estoque': 'Valor Estoque',
                'qt_entrada': 'Qt. Entrada (Caixas)',
                'valor_entrada': 'Valor Entrada',
                'qt_venda': 'Qt. Venda (Caixas)',
                'valor_venda': 'Valor Venda',
                'valor_contribuicao': 'Valor Contribuição',
                'margem_lucro': 'Margem Lucro (%)',
                'perc_entrada': '% Entrada',
                'perc_venda': '% Venda',
                'perc_contribuicao': '% Contribuição',
                'perc_acumulado': '% Acumulado'
            })
            
            # Salvar Excel
            df_export.to_excel(arquivo, index=False, sheet_name="Relatório ABC")
            
            self.status_label.config(text=f"Excel exportado: {os.path.basename(arquivo)}")
            messagebox.showinfo("Sucesso", f"Dados exportados com sucesso!\n\n{arquivo}")
            
        except Exception as e:
            self.status_label.config(text="Erro ao exportar Excel")
            messagebox.showerror("Erro", f"Erro ao exportar Excel: {e}")
    
    def executar(self):
        """Executa a aplicação"""
        self.root.mainloop()

def main():
    """Função principal"""
    try:
        app = RelatorioABCApp()
        app.executar()
    except Exception as e:
        messagebox.showerror("Erro Fatal", f"Erro ao iniciar aplicação: {e}")

if __name__ == "__main__":
    main()
