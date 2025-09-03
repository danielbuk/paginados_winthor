import tkinter as tk
from tkinter import ttk
from produtos_semvenda_interface import ProdutosSemVendaInterface
from falta_produtos_interface import FaltaProdutosInterface


class SistemaUnificado:
    def __init__(self):
        # Criar janela principal
        self.root = tk.Tk()
        self.root.title("Sistema Unificado de Gestão de Produtos")
        self.root.geometry("1400x900")
        
        # Configurar grid da janela principal
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Criar notebook (sistema de abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=10, pady=10)
        
        # Criar as interfaces
        self.criar_abas()
        
        # Botão de sair
        self.criar_botao_sair()
        
    def criar_abas(self):
        """Cria as abas com as interfaces"""
        # Aba 1: Produtos Sem Venda
        self.aba_produtos_sem_venda = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_produtos_sem_venda, text="Produtos Sem Venda")
        
        # Instanciar interface de produtos sem venda
        self.interface_produtos_sem_venda = ProdutosSemVendaInterface(self.aba_produtos_sem_venda)
        frame_produtos_sem_venda = self.interface_produtos_sem_venda.get_frame()
        frame_produtos_sem_venda.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid da aba
        self.aba_produtos_sem_venda.columnconfigure(0, weight=1)
        self.aba_produtos_sem_venda.rowconfigure(0, weight=1)
        
        # Aba 2: Falta de Produtos
        self.aba_falta_produtos = ttk.Frame(self.notebook)
        self.notebook.add(self.aba_falta_produtos, text="Falta de Produtos")
        
        # Instanciar interface de falta de produtos
        self.interface_falta_produtos = FaltaProdutosInterface(self.aba_falta_produtos)
        frame_falta_produtos = self.interface_falta_produtos.get_frame()
        frame_falta_produtos.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurar grid da aba
        self.aba_falta_produtos.columnconfigure(0, weight=1)
        self.aba_falta_produtos.rowconfigure(0, weight=1)
        
    def criar_botao_sair(self):
        """Cria o botão de sair na parte inferior da janela"""
        frame_botao = ttk.Frame(self.root)
        frame_botao.grid(row=1, column=0, pady=(0, 10))
        
        ttk.Button(frame_botao, text="Sair", command=self.sair).pack()
        
    def sair(self):
        """Função para sair da aplicação"""
        self.root.quit()
        
    def executar(self):
        """Executa a aplicação"""
        self.root.mainloop()


def main():
    """Função principal"""
    app = SistemaUnificado()
    app.executar()


if __name__ == "__main__":
    main()
