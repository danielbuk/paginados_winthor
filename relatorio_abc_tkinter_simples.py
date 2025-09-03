# -*- coding: utf-8 -*-
"""
Sistema de Relatório ABC - Versão Tkinter Simplificada
Sem placeholder para evitar erros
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

class PDFRelatorioABC(FPDF):
    """Classe para gerar PDF profissional do relatório ABC"""
    
    def __init__(self):
        super().__init__(orientation='L', unit='mm', format='A4')
        self.set_auto_page_break(auto=True, margin=15)
        
    def header(self):
        """Cabeçalho do PDF"""
        self.set_font('Arial', 'B', 18)
        self.set_text_color(25, 25, 112)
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
        
        col_width = (self.w - 40) / 2
        x_esq = 20
        y_start = self.get_y()
        
        # Coluna esquerda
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
        
        altura_cabecalho = 15
        x_start = 10
        y_start = self.get_y()
        
        for i, (header, largura) in enumerate(zip(headers, larguras)):
            x = x_start + sum(larguras[:i])
            self.set_xy(x, y_start)
            
            linhas = header.split('\n')
            altura_linha = altura_cabecalho / len(linhas)
            
            for j, linha in enumerate(linhas):
                self.set_xy(x, y_start + (j * altura_linha))
                self.cell(largura, altura_linha, linha, 1, 0, 'C', True)
        
        self.set_y(y_start + altura_cabecalho)
        self.set_text_color(0, 0, 0)
        return larguras
    
    def adicionar_linha_dados(self, dados: List[str], larguras: List[float], is_total: bool = False):
        """Adiciona uma linha de dados"""
        if is_total:
            self.set_font('Arial', 'B', 8)
            self.set_fill_color(220, 220, 220)
        else:
            self.set_font('Arial', '', 7)
            self.set_fill_color(255, 255, 255)
        
        altura_linha = 8
        x_start = 10
        y_start = self.get_y()
        
        if y_start + altura_linha > self.h - 30:
            self.add_page()
            larguras = self.adicionar_cabecalho_tabela()
            y_start = self.get_y()
        
        alinhamentos = ['C', 'C', 'L', 'R', 'R', 'R', 'R', 'C']
        
        for i, (dado, largura, align) in enumerate(zip(dados, larguras, alinhamentos)):
            x = x_start + sum(larguras[:i])
            self.set_xy(x, y_start)
            self.cell(largura, altura_linha, str(dado)[:20], 1, 0, align, is_total)
        
        self.set_y(y_start + altura_linha)
        return larguras
    
    def gerar_relatorio(self, df: pd.DataFrame, filtros: Dict[str, Any], arquivo_saida: str):
        """Gera o relatório completo"""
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

class RelatorioABCApp:
    """Aplicação principal com Tkinter"""
    
    def __init__(self):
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
        """Cria dados de exemplo baseados na documentação WinThor"""
        # Produtos realistas baseados na documentação
        produtos_dados = [
            (1001, "LEITE INTEGRAL 1L", "CX", 102),
            (1002, "QUEIJO MUSSARELA 500G", "CX", 104), 
            (1003, "PRESUNTO FATIADO 200G", "CX", 105),
            (1004, "MARGARINA 500G", "CX", 102),
            (1005, "IOGURTE MORANGO 170G", "CX", 104),
            (1006, "SALSICHA VIENA 500G", "CX", 105),
            (1007, "REQUEIJAO CREMOSO 200G", "CX", 104),
            (1008, "MANTEIGA 200G", "CX", 104),
            (1009, "CREAM CHEESE 150G", "CX", 104),
            (1010, "PEITO PERU FATIADO 200G", "CX", 105),
            (1011, "BEBIDA LACTEA 1L", "CX", 102),
            (1012, "MORTADELA FATIADA 200G", "CX", 105)
        ]
        
        # Departamentos baseados na documentação
        departamentos_map = {
            102: "Bem Brasil",
            104: "Laticínios", 
            105: "Frios"
        }
        
        # Fornecedores baseados na documentação
        fornecedores = ["VILOG LTDA", "FORNECEDOR BEM BRASIL", "FORNECEDOR LATICINIOS"]
        
        dados = []
        for codprod, descricao, embalagem, codepto in produtos_dados:
            # Estoque baseado na estrutura PCEST (em unidades)
            qt_estoque_unidades = np.random.randint(5000, 150000)
            # Conversão para caixas (assumindo 12 unidades por caixa como na doc)
            qtunitcx = 12.0
            qt_estoque = qt_estoque_unidades / qtunitcx
            
            # Custo baseado na estrutura PCPRODUT
            custorep = np.random.uniform(1.50, 3.50)
            valor_estoque = qt_estoque * qtunitcx * custorep
            
            # Compras (entrada) baseadas na estrutura PCNFENT/PCMOV
            qt_entrada = np.random.randint(500, 5000)  # Em caixas
            punit_compra = np.random.uniform(1.20, 3.00)
            valor_entrada = qt_entrada * qtunitcx * punit_compra
            
            # Vendas baseadas na estrutura PCPEDC/PCPEDI
            qt_venda = np.random.randint(800, 4500)  # Em caixas
            pvenda = np.random.uniform(1.80, 4.50)
            valor_venda = qt_venda * qtunitcx * pvenda
            
            # Cálculo da margem (Valor Venda - Valor Compra)
            valor_contribuicao = valor_venda - valor_entrada
            margem_lucro = (valor_contribuicao / valor_venda) * 100 if valor_venda > 0 else 0
            
            dados.append({
                'codprod': codprod,
                'cod_produto': f"{codprod} {descricao}",
                'nome_produto': descricao,
                'embalagem': embalagem,
                'departamento': departamentos_map[codepto],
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
        main_frame = ttk_bs.Frame(self.root, padding=20)
        main_frame.pack(fill=BOTH, expand=True)
        
        title_label = ttk_bs.Label(
            main_frame,
            text="📊 Relatório ABC - Venda e Margem por Produto/Fornecedor",
            font=("Arial", 18, "bold"),
            bootstyle="primary"
        )
        title_label.pack(pady=(0, 20))
        
        controls_frame = ttk_bs.Frame(main_frame)
        controls_frame.pack(fill=X, pady=(0, 20))
        
        self._criar_filtros(controls_frame)
        self._criar_tabela(main_frame)
        self._criar_botoes(main_frame)
        
    def _criar_filtros(self, parent):
        """Cria seção de filtros"""
        filtros_frame = ttk_bs.LabelFrame(
            parent,
            text="🔍 Filtros",
            padding=15,
            bootstyle="info"
        )
        filtros_frame.pack(fill=X, pady=(0, 10))
        
        filtros_grid = ttk_bs.Frame(filtros_frame)
        filtros_grid.pack(fill=X)
        
        # Período
        ttk_bs.Label(filtros_grid, text="Período:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky=W, padx=(0, 10))
        
        periodo_frame = ttk_bs.Frame(filtros_grid)
        periodo_frame.grid(row=0, column=1, sticky=W, padx=(0, 20))
        
        ttk_bs.Label(periodo_frame, text="De:").pack(side=LEFT, padx=(0, 5))
        self.data_inicio = ttk_bs.DateEntry(periodo_frame, dateformat="%d/%m/%Y")
        self.data_inicio.pack(side=LEFT, padx=(0, 10))
        
        ttk_bs.Label(periodo_frame, text="Até:").pack(side=LEFT, padx=(0, 5))
        self.data_fim = ttk_bs.DateEntry(periodo_frame, dateformat="%d/%m/%Y")
        self.data_fim.pack(side=LEFT)
        
        # Departamento e Fornecedor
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
        
        # Produto específico e Ordenação
        ttk_bs.Label(filtros_grid, text="Produto (opcional):", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky=W, padx=(0, 10), pady=(10, 0))
        
        self.produto_var = tk.StringVar()
        self.produto_entry = ttk_bs.Entry(
            filtros_grid,
            textvariable=self.produto_var,
            width=30
        )
        self.produto_entry.grid(row=2, column=1, sticky=W, padx=(0, 20), pady=(10, 0))
        
        ttk_bs.Label(filtros_grid, text="Ordenar por:", font=("Arial", 10, "bold")).grid(row=2, column=2, sticky=W, padx=(0, 10), pady=(10, 0))
        
        self.ordenacao_var = tk.StringVar(value="Valor de Venda")
        ordenacoes = ["Valor de Venda", "Valor de Entrada", "Margem de Lucro", "Valor de Contribuição"]
        self.ordenacao_combo = ttk_bs.Combobox(
            filtros_grid,
            textvariable=self.ordenacao_var,
            values=ordenacoes,
            state="readonly",
            width=25
        )
        self.ordenacao_combo.grid(row=2, column=3, sticky=W, pady=(10, 0))
        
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
        tabela_frame = ttk_bs.LabelFrame(
            parent,
            text="📋 Dados do Relatório",
            padding=10,
            bootstyle="secondary"
        )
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
            height=15,
            bootstyle="info"
        )
        
        for col_id, col_name, col_width in colunas:
            self.tree.heading(col_id, text=col_name)
            self.tree.column(col_id, width=col_width, anchor="center")
        
        v_scrollbar = ttk_bs.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        h_scrollbar = ttk_bs.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")
        self.tree.pack(side="left", fill="both", expand=True)
        
        self._atualizar_tabela()
        
    def _criar_botoes(self, parent):
        """Cria botões de ação"""
        botoes_frame = ttk_bs.Frame(parent)
        botoes_frame.pack(fill=X)
        
        self.btn_pdf = ttk_bs.Button(
            botoes_frame,
            text="📄 Gerar Relatório PDF",
            command=self._gerar_pdf,
            bootstyle="primary",
            width=20
        )
        self.btn_pdf.pack(side=LEFT, padx=(0, 10))
        
        btn_excel = ttk_bs.Button(
            botoes_frame,
            text="📊 Exportar Excel",
            command=self._exportar_excel,
            bootstyle="success",
            width=15
        )
        btn_excel.pack(side=LEFT, padx=(0, 10))
        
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
            
            # Filtros
            if self.departamento_var.get() != "Todos":
                df = df[df['departamento'] == self.departamento_var.get()]
            
            if self.fornecedor_var.get() != "Todos":
                df = df[df['fornecedor'] == self.fornecedor_var.get()]
            
            if self.produto_var.get().strip():
                df = df[df['cod_produto'].str.contains(
                    self.produto_var.get().strip(), 
                    case=False, 
                    na=False
                )]
            
            # Ordenação
            ordenacao_map = {
                "Valor de Venda": "valor_venda",
                "Valor de Entrada": "valor_entrada",
                "Margem de Lucro": "margem_lucro",
                "Valor de Contribuição": "valor_contribuicao"
            }
            
            ordenacao_valor = ordenacao_map.get(self.ordenacao_var.get(), 'valor_venda')
            df = df.sort_values(ordenacao_valor, ascending=False)
            
            # Recalcular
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
        if len(self.dados_filtrados) == 0:
            messagebox.showwarning("Aviso", "Nenhum dado para gerar relatório!")
            return
        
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
                
                filtros = {
                    'data_inicio': self.data_inicio.entry.get(),
                    'data_fim': self.data_fim.entry.get(),
                    'departamento': self.departamento_var.get(),
                    'fornecedor': self.fornecedor_var.get(),
                    'tipo_ordenacao': self.ordenacao_var.get(),
                    'produto_especifico': self.produto_var.get()
                }
                
                pdf = PDFRelatorioABC()
                sucesso = pdf.gerar_relatorio(self.dados_filtrados, filtros, arquivo)
                
                if sucesso:
                    self.status_label.config(text=f"PDF gerado: {os.path.basename(arquivo)}")
                    messagebox.showinfo("Sucesso", f"Relatório gerado com sucesso!\n\n{arquivo}")
                    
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
            
            df_export = self.dados_filtrados.copy()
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
