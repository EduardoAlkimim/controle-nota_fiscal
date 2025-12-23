import pandas as pd
import os
import time
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from database import get_notas_por_cliente

COLUNAS = ["Data da Nota", "Cliente", "Número da NF", "Valor da Venda (vNF)", "Custo Médio (informado)", "Lucro Apurado"]

def formatar_planilha_visual(filename):
    """Aplica o visual bonito e a soma na coluna G"""
    try:
        wb = load_workbook(filename)
        
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            
            # 1. CABEÇALHO (Cinza Escuro Profissional)
            for cell in ws[1]:
                cell.font = Font(bold=True, color="FFFFFF", size=11)
                cell.fill = PatternFill(start_color="34495e", end_color="34495e", fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center')

            # 2. DADOS (Centralizar)
            for row in ws.iter_rows(min_row=2):
                for cell in row:
                    cell.alignment = Alignment(horizontal='center', vertical='center')

            # 3. LARGURA DAS COLUNAS (Ajuste Automático)
            for i, col in enumerate(ws.columns, 1):
                if i > 6: break # Até coluna F
                column_letter = get_column_letter(i)
                max_len = 0
                for cell in col:
                    try:
                        if cell.value and len(str(cell.value)) > max_len:
                            max_len = len(str(cell.value))
                    except: pass
                ws.column_dimensions[column_letter].width = max(15, max_len + 3)

            # 4. TOTAL NA COLUNA G (7)
            last_row = ws.max_row
            ws.column_dimensions['G'].width = 22
            
            # Limpa qualquer coisa velha na coluna G
            for row in range(2, last_row + 5):
                ws.cell(row=row, column=7).value = None
                ws.cell(row=row, column=7).style = 'Normal'

            # Define onde escrever
            row_titulo = last_row + 1
            row_valor = last_row + 2

            # Título
            cell_titulo = ws.cell(row=row_titulo, column=7)
            cell_titulo.value = "TOTAL LUCRO:"
            cell_titulo.font = Font(bold=True, color="7f8c8d", size=10)
            cell_titulo.alignment = Alignment(horizontal='center', vertical='bottom')

            # Valor Soma
            cell_valor = ws.cell(row=row_valor, column=7)
            cell_valor.value = f"=SUM(F2:F{last_row})"
            cell_valor.font = Font(bold=True, color="27ae60", size=14)
            cell_valor.alignment = Alignment(horizontal='center', vertical='top')
            cell_valor.number_format = '"R$ "#,##0.00'

        wb.save(filename)
        return True, "OK"

    except PermissionError:
        return False, "O arquivo Excel está aberto! Feche-o."
    except Exception as e:
        return False, str(e)

def regenerar_arquivo_completo(cliente_nome):
    filename = f"spreadsheets/{cliente_nome}.xlsx"
    dados = get_notas_por_cliente(cliente_nome)
    
    if not dados:
        # Se não tem dados, mas tem arquivo, apaga o arquivo
        if os.path.exists(filename):
            try: os.remove(filename)
            except: pass
        return True, "Sem dados (Arquivo limpo)"

    # Recria DataFrame
    df = pd.DataFrame(dados, columns=COLUNAS)
    df["_Mes_Aba"] = pd.to_datetime(df["Data da Nota"]).dt.strftime("%m-%Y")

    # Tenta apagar o arquivo velho
    if os.path.exists(filename):
        try:
            os.remove(filename)
        except PermissionError:
            return False, "ERRO CRÍTICO: O arquivo está aberto no Excel. Feche e tente de novo."

    # Escreve o novo (Cru)
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        for mes, df_mes in df.groupby("_Mes_Aba"):
            cols = df_mes.drop(columns=["_Mes_Aba"], errors="ignore")
            cols.to_excel(writer, sheet_name=mes, index=False)
            
    # Aplica a formatação visual
    sucesso, msg = formatar_planilha_visual(filename)
    return sucesso, msg

# Wrappers para compatibilidade
def save_or_update(df, client): regenerar_arquivo_completo(client)
def atualizar_planilha_cliente(client): return regenerar_arquivo_completo(client)