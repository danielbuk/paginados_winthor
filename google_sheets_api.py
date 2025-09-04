# google_sheets_api.py

import gspread
from google.oauth2.service_account import Credentials
import pandas as pd

# --- Configurações do Google Sheets ---
import os

# Obtém o diretório onde este arquivo está localizado
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GOOGLE_CREDENTIALS_FILE = os.path.join(SCRIPT_DIR, 'tensile-proxy-468412-t2-dd576fcb8c22.json')

def _get_worksheet(spreadsheet_name, worksheet_name):
    """Função auxiliar para conectar e abrir uma aba específica."""
    try:
        scopes = [
            'https://www.googleapis.com/auth/spreadsheets',
            'https://www.googleapis.com/auth/drive'
        ]
        creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_FILE, scopes=scopes)
        client = gspread.authorize(creds)
        spreadsheet = client.open(spreadsheet_name)
        return spreadsheet.worksheet(worksheet_name)
    except gspread.exceptions.SpreadsheetNotFound:
        print(f"ERRO CRÍTICO: Planilha '{spreadsheet_name}' não encontrada.")
        return None
    except gspread.exceptions.WorksheetNotFound:
        print(f"ERRO CRÍTICO: Aba '{worksheet_name}' não encontrada na planilha '{spreadsheet_name}'.")
        return None
    except Exception as e:
        print(f"ATENÇÃO: Erro inesperado ao conectar ao Google Sheets: {e}")
        return None

def get_google_sheets_data():
    """
    Busca os dados da planilha de PREÇOS e retorna um dicionário otimizado.
    """
    print("Iniciando conexão com a planilha de preços DICON...")
    worksheet = _get_worksheet('TABELA_DICON(NOVA)', 'TABELA-PREÇOS-DICON')
    if not worksheet:
        return {}

    data = worksheet.get_all_values()

    if not data or len(data) < 1:
        print("ATENÇÃO: A planilha de preços está vazia ou não contém cabeçalhos.")
        return {}

    info_produtos = {}
    for row in data[1:]:  # Pula o cabeçalho
        try:
            cod_bruto = row[1].strip()
            if cod_bruto.isdigit() and len(cod_bruto) <= 4:
                info_produtos[cod_bruto] = {
                    'tipo_tributario': row[0].strip().upper() if len(row) > 0 else '',
                    'paletizacao': row[6] if len(row) > 6 else '',
                    'preco_principal': row[8] if len(row) > 8 else '',
                    'qtd_1': row[9] if len(row) > 9 else '',
                    'preco_1': row[10] if len(row) > 10 else '',
                    'qtd_2': row[11] if len(row) > 11 else '',
                    'preco_2': row[12] if len(row) > 12 else '',
                    'qtd_3': row[13] if len(row) > 13 else '',
                    'preco_3': row[14] if len(row) > 14 else '',
                    'qtd_4': row[15] if len(row) > 15 else '',
                    'preco_4': row[16] if len(row) > 16 else ''
                }
        except (IndexError, Exception):
            continue

    print(f"Dados de preços processados. {len(info_produtos)} produtos válidos encontrados.")
    return info_produtos

def get_vilog_stock_data():
    """
    Busca os dados de estoque da planilha VILOG e retorna um dicionário
    no formato {codprod: quantidade}.
    """
    print("Iniciando conexão com a planilha de estoque VILOG...")
    worksheet = _get_worksheet('VILOG', 'CALCULADO')
    if not worksheet:
        return {}

    data = worksheet.get_all_values()

    if not data or len(data) < 1:
        print("ATENÇÃO: A planilha VILOG está vazia ou não contém cabeçalhos.")
        return {}

    estoque_vilog = {}
    for row in data[1:]:  # Pula o cabeçalho
        try:
            # <<< AJUSTE FEITO AQUI >>>
            # Assumindo: Coluna A (índice 0) = Cód. Produto, Coluna E (índice 4) = Quantidade em CX
            if len(row) > 4: # Garante que a linha tem pelo menos 5 colunas
                cod_prod = row[0].strip()
                qtde_cx_str = row[4].strip() # <<< ALTERADO DE 1 PARA 4 PARA PEGAR A COLUNA E >>>

                if cod_prod.isdigit() and qtde_cx_str:
                    # Converte a quantidade para número, tratando erros
                    estoque_vilog[cod_prod] = int(float(qtde_cx_str.replace(',', '.')))
        except (IndexError, ValueError, TypeError):
            # Ignora linhas mal formatadas (código não numérico, quantidade vazia, etc.)
            continue

    print(f"Dados de estoque VILOG processados. {len(estoque_vilog)} produtos encontrados.")
    return estoque_vilog