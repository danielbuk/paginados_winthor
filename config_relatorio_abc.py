# -*- coding: utf-8 -*-
"""
Arquivo de Configuração - Sistema de Relatório ABC
Configurações personalizáveis para o sistema
"""

# Configurações da Empresa
EMPRESA = {
    'nome': 'DICON',
    'sistema': 'WinThor',
    'versao': 'v.36.0.02.005',
    'linha': 'Distribuição e Varejo (Linha WinThor)'
}

# Configurações do Relatório
RELATORIO = {
    'codigo': '123',
    'titulo': 'ABC de Venda e Margem por Produto/Fornecedor',
    'subtitulo': 'Distribuição e Varejo (Linha WinThor)',
    'observacoes_padrao': 'Produtos Ativos',
    'tipo_padrao': 'Por Produto'
}

# Configurações de Filtros Padrão
FILTROS_PADRAO = {
    'data_inicio_padrao': '01/08/2025',
    'data_fim_padrao': '31/08/2025',
    'departamento_padrao': 'Todos',
    'fornecedor_padrao': 'Todos',
    'ordenacao_padrao': 'valor_venda'
}

# Configurações de PDF
PDF_CONFIG = {
    'pagina_tamanho': 'A4',
    'orientacao': 'landscape',
    'margem_superior': 2,  # cm
    'margem_inferior': 1,  # cm
    'margem_esquerda': 1,  # cm
    'margem_direita': 1,   # cm
    'fonte_titulo': 16,
    'fonte_subtitulo': 12,
    'fonte_cabecalho': 10,
    'fonte_dados': 7,
    'fonte_totais': 8
}

# Cores do PDF
CORES_PDF = {
    'titulo': '#1f4e79',      # Azul escuro
    'cabecalho': '#2e5984',   # Azul médio
    'dados': '#000000',       # Preto
    'totais': '#666666',      # Cinza
    'bordas': '#000000',      # Preto
    'fundo_cabecalho': '#2e5984',  # Azul médio
    'fundo_totais': '#d3d3d3'      # Cinza claro
}

# Configurações de Dados
DADOS_CONFIG = {
    'produtos_exemplo': [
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
    ],
    'embalagens_exemplo': ["7X2KG", "5X3KG", "10X1.5KG", "8X2.5KG", "6X4KG"],
    'departamentos_exemplo': [
        "102 - CONGELADOS",
        "101 - REFRIGERADOS", 
        "103 - SECOS"
    ],
    'fornecedores_exemplo': [
        "FORNECEDOR A",
        "FORNECEDOR B",
        "FORNECEDOR C"
    ]
}

# Configurações de Análise ABC
ANALISE_ABC = {
    'classe_a_limite': 80,    # Produtos com até 80% do valor acumulado
    'classe_b_limite': 95,    # Produtos com 80-95% do valor acumulado
    'classe_c_limite': 100    # Produtos com mais de 95% do valor acumulado
}

# Configurações de Interface
INTERFACE_CONFIG = {
    'titulo_pagina': 'Relatório ABC - Venda e Margem por Produto/Fornecedor',
    'icone_pagina': '📊',
    'layout': 'wide',
    'sidebar_expandida': True,
    'porta_padrao': 8501
}

# Configurações de Gráficos
GRAFICOS_CONFIG = {
    'cores_abc': {
        'A': '#FF6B6B',    # Vermelho
        'B': '#4ECDC4',    # Verde-azulado
        'C': '#45B7D1'     # Azul
    },
    'tamanho_graficos': 'use_container_width',
    'angulo_rotacao_x': 45
}

# Configurações de Exportação
EXPORTACAO_CONFIG = {
    'formato_pdf': True,
    'formato_excel': False,  # Futuro
    'formato_csv': False,    # Futuro
    'nome_arquivo_padrao': 'Relatorio_ABC_Venda_Margem',
    'incluir_timestamp': True
}

# Configurações de Banco de Dados (Futuro)
BANCO_CONFIG = {
    'tipo': 'sqlserver',  # sqlserver, oracle, mysql, postgresql
    'servidor': 'localhost',
    'porta': 1433,
    'banco': 'wintor',
    'usuario': 'usuario',
    'senha': 'senha',
    'timeout': 30,
    'driver': 'ODBC Driver 17 for SQL Server'
}

# Configurações de Email (Futuro)
EMAIL_CONFIG = {
    'servidor_smtp': 'smtp.gmail.com',
    'porta_smtp': 587,
    'usuario': 'seu_email@gmail.com',
    'senha': 'sua_senha_app',
    'destinatarios_padrao': ['destinatario@empresa.com'],
    'assunto_padrao': 'Relatório ABC - Venda e Margem'
}

# Configurações de Log
LOG_CONFIG = {
    'nivel': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'arquivo': 'relatorio_abc.log',
    'formato': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'max_tamanho': 10 * 1024 * 1024,  # 10 MB
    'backup_count': 5
}

# Configurações de Performance
PERFORMANCE_CONFIG = {
    'max_produtos_exibicao': 1000,
    'timeout_geracao_pdf': 60,  # segundos
    'cache_dados': True,
    'compressao_pdf': True
}

# Configurações de Segurança
SEGURANCA_CONFIG = {
    'autenticacao_requerida': False,
    'usuarios_permitidos': [],
    'ips_permitidos': [],
    'log_acesso': True
}

# Função para obter configuração
def obter_config(chave, secao='GERAL'):
    """
    Obtém uma configuração específica
    
    Args:
        chave (str): Nome da chave de configuração
        secao (str): Seção da configuração (GERAL, PDF, INTERFACE, etc.)
    
    Returns:
        Valor da configuração ou None se não encontrado
    """
    configs = {
        'EMPRESA': EMPRESA,
        'RELATORIO': RELATORIO,
        'FILTROS_PADRAO': FILTROS_PADRAO,
        'PDF_CONFIG': PDF_CONFIG,
        'CORES_PDF': CORES_PDF,
        'DADOS_CONFIG': DADOS_CONFIG,
        'ANALISE_ABC': ANALISE_ABC,
        'INTERFACE_CONFIG': INTERFACE_CONFIG,
        'GRAFICOS_CONFIG': GRAFICOS_CONFIG,
        'EXPORTACAO_CONFIG': EXPORTACAO_CONFIG,
        'BANCO_CONFIG': BANCO_CONFIG,
        'EMAIL_CONFIG': EMAIL_CONFIG,
        'LOG_CONFIG': LOG_CONFIG,
        'PERFORMANCE_CONFIG': PERFORMANCE_CONFIG,
        'SEGURANCA_CONFIG': SEGURANCA_CONFIG
    }
    
    if secao in configs and chave in configs[secao]:
        return configs[secao][chave]
    
    return None

# Função para validar configurações
def validar_configuracoes():
    """
    Valida se todas as configurações obrigatórias estão definidas
    
    Returns:
        tuple: (bool, list) - (válido, lista de erros)
    """
    erros = []
    
    # Validações básicas
    if not EMPRESA.get('nome'):
        erros.append("Nome da empresa não definido")
    
    if not RELATORIO.get('titulo'):
        erros.append("Título do relatório não definido")
    
    if PDF_CONFIG.get('fonte_titulo', 0) <= 0:
        erros.append("Tamanho da fonte do título deve ser maior que 0")
    
    if ANALISE_ABC.get('classe_a_limite', 0) <= 0:
        erros.append("Limite da classe A deve ser maior que 0")
    
    return len(erros) == 0, erros

# Função para exportar configurações
def exportar_configuracoes(arquivo='config_relatorio_abc.json'):
    """
    Exporta as configurações para um arquivo JSON
    
    Args:
        arquivo (str): Nome do arquivo de saída
    
    Returns:
        bool: True se exportado com sucesso, False caso contrário
    """
    import json
    
    try:
        config_completa = {
            'EMPRESA': EMPRESA,
            'RELATORIO': RELATORIO,
            'FILTROS_PADRAO': FILTROS_PADRAO,
            'PDF_CONFIG': PDF_CONFIG,
            'CORES_PDF': CORES_PDF,
            'DADOS_CONFIG': DADOS_CONFIG,
            'ANALISE_ABC': ANALISE_ABC,
            'INTERFACE_CONFIG': INTERFACE_CONFIG,
            'GRAFICOS_CONFIG': GRAFICOS_CONFIG,
            'EXPORTACAO_CONFIG': EXPORTACAO_CONFIG,
            'BANCO_CONFIG': BANCO_CONFIG,
            'EMAIL_CONFIG': EMAIL_CONFIG,
            'LOG_CONFIG': LOG_CONFIG,
            'PERFORMANCE_CONFIG': PERFORMANCE_CONFIG,
            'SEGURANCA_CONFIG': SEGURANCA_CONFIG
        }
        
        with open(arquivo, 'w', encoding='utf-8') as f:
            json.dump(config_completa, f, indent=4, ensure_ascii=False)
        
        return True
    except Exception as e:
        print(f"Erro ao exportar configurações: {e}")
        return False

if __name__ == "__main__":
    # Valida configurações ao executar o arquivo
    valido, erros = validar_configuracoes()
    
    if valido:
        print("✅ Todas as configurações estão válidas!")
        print(f"📊 Sistema: {EMPRESA['nome']} - {EMPRESA['sistema']}")
        print(f"📋 Relatório: {RELATORIO['titulo']}")
        print(f"🎨 Cores PDF: {len(CORES_PDF)} cores configuradas")
        print(f"📱 Interface: Porta {INTERFACE_CONFIG['porta_padrao']}")
    else:
        print("❌ Configurações com problemas:")
        for erro in erros:
            print(f"   - {erro}")
    
    # Exporta configurações se solicitado
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == '--export':
        if exportar_configuracoes():
            print("📄 Configurações exportadas para config_relatorio_abc.json")
        else:
            print("❌ Erro ao exportar configurações")
