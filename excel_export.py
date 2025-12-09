import pandas as pd
import os
from database import get_notas_por_cliente

# Nomes das colunas para ficar bonito no Excel
COLUNAS = ["Data da Nota", "Cliente", "Número da NF", "Valor da Venda (vNF)", "Custo Médio (informado)", "Lucro Apurado"]

def save_or_update(df_new, cliente_nome):
    """
    Função rápida: Apenas ADICIONA uma nota nova no final do arquivo (Append).
    """
    filename = f"spreadsheets/{cliente_nome}.xlsx"
    
    # Cria coluna auxiliar de Mês para saber a aba
    df_new["_Mes_Aba"] = pd.to_datetime(df_new["Data da Nota"]).dt.strftime("%m-%Y")

    if os.path.exists(filename):
        with pd.ExcelWriter(filename, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
            for mes, df_mes_novo in df_new.groupby("_Mes_Aba"):
                try:
                    df_existente = pd.read_excel(filename, sheet_name=mes)
                    df_final = pd.concat([df_existente, df_mes_novo], ignore_index=True)
                except ValueError:
                    df_final = df_mes_novo

                cols = df_final.drop(columns=["_Mes_Aba"], errors="ignore")
                cols.to_excel(writer, sheet_name=mes, index=False)
    else:
        with pd.ExcelWriter(filename, engine="openpyxl") as writer:
            for mes, df_mes_novo in df_new.groupby("_Mes_Aba"):
                cols = df_mes_novo.drop(columns=["_Mes_Aba"], errors="ignore")
                cols.to_excel(writer, sheet_name=mes, index=False)

def atualizar_planilha_cliente(cliente_nome):
    """
    Função de LIMPEZA: Usada quando apagamos uma linha.
    Ela recria o arquivo Excel do zero apenas com as notas que sobraram no banco.
    """
    filename = f"spreadsheets/{cliente_nome}.xlsx"
    
    # 1. Pega todas as notas desse cliente que AINDA existem no banco
    dados = get_notas_por_cliente(cliente_nome)
    
    # Se não sobrou nada (apagou a última), deleta o arquivo Excel
    if not dados:
        if os.path.exists(filename):
            os.remove(filename)
        return

    # 2. Cria o DataFrame com o que sobrou
    df = pd.DataFrame(dados, columns=COLUNAS)
    
    # 3. Prepara agrupamento por mês
    df["_Mes_Aba"] = pd.to_datetime(df["Data da Nota"]).dt.strftime("%m-%Y")

    # 4. Remove o arquivo velho (que tinha a linha excluída)
    if os.path.exists(filename):
        os.remove(filename)

    # 5. Cria o arquivo novo e limpo
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        for mes, df_mes in df.groupby("_Mes_Aba"):
            cols = df_mes.drop(columns=["_Mes_Aba"], errors="ignore")
            cols.to_excel(writer, sheet_name=mes, index=False)