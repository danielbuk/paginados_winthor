import oracledb
import pandas as pd
from pathlib import Path
from datetime import datetime
import locale
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Table, TableStyle, SimpleDocTemplate, Paragraph, Spacer
from dateutil.relativedelta import relativedelta
import sys
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.scrolledtext import ScrolledText

# Configuração do Oracle Instant Client
oracledb.init_oracle_client(lib_dir=r"C:\oracle\instantclient_23_9")

from google_sheets_api import get_vilog_stock_data

# ======= CONFIGURAÇÃO DE ACESSO ORACLE =======
DB_CONFIG = dict(
    host='10.0.0.10',
    port=1521,
    service='WINT',
    user='dicon',
    password='wdicon01'
)

try:
    locale.setlocale(locale.LC_ALL, 'pt_BR.UTF-8')
except:
    locale.setlocale(locale.LC_ALL, '')

SQL_PRODUTOS = """
SELECT 
    P.CODPROD, 
    P.DESCRICAO,
    P.EMBALAGEM,
    P.QTUNITCX,
    D.DESCRICAO AS DEPARTAMENTO,
    COALESCE((E.QTESTGER - E.QTRESERV - E.QTBLOQUEADA), 0) AS DISPONIVEL_UN
FROM PCPRODUT P
LEFT JOIN PCDEPTO D ON P.CODEPTO = D.CODEPTO
LEFT JOIN PCEST E ON P.CODPROD = E.CODPROD AND E.CODFILIAL = '1'
WHERE P.DTEXCLUSAO IS NULL
  AND (P.OBS2 <> 'FL' OR P.OBS2 IS NULL)
  AND P.REVENDA = 'S'
ORDER BY D.DESCRICAO ASC, P.DESCRICAO ASC
"""

SQL_COMPRAS = """
SELECT
    M.CODPROD,
    TRUNC(N.DTENT, 'MM') AS MES_REF,
    SUM(M.QT) AS QT_COMPRADA
FROM PCNFENT N
JOIN PCMOV M ON N.NUMTRANSENT = M.NUMTRANSENT AND M.CODOPER = 'E'
WHERE N.DTENT >= TRUNC(ADD_MONTHS(SYSDATE, -3), 'MM')
GROUP BY M.CODPROD, TRUNC(N.DTENT, 'MM')
"""

SQL_ULTIMA_VENDA = """
SELECT
    I.CODPROD,
    MAX(C.DATA) AS DT_ULTIMA_VENDA
FROM PCPEDC C
JOIN PCPEDI I ON C.NUMPED = I.NUMPED
WHERE C.POSICAO = 'F'
  AND C.DTCANCEL IS NULL
GROUP BY I.CODPROD
"""


def get_db_connection():
    dsn = f"{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['service']}"
    try:
        conn = oracledb.connect(user=DB_CONFIG['user'], password=DB_CONFIG['password'], dsn=dsn)
        return conn
    except Exception as e:
        print(f"Erro ao conectar ao banco Oracle: {e}")
        sys.exit(1)


def fetch_data(sql_query):
    conn = get_db_connection()
    try:
        df = pd.read_sql(sql_query, conn)
        df.columns = [x.lower() for x in df.columns]
        return df
    finally:
        conn.close()


def get_meses_analise():
    """Retorna o mês atual e os dois meses anteriores."""
    hoje = datetime.now()
    meses = []
    for retro in range(2, -1, -1):
        datames = hoje - relativedelta(months=retro)
        meses.append((datames.strftime('%Y%m'), datames.strftime('%b').capitalize()))
    return meses


def format_real(valor):
    try:
        return f"{float(valor):,.2f}".replace('.', ',')
    except:
        return "0,00"


class ProdutosSemVendaInterface:
    def __init__(self, master):
        self.master = master
        
        # Variáveis
        self.df_produtos = None
        self.df_compras = None
        self.df_vendas = None
        self.estoque_vilog = None
        self.produtos_filtrados = None
        self.produtos_selecionados = []
        
        # Criar frame principal
        self.main_frame = ttk.Frame(self.master, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid
        self.master.columnconfigure(0, weight=1)
        self.master.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(3, weight=1)
        
        # Carregar dados
        self.carregar_dados()
        
        # Criar interface
        self.criar_interface()
        
    def get_frame(self):
        """Retorna o frame principal da interface"""
        return self.main_frame
        
    def carregar_dados(self):
        """Carrega os dados do banco e planilha"""
        try:
            # Mostrar progresso
            self.master.config(cursor="wait")
            
            # Carregar dados
            self.df_produtos = fetch_data(SQL_PRODUTOS)
            self.df_compras = fetch_data(SQL_COMPRAS)
            self.df_vendas = fetch_data(SQL_ULTIMA_VENDA)
            self.estoque_vilog = get_vilog_stock_data()
            self.estoque_vilog = {str(k).strip(): v for k, v in self.estoque_vilog.items() if k}
            
            # Processar dados de vendas
            self.df_vendas['codprod'] = self.df_vendas['codprod'].astype(str)
            self.vendas_dict = pd.Series(self.df_vendas.dt_ultima_venda.values, index=self.df_vendas.codprod).to_dict()
            
            self.df_produtos['departamento'] = self.df_produtos['departamento'].fillna('Sem Departamento')
            
            messagebox.showinfo("Sucesso", "Dados carregados com sucesso!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar dados: {e}")
        finally:
            self.master.config(cursor="")
    
    def criar_interface(self):
        """Cria a interface gráfica"""
        # Título
        titulo = ttk.Label(self.main_frame, text="Sistema de Produtos Sem Venda", 
                          font=("Arial", 16, "bold"))
        titulo.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Frame de filtros
        self.filtros_frame = ttk.LabelFrame(self.main_frame, text="Filtros", padding="10")
        self.filtros_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        self.filtros_frame.columnconfigure(1, weight=1)
        self.filtros_frame.columnconfigure(3, weight=1)
        
        # Departamento
        ttk.Label(self.filtros_frame, text="Departamento:").grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        departamentos = sorted(self.df_produtos['departamento'].unique().tolist())
        self.departamento_var = tk.StringVar()
        self.combo_departamento = ttk.Combobox(self.filtros_frame, textvariable=self.departamento_var, 
                                              values=['Todos'] + departamentos, width=30)
        self.combo_departamento.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 20))
        self.combo_departamento.set('Todos')
        
        # Dias mínimos sem venda
        ttk.Label(self.filtros_frame, text="Dias mínimos sem venda:").grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        self.dias_min_var = tk.StringVar(value="1")
        self.entry_dias = ttk.Entry(self.filtros_frame, textvariable=self.dias_min_var, width=10)
        self.entry_dias.grid(row=0, column=3, sticky=tk.W)
        
        # Estoque mínimo
        ttk.Label(self.filtros_frame, text="Estoque mínimo (caixas):").grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.estoque_min_var = tk.StringVar(value="0")
        self.entry_estoque = ttk.Entry(self.filtros_frame, textvariable=self.estoque_min_var, width=10)
        self.entry_estoque.grid(row=1, column=1, sticky=tk.W, pady=(10, 0))
        
        # Compras mínimas
        ttk.Label(self.filtros_frame, text="Compras mínimas (caixas):").grid(row=1, column=2, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.compras_min_var = tk.StringVar(value="0")
        self.entry_compras = ttk.Entry(self.filtros_frame, textvariable=self.compras_min_var, width=10)
        self.entry_compras.grid(row=1, column=3, sticky=tk.W, pady=(10, 0))
        
        # Limite de produtos
        ttk.Label(self.filtros_frame, text="Limite de produtos:").grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        self.limite_var = tk.StringVar(value="0")
        self.entry_limite = ttk.Entry(self.filtros_frame, textvariable=self.limite_var, width=10)
        self.entry_limite.grid(row=2, column=1, sticky=tk.W, pady=(10, 0))
        
        # Botão filtrar
        ttk.Button(self.filtros_frame, text="Filtrar Produtos", command=self.filtrar_produtos).grid(row=2, column=2, columnspan=2, pady=(10, 0))
        
        # Frame da lista de produtos
        lista_frame = ttk.LabelFrame(self.main_frame, text="Produtos Sem Venda", padding="10")
        lista_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        lista_frame.columnconfigure(0, weight=1)
        lista_frame.rowconfigure(0, weight=1)
        
        # Treeview para produtos
        colunas = ('selecionado', 'codigo', 'produto', 'departamento', 'embalagem', 'dias_sem_venda', 'estoque_dicon', 'estoque_vilog', 'total')
        self.tree = ttk.Treeview(lista_frame, columns=colunas, show='headings', height=15)
        
        # Configurar colunas
        self.tree.heading('selecionado', text='✓')
        self.tree.heading('codigo', text='Código')
        self.tree.heading('produto', text='Produto')
        self.tree.heading('departamento', text='Departamento')
        self.tree.heading('embalagem', text='Embalagem')
        self.tree.heading('dias_sem_venda', text='Dias s/ Venda')
        self.tree.heading('estoque_dicon', text='Est. DICON')
        self.tree.heading('estoque_vilog', text='Est. VILOG')
        self.tree.heading('total', text='Total')
        
        self.tree.column('selecionado', width=30, anchor='center')
        self.tree.column('codigo', width=80)
        self.tree.column('produto', width=300)
        self.tree.column('departamento', width=150)
        self.tree.column('embalagem', width=100)
        self.tree.column('dias_sem_venda', width=100)
        self.tree.column('estoque_dicon', width=80)
        self.tree.column('estoque_vilog', width=80)
        self.tree.column('total', width=80)
        
        # Bind para clique na coluna de seleção
        self.tree.bind('<Button-1>', self.on_click)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(lista_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Frame de controles
        controles_frame = ttk.Frame(self.main_frame)
        controles_frame.grid(row=3, column=0, columnspan=3, pady=(10, 0))
        
        # Botões
        ttk.Button(controles_frame, text="Selecionar Todos", command=self.selecionar_todos).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(controles_frame, text="Limpar Seleção", command=self.limpar_selecao).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(controles_frame, text="Gerar PDF", command=self.gerar_pdf).pack(side=tk.LEFT, padx=(0, 10))
        
        # Status
        self.status_label = ttk.Label(self.main_frame, text="Pronto para filtrar produtos")
        self.status_label.grid(row=4, column=0, columnspan=3, pady=(10, 0))
    
    def filtrar_produtos(self):
        """Filtra produtos baseado nos critérios selecionados"""
        try:
            # Obter valores dos filtros
            departamento = self.departamento_var.get()
            dias_min = int(self.dias_min_var.get() or 1)
            estoque_min = int(self.estoque_min_var.get() or 0)
            compras_min = int(self.compras_min_var.get() or 0)
            limite = int(self.limite_var.get() or 0)
            
            # Filtrar por departamento
            if departamento == 'Todos':
                produtos_temp = self.df_produtos.copy()
            else:
                produtos_temp = self.df_produtos[self.df_produtos['departamento'] == departamento].copy()
            
            if produtos_temp.empty:
                messagebox.showwarning("Aviso", "Nenhum produto encontrado para o departamento selecionado!")
                return
            
            # Processar dados de compras
            meses_ref = get_meses_analise()
            meses_ano = [m[0] for m in meses_ref]
            meses_nome = [m[1] for m in meses_ref]
            
            self.df_compras['yyyymm'] = self.df_compras['mes_ref'].dt.strftime('%Y%m')
            compras_grouped = self.df_compras.groupby(['codprod', 'yyyymm'], as_index=False)['qt_comprada'].sum()
            
            compras_dict = {}
            for _, row in compras_grouped.iterrows():
                codprod = str(row['codprod']).strip()
                mes = row['yyyymm']
                if mes in meses_ano:
                    if codprod not in compras_dict:
                        compras_dict[codprod] = {m: 0 for m in meses_nome}
                    compras_dict[codprod][meses_nome[meses_ano.index(mes)]] = int(row['qt_comprada'])
            
            # Processar produtos
            hoje = datetime.now()
            rows_temp = []
            
            for _, p in produtos_temp.iterrows():
                codprod = str(p['codprod']).strip()
                nome = p['descricao']
                embalagem = p['embalagem'] or ''
                qtunitcx = int(float(p.get('qtunitcx') or 0))
                
                # Calcular compras
                compras_meses_units = compras_dict.get(codprod, {m: 0 for m in meses_nome})
                compras_meses_caixas = []
                soma_compras_caixas = 0
                for mn in meses_nome:
                    qtqtd = compras_meses_units[mn]
                    if qtunitcx > 0:
                        caixas = int(round(qtqtd / qtunitcx))
                    else:
                        caixas = 0
                    compras_meses_caixas.append(caixas)
                    soma_compras_caixas += caixas
                
                # Calcular estoques
                estoque_dicon_unidades = int(p.get('disponivel_un') or 0)
                estoque_dicon_caixas = int(round(estoque_dicon_unidades / qtunitcx)) if qtunitcx > 0 else 0
                estoque_vilog_caixas = self.estoque_vilog.get(codprod, 0)
                estoque_total_caixas = estoque_dicon_caixas + estoque_vilog_caixas
                
                # Calcular dias sem venda
                ultima_venda = self.vendas_dict.get(codprod)
                dias_sem_venda = (hoje - ultima_venda).days if ultima_venda else 9999
                
                # Aplicar filtros
                if (dias_sem_venda >= dias_min and 
                    estoque_total_caixas >= estoque_min and 
                    soma_compras_caixas >= compras_min):
                    
                    rows_temp.append([
                        dias_sem_venda,
                        estoque_total_caixas,
                        nome.lower(),
                        codprod,
                        nome,
                        embalagem,
                        dias_sem_venda if dias_sem_venda != 9999 else 'Nunca Vendeu',
                        estoque_dicon_caixas,
                        estoque_vilog_caixas,
                        estoque_total_caixas,
                        compras_meses_caixas
                    ])
            
            if not rows_temp:
                messagebox.showwarning("Aviso", "Nenhum produto encontrado para os filtros aplicados!")
                return
            
            # Ordenar por dias sem venda (maior primeiro)
            rows_temp.sort(key=lambda x: (-x[0], -x[1], x[2]))
            
            # Aplicar limite
            if limite > 0:
                rows_temp = rows_temp[:limite]
            
            # Armazenar dados filtrados
            self.produtos_filtrados = rows_temp
            
            # Atualizar lista
            self.atualizar_lista()
            
            self.status_label.config(text=f"Encontrados {len(rows_temp)} produtos sem venda")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao filtrar produtos: {e}")
    
    def atualizar_lista(self):
        """Atualiza a lista de produtos na interface"""
        # Limpar lista atual
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        if not self.produtos_filtrados:
            return
        
        # Adicionar produtos filtrados
        for row in self.produtos_filtrados:
            self.tree.insert('', 'end', values=(
                '',  # Coluna de seleção (vazia inicialmente)
                row[3],  # código
                row[4][:50] + "..." if len(row[4]) > 50 else row[4],  # produto
                self.departamento_var.get(),  # departamento
                row[5],  # embalagem
                row[6],  # dias sem venda
                row[7],  # estoque dicon
                row[8],  # estoque vilog
                row[9]   # total
            ))
    
    def on_click(self, event):
        """Gerencia cliques na coluna de seleção"""
        region = self.tree.identify("region", event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            if column == '#1':  # Coluna de seleção
                item = self.tree.identify_row(event.y)
                if item:
                    valores = list(self.tree.item(item, 'values'))
                    if valores[0] == '':  # Não selecionado
                        valores[0] = '✓'
                        self.tree.selection_add(item)
                    else:  # Já selecionado
                        valores[0] = ''
                        self.tree.selection_remove(item)
                    self.tree.item(item, values=valores)
    
    def selecionar_todos(self):
        """Seleciona todos os produtos da lista"""
        for item in self.tree.get_children():
            valores = list(self.tree.item(item, 'values'))
            valores[0] = '✓'
            self.tree.item(item, values=valores)
            self.tree.selection_add(item)
    
    def limpar_selecao(self):
        """Limpa a seleção atual"""
        for item in self.tree.get_children():
            valores = list(self.tree.item(item, 'values'))
            valores[0] = ''
            self.tree.item(item, values=valores)
            self.tree.selection_remove(item)
    
    def gerar_pdf(self):
        """Gera o PDF com os produtos selecionados"""
        try:
            # Obter produtos selecionados
            produtos_selecionados = []
            for item in self.tree.get_children():
                valores = self.tree.item(item, 'values')
                if valores[0] == '✓':  # Se tem checkbox marcado
                    produtos_selecionados.append(valores[1])  # Adiciona o código do produto
            
            if not produtos_selecionados:
                messagebox.showwarning("Aviso", "Selecione pelo menos um produto!")
                return
            
            # Filtrar produtos selecionados
            produtos_pdf = [row for row in self.produtos_filtrados if row[3] in produtos_selecionados]
            
            if not produtos_pdf:
                messagebox.showerror("Erro", "Nenhum produto válido selecionado!")
                return
            
            # Gerar PDF
            self.criar_pdf(produtos_pdf)
            
            messagebox.showinfo("Sucesso", "PDF gerado com sucesso!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao gerar PDF: {e}")
    
    def criar_pdf(self, produtos):
        """Cria o PDF com os produtos selecionados"""
        meses_ref = get_meses_analise()
        meses_nome = [m[1] for m in meses_ref]
        meses_nome_compra = [f"{m} (compra)" for m in meses_nome]
        
        # Preparar dados para PDF
        data = [['Código', 'Produto', 'Embalagem'] + meses_nome_compra + ['Qtd DICON', 'Qtd VILOG', 'Est. Total', 'Dias s/ Venda']]
        
        for row in produtos:
            data.append([
                row[3],  # código
                row[4],  # produto
                row[5],  # embalagem
                *row[10],  # compras dos meses
                row[7],  # estoque dicon
                row[8],  # estoque vilog
                row[9],  # estoque total
                row[6]   # dias sem venda
            ])
        
        # Configurar PDF
        colwidths = [18 * mm, 75 * mm, 24 * mm, 25 * mm, 25 * mm, 25 * mm, 22 * mm, 22 * mm, 22 * mm, 22 * mm]
        
        # Nome do arquivo
        nome_arquivo = f'produtos_sem_venda_{datetime.today().strftime("%Y%m%d_%H%M")}.pdf'
        pdf_path = Path(nome_arquivo)
        
        doc = SimpleDocTemplate(str(pdf_path), pagesize=landscape(A4), margin=12 * mm)
        styleSheet = getSampleStyleSheet()
        
        titulo_principal = f"Relatório de Produtos Sem Venda"
        filtro_dias_info = f"<br/><font size=9>Filtro Dias: >= {self.dias_min_var.get()} dias</font>"
        filtro_estoque_info = f"<br/><font size=9>Filtro Estoque: >= {self.estoque_min_var.get()} caixas</font>" if int(self.estoque_min_var.get() or 0) > 0 else ""
        filtro_compras_info = f"<br/><font size=9>Filtro Compra: >= {self.compras_min_var.get()} caixas</font>" if int(self.compras_min_var.get() or 0) > 0 else ""
        
        titulo = Paragraph(
            f"<b>{titulo_principal}</b>"
            f"<br/>Departamento: <b>{self.departamento_var.get()}</b>"
            f"{filtro_dias_info}{filtro_estoque_info}{filtro_compras_info}"
            f"<br/><font size=10>Gerado em {datetime.now().strftime('%d/%m/%Y %H:%M')}</font>",
            styleSheet['Title']
        )
        
        style = TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#A03333")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.15, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.linen]),
            ('PADDING', (0, 0), (-1, 0), 6),
            ('ALIGN', (1, 1), (1, -1), 'LEFT'),
        ])
        
        table = Table(data, repeatRows=1, colWidths=colwidths)
        table.setStyle(style)
        
        doc.build([titulo, Spacer(1, 6 * mm), table])
        
        # Abrir o PDF
        import os
        os.startfile(str(pdf_path.resolve()))


def main():
    root = tk.Tk()
    root.title("Sistema de Produtos Sem Venda")
    root.geometry("1400x900")
    app = ProdutosSemVendaInterface(root)
    root.mainloop()


if __name__ == "__main__":
    main()
