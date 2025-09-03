# -*- coding: utf-8 -*-
"""
Exemplo de Conexão com Banco de Dados
Substitua os dados de exemplo por dados reais do WinThor
"""

import pandas as pd
import pyodbc
import cx_Oracle
import mysql.connector
import psycopg2
from typing import Dict, List, Any, Optional
import logging

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ConexaoBancoDados:
    """Classe para gerenciar conexões com diferentes tipos de banco de dados"""
    
    def __init__(self, tipo_banco: str, config: Dict[str, Any]):
        """
        Inicializa a conexão com o banco de dados
        
        Args:
            tipo_banco (str): Tipo do banco (sqlserver, oracle, mysql, postgresql)
            config (dict): Configurações de conexão
        """
        self.tipo_banco = tipo_banco
        self.config = config
        self.conexao = None
        
    def conectar(self) -> bool:
        """Estabelece conexão com o banco de dados"""
        try:
            if self.tipo_banco == 'sqlserver':
                self.conexao = self._conectar_sqlserver()
            elif self.tipo_banco == 'oracle':
                self.conexao = self._conectar_oracle()
            elif self.tipo_banco == 'mysql':
                self.conexao = self._conectar_mysql()
            elif self.tipo_banco == 'postgresql':
                self.conexao = self._conectar_postgresql()
            else:
                raise ValueError(f"Tipo de banco não suportado: {self.tipo_banco}")
            
            return self.conexao is not None
            
        except Exception as e:
            logger.error(f"Erro ao conectar com {self.tipo_banco}: {e}")
            return False
    
    def _conectar_sqlserver(self):
        """Conecta com SQL Server (WinThor)"""
        try:
            # String de conexão para SQL Server
            conn_str = (
                f"DRIVER={{{self.config['driver']}}};"
                f"SERVER={self.config['servidor']};"
                f"DATABASE={self.config['banco']};"
                f"UID={self.config['usuario']};"
                f"PWD={self.config['senha']};"
                f"TIMEOUT={self.config['timeout']};"
            )
            
            conexao = pyodbc.connect(conn_str)
            logger.info("Conexão com SQL Server estabelecida com sucesso")
            return conexao
            
        except Exception as e:
            logger.error(f"Erro ao conectar com SQL Server: {e}")
            return None
    
    def _conectar_oracle(self):
        """Conecta com Oracle"""
        try:
            # String de conexão para Oracle
            conn_str = (
                f"{self.config['usuario']}/{self.config['senha']}@"
                f"{self.config['servidor']}:{self.config['porta']}/"
                f"{self.config['banco']}"
            )
            
            conexao = cx_Oracle.connect(conn_str)
            logger.info("Conexão com Oracle estabelecida com sucesso")
            return conexao
            
        except Exception as e:
            logger.error(f"Erro ao conectar com Oracle: {e}")
            return None
    
    def _conectar_mysql(self):
        """Conecta com MySQL"""
        try:
            conexao = mysql.connector.connect(
                host=self.config['servidor'],
                port=self.config['porta'],
                database=self.config['banco'],
                user=self.config['usuario'],
                password=self.config['senha']
            )
            logger.info("Conexão com MySQL estabelecida com sucesso")
            return conexao
            
        except Exception as e:
            logger.error(f"Erro ao conectar com MySQL: {e}")
            return None
    
    def _conectar_postgresql(self):
        """Conecta com PostgreSQL"""
        try:
            conexao = psycopg2.connect(
                host=self.config['servidor'],
                port=self.config['porta'],
                database=self.config['banco'],
                user=self.config['usuario'],
                password=self.config['senha']
            )
            logger.info("Conexão com PostgreSQL estabelecida com sucesso")
            return conexao
            
        except Exception as e:
            logger.error(f"Erro ao conectar com PostgreSQL: {e}")
            return None
    
    def desconectar(self):
        """Fecha a conexão com o banco de dados"""
        if self.conexao:
            try:
                self.conexao.close()
                logger.info("Conexão fechada com sucesso")
            except Exception as e:
                logger.error(f"Erro ao fechar conexão: {e}")
    
    def executar_query(self, query: str, params: Optional[Dict] = None) -> pd.DataFrame:
        """
        Executa uma query SQL e retorna os resultados como DataFrame
        
        Args:
            query (str): Query SQL a ser executada
            params (dict, optional): Parâmetros para a query
            
        Returns:
            pd.DataFrame: Resultados da query
        """
        if not self.conexao:
            raise ConnectionError("Conexão com banco não estabelecida")
        
        try:
            if params:
                df = pd.read_sql(query, self.conexao, params=params)
            else:
                df = pd.read_sql(query, self.conexao)
            
            logger.info(f"Query executada com sucesso. {len(df)} registros retornados")
            return df
            
        except Exception as e:
            logger.error(f"Erro ao executar query: {e}")
            raise

class DadosWinThor:
    """Classe para obter dados do sistema WinThor"""
    
    def __init__(self, config_conexao: Dict[str, Any]):
        """
        Inicializa a classe de dados WinThor
        
        Args:
            config_conexao (dict): Configurações de conexão com o banco
        """
        self.config_conexao = config_conexao
        self.conexao = None
        
    def conectar(self) -> bool:
        """Conecta com o banco WinThor"""
        self.conexao = ConexaoBancoDados('sqlserver', self.config_conexao)
        return self.conexao.conectar()
    
    def desconectar(self):
        """Desconecta do banco WinThor"""
        if self.conexao:
            self.conexao.desconectar()
    
    def obter_relatorio_abc(self, data_inicio: str, data_fim: str, 
                           departamento: str = None, fornecedor: str = None,
                           produto_especifico: str = None) -> pd.DataFrame:
        """
        Obtém dados para o relatório ABC de Venda e Margem
        
        Args:
            data_inicio (str): Data de início no formato DD/MM/YYYY
            data_fim (str): Data de fim no formato DD/MM/YYYY
            departamento (str, optional): Código do departamento
            fornecedor (str, optional): Código do fornecedor
            produto_especifico (str, optional): Nome/código do produto
            
        Returns:
            pd.DataFrame: Dados do relatório
        """
        try:
            # Query base para o relatório ABC
            query = self._construir_query_abc(
                data_inicio, data_fim, departamento, fornecedor, produto_especifico
            )
            
            # Executa a query
            df = self.conexao.executar_query(query)
            
            # Processa os dados
            df_processado = self._processar_dados_relatorio(df)
            
            return df_processado
            
        except Exception as e:
            logger.error(f"Erro ao obter relatório ABC: {e}")
            raise
    
    def _construir_query_abc(self, data_inicio: str, data_fim: str,
                            departamento: str = None, fornecedor: str = None,
                            produto_especifico: str = None) -> str:
        """
        Constrói a query SQL para o relatório ABC
        
        Args:
            data_inicio (str): Data de início
            data_fim (str): Data de fim
            departamento (str, optional): Código do departamento
            fornecedor (str, optional): Código do fornecedor
            produto_especifico (str, optional): Nome/código do produto
            
        Returns:
            str: Query SQL completa
        """
        # Converte datas para formato SQL Server
        data_inicio_sql = f"'{data_inicio[6:10]}-{data_inicio[3:5]}-{data_inicio[0:2]}'"
        data_fim_sql = f"'{data_fim[6:10]}-{data_fim[3:5]}-{data_fim[0:2]}'"
        
        # Query base (ajuste conforme estrutura do seu banco WinThor)
        query = f"""
        SELECT 
            p.CODIGO as cod_produto,
            p.DESCRICAO as descricao_produto,
            p.EMBALAGEM as embalagem,
            d.DESCRICAO as departamento,
            f.RAZAO_SOCIAL as fornecedor,
            e.QUANTIDADE as qt_estoque,
            e.QUANTIDADE * p.PRECO_CUSTO as valor_estoque,
            i.QUANTIDADE as qt_entrada,
            i.QUANTIDADE * i.PRECO_UNITARIO as valor_entrada,
            v.QUANTIDADE as qt_venda,
            v.QUANTIDADE * v.PRECO_UNITARIO as valor_venda,
            (v.QUANTIDADE * v.PRECO_UNITARIO) - (v.QUANTIDADE * i.PRECO_UNITARIO) as valor_contribuicao
        FROM PRODUTOS p
        LEFT JOIN DEPARTAMENTOS d ON p.DEPARTAMENTO = d.CODIGO
        LEFT JOIN FORNECEDORES f ON p.FORNECEDOR = f.CODIGO
        LEFT JOIN ESTOQUE e ON p.CODIGO = e.PRODUTO
        LEFT JOIN ITENS_ENTRADA i ON p.CODIGO = i.PRODUTO 
            AND i.DATA_ENTRADA BETWEEN {data_inicio_sql} AND {data_fim_sql}
        LEFT JOIN ITENS_VENDA v ON p.CODIGO = v.PRODUTO 
            AND v.DATA_VENDA BETWEEN {data_inicio_sql} AND {data_fim_sql}
        WHERE 1=1
        """
        
        # Adiciona filtros
        if departamento and departamento != 'Todos':
            query += f" AND p.DEPARTAMENTO = '{departamento}'"
        
        if fornecedor and fornecedor != 'Todos':
            query += f" AND p.FORNECEDOR = '{fornecedor}'"
        
        if produto_especifico:
            query += f" AND (p.CODIGO LIKE '%{produto_especifico}%' OR p.DESCRICAO LIKE '%{produto_especifico}%')"
        
        query += " ORDER BY v.QUANTIDADE * v.PRECO_UNITARIO DESC"
        
        return query
    
    def _processar_dados_relatorio(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Processa os dados brutos do relatório
        
        Args:
            df (pd.DataFrame): DataFrame com dados brutos
            
        Returns:
            pd.DataFrame: DataFrame processado
        """
        try:
            # Remove registros com valores nulos
            df = df.dropna(subset=['valor_venda', 'valor_entrada'])
            
            # Calcula margem de lucro
            df['margem_lucro'] = (
                (df['valor_contribuicao'] / df['valor_venda']) * 100
            ).fillna(0).round(2)
            
            # Calcula percentuais
            total_entrada = df['valor_entrada'].sum()
            total_venda = df['valor_venda'].sum()
            total_contribuicao = df['valor_contribuicao'].sum()
            
            df['perc_entrada'] = (df['valor_entrada'] / total_entrada * 100).round(2)
            df['perc_venda'] = (df['valor_venda'] / total_venda * 100).round(2)
            df['perc_contribuicao'] = (df['valor_contribuicao'] / total_contribuicao * 100).round(2)
            
            # Adiciona posição
            df = df.sort_values('valor_venda', ascending=False).reset_index(drop=True)
            df['posicao'] = range(1, len(df) + 1)
            
            # Calcula percentual acumulado
            df['perc_acumulado'] = df['perc_venda'].cumsum().round(2)
            
            # Combina código e descrição do produto
            df['cod_produto'] = df['cod_produto'] + ' ' + df['descricao_produto']
            
            # Seleciona colunas finais
            colunas_finais = [
                'posicao', 'cod_produto', 'embalagem', 'departamento', 'fornecedor',
                'qt_estoque', 'valor_estoque', 'qt_entrada', 'valor_entrada',
                'qt_venda', 'valor_venda', 'valor_contribuicao', 'margem_lucro',
                'perc_entrada', 'perc_venda', 'perc_contribuicao', 'perc_acumulado'
            ]
            
            return df[colunas_finais]
            
        except Exception as e:
            logger.error(f"Erro ao processar dados: {e}")
            raise

# Exemplo de uso
def exemplo_uso_banco_real():
    """Exemplo de como usar a classe de dados reais"""
    
    # Configuração de conexão (ajuste para seu ambiente)
    config_conexao = {
        'tipo': 'sqlserver',
        'servidor': 'SEU_SERVIDOR',
        'porta': 1433,
        'banco': 'WINTOR',
        'usuario': 'SEU_USUARIO',
        'senha': 'SUA_SENHA',
        'timeout': 30,
        'driver': 'ODBC Driver 17 for SQL Server'
    }
    
    try:
        # Cria instância dos dados WinThor
        dados_wintor = DadosWinThor(config_conexao)
        
        # Conecta com o banco
        if dados_wintor.conectar():
            print("✅ Conectado com sucesso ao banco WinThor!")
            
            # Obtém dados do relatório
            df_relatorio = dados_wintor.obter_relatorio_abc(
                data_inicio='01/08/2025',
                data_fim='31/08/2025',
                departamento='102',  # Congelados
                fornecedor='Todos'
            )
            
            print(f"📊 Relatório gerado com {len(df_relatorio)} produtos")
            print("\nPrimeiros 5 registros:")
            print(df_relatorio.head())
            
            # Desconecta do banco
            dados_wintor.desconectar()
            
        else:
            print("❌ Falha ao conectar com o banco")
            
    except Exception as e:
        print(f"❌ Erro: {e}")

# Exemplo de integração com o sistema principal
def integrar_com_sistema_principal():
    """
    Exemplo de como integrar esta classe com o sistema principal
    Substitua a função _criar_dados_exemplo() na classe RelatorioABCVendaMargem
    """
    
    # Na classe RelatorioABCVendaMargem, substitua:
    # def _criar_dados_exemplo(self) -> pd.DataFrame:
    #     return self._obter_dados_reais()
    
    # def _obter_dados_reais(self) -> pd.DataFrame:
    #     """Obtém dados reais do banco WinThor"""
    #     try:
    #         dados_wintor = DadosWinThor(self.config_banco)
    #         if dados_wintor.conectar():
    #             df = dados_wintor.obter_relatorio_abc(
    #                 data_inicio='01/08/2025',
    #                 data_fim='31/08/2025'
    #             )
    #             dados_wintor.desconectar()
    #             return df
    #         else:
    #             logger.warning("Falha ao conectar com banco, usando dados de exemplo")
    #             return self._criar_dados_exemplo_fallback()
    #     except Exception as e:
    #         logger.error(f"Erro ao obter dados reais: {e}")
    #         return self._criar_dados_exemplo_fallback()

if __name__ == "__main__":
    print("🔗 Exemplo de Conexão com Banco de Dados")
    print("=" * 50)
    
    # Valida configurações
    print("📋 Configurações de exemplo:")
    config_exemplo = {
        'tipo': 'sqlserver',
        'servidor': 'localhost',
        'porta': 1433,
        'banco': 'WINTOR',
        'usuario': 'usuario',
        'senha': 'senha',
        'timeout': 30,
        'driver': 'ODBC Driver 17 for SQL Server'
    }
    
    for chave, valor in config_exemplo.items():
        print(f"   {chave}: {valor}")
    
    print("\n⚠️  IMPORTANTE:")
    print("   - Ajuste as configurações para seu ambiente")
    print("   - Instale os drivers necessários")
    print("   - Teste a conexão antes de usar")
    print("   - Consulte a documentação do WinThor para a estrutura das tabelas")
    
    print("\n📚 Para usar:")
    print("   1. Ajuste config_conexao com seus dados")
    print("   2. Modifique a query SQL conforme sua estrutura")
    print("   3. Integre com o sistema principal")
    print("   4. Teste com dados pequenos primeiro")
