#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema Unificado de Relatórios PAG
Interface gráfica com abas para todas as funcionalidades
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Adiciona o diretório atual ao path para importar os módulos
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from produtos_semvenda_interface import ProdutosSemVendaInterface
from falta_produtos_interface import FaltaProdutosInterface
from relatorio_abc_oracle import RelatorioABCOracle


class SistemaUnificado:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🏢 Central de Relatórios PAG - Sistema Unificado")
        self.root.geometry("1400x900")
        
        # Configurar estilo
        style = ttk.Style()
        style.theme_use('clam')
        
        # Criar notebook (abas)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Aba 1: Produtos Sem Venda
        self.tab_produtos_sem_venda = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_produtos_sem_venda, text="📦 Produtos Sem Venda")
        
        # Aba 2: Falta de Produtos
        self.tab_falta_produtos = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_falta_produtos, text="🔍 Falta de Produtos")
        
        # Aba 3: Relatório ABC
        self.tab_relatorio_abc_oracle = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_relatorio_abc_oracle, text="📊 Relatório ABC")
        
        # Inicializar interfaces
        self.inicializar_interfaces()
        
        # Configurar fechamento da janela
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def inicializar_interfaces(self):
        """Inicializa as interfaces nas abas"""
        try:
            # Interface de Produtos Sem Venda
            self.interface_produtos_sem_venda = ProdutosSemVendaInterface(self.tab_produtos_sem_venda)
            self.interface_produtos_sem_venda.get_frame().pack(fill='both', expand=True, padx=10, pady=10)
            
            # Interface de Falta de Produtos
            self.interface_falta_produtos = FaltaProdutosInterface(self.tab_falta_produtos)
            self.interface_falta_produtos.get_frame().pack(fill='both', expand=True, padx=10, pady=10)
            
            # Interface do Relatório ABC Oracle
            self.interface_relatorio_abc = RelatorioABCOracle(self.tab_relatorio_abc_oracle)
            self.interface_relatorio_abc.get_frame().pack(fill='both', expand=True, padx=10, pady=10)
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao inicializar interfaces: {e}")
            print(f"Erro detalhado: {e}")
            import traceback
            traceback.print_exc()
    
    def on_closing(self):
        """Função executada ao fechar a janela"""
        try:
            self.root.quit()
            self.root.destroy()
        except:
            pass
    
    def run(self):
        """Executa o sistema"""
        try:
            self.root.mainloop()
        except Exception as e:
            print(f"Erro ao executar sistema: {e}")
            import traceback
            traceback.print_exc()

def main():
    """Função principal"""
    try:
        print("🚀 Iniciando Central de Relatórios PAG - Sistema Unificado...")
        app = SistemaUnificado()
        app.run()
    except Exception as e:
        print(f"❌ Erro crítico: {e}")
        import traceback
        traceback.print_exc()
        input("Pressione Enter para sair...")

if __name__ == "__main__":
    main()
