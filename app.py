from fastapi import FastAPI, UploadFile, Form
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
import os
import shutil
import pandas as pd

# Importando apenas o necessário agora (sem get_todas_notas)
from database import init_db, insert_nota, delete_nota, get_nota_por_id, get_nota_por_nf, delete_cliente_completo, get_notas_por_cliente
from xml_reader import parse_xml
from excel_export import save_or_update, atualizar_planilha_cliente

app = FastAPI()

init_db()
os.makedirs("uploads", exist_ok=True)
os.makedirs("spreadsheets", exist_ok=True)

CSS = """
<style>
    body { font-family: 'Segoe UI', sans-serif; background: #f4f6f8; color: #333; padding: 20px; }
    .container { max-width: 800px; margin: 0 auto; }
    
    /* CARDS */
    .card { background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin-bottom: 25px; }
    .card-header { border-bottom: 1px solid #eee; padding-bottom: 15px; margin-bottom: 20px; }
    h2 { margin: 0; color: #2c3e50; }
    h3 { margin: 0; color: #555; }

    /* INPUTS & BUTTONS */
    input, button { padding: 12px; border-radius: 6px; border: 1px solid #ccc; width: 100%; box-sizing: border-box; font-size: 15px; }
    button { border: none; font-weight: bold; cursor: pointer; color: white; transition: 0.2s; }
    
    /* CORES ATUALIZADAS */
    .btn-upload { background: #2980b9; } .btn-upload:hover { background: #2471a3; } /* Azul para Upload */
    .btn-green { background: #27ae60; } .btn-green:hover { background: #219150; }   /* Verde para Download */
    .btn-red { background: #c0392b; } .btn-red:hover { background: #a93226; }       /* Vermelho para Apagar */
    .btn-manage { background: #34495e; } .btn-manage:hover { background: #2c3e50; } /* Cinza para menu */

    /* TABELA DE PLANILHAS */
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th { background: #f8f9fa; color: #333; padding: 12px; text-align: left; border-bottom: 2px solid #ddd; }
    td { padding: 15px 12px; border-bottom: 1px solid #eee; vertical-align: middle; }
    tr:hover { background: #f1f1f1; }
    
    /* LAYOUT */
    .row { display: flex; gap: 20px; }
    .col { flex: 1; }
    a { text-decoration: none; }
    .alert-box { background: #fff5f5; border: 1px solid #ffcccc; padding: 20px; border-radius: 8px; }
</style>
"""

@app.get("/")
def home():
    return HTMLResponse(f"""
    {CSS}
    <div class="container">
        <div class="card">
            <div class="card-header"><h2>🚀 Lançador de Notas Fiscais</h2></div>
            <form action="/upload" method="post" enctype="multipart/form-data">
                <div class="row">
                    <div class="col">
                        <label style="font-weight:bold;">1. Arquivo XML</label>
                        <input type="file" name="xml" accept=".xml" required style="margin-top:5px;">
                    </div>
                    <div class="col">
                        <label style="font-weight:bold;">2. Custo (R$)</label>
                        <input type="number" step="0.01" name="custo" placeholder="Ex: 150.00" required style="margin-top:5px;">
                    </div>
                </div>
                <br>
                <button type="submit" class="btn-upload">PROCESSAR NOTA</button>
            </form>
        </div>
        <div class="row">
            <a href="/gerenciar" class="col"><button class="btn-manage">📋 Gerenciar Planilhas</button></a>
        </div>
    </div>
    """)

@app.post("/upload")
async def upload(xml: UploadFile, custo: float = Form(...)):
    temp_path = f"uploads/{xml.filename}"
    with open(temp_path, "wb") as buffer: shutil.copyfileobj(xml.file, buffer)

    try:
        cliente, data_nota, numero_nf, valor_venda = parse_xml(temp_path)
        lucro = valor_venda - custo
        
        insert_nota(cliente, data_nota, numero_nf, valor_venda, custo, lucro)
        df = pd.DataFrame([{"Data da Nota": data_nota, "Cliente": cliente, "Número da NF": numero_nf, "Valor da Venda (vNF)": valor_venda, "Custo Médio (informado)": custo, "Lucro Apurado": lucro}])
        save_or_update(df, cliente)
        
        return HTMLResponse(f"""
        {CSS}
        <div class="container" style="text-align:center; margin-top:50px;">
            <div class="card">
                <h1 style="color:#27ae60; font-size:60px; margin:0;">✅</h1>
                <h2 style="margin:10px 0;">Nota Salva!</h2>
                <p style="font-size:18px;"><strong>{cliente}</strong><br>NF: {numero_nf} | Lucro: R$ {lucro:.2f}</p>
                <br>
                <div class="row">
                    <a href="/" class="col"><button class="btn-upload">Lançar Outra</button></a>
                    <a href="/gerenciar" class="col"><button class="btn-manage">Ir para Gerenciamento</button></a>
                </div>
            </div>
        </div>
        """)
    except Exception as e:
        return HTMLResponse(f"<h2>Erro: {e}</h2>")
    finally:
        if os.path.exists(temp_path): os.remove(temp_path)

@app.get("/gerenciar")
def gerenciar():
    # LISTAR ARQUIVOS (PLANILHAS)
    arquivos = os.listdir("spreadsheets")
    linhas_arquivos = ""
    
    if arquivos:
        for arq in arquivos:
            # arq = "EmpresaX.xlsx"
            linhas_arquivos += f"""
            <tr>
                <td style="font-size:16px;">📂 <strong>{arq}</strong></td>
                <td style="width: 140px;">
                    <a href="/download/{arq}"><button class="btn-green">⬇️ Baixar</button></a>
                </td>
                <td style="width: 140px;">
                    <a href="/apagar_planilha/{arq}" onclick="return confirm('CUIDADO: Isso apaga a planilha inteira e limpa os dados dessa empresa. Confirmar?')">
                        <button class="btn-red">🗑️ Excluir</button>
                    </a>
                </td>
            </tr>
            """
    else:
        linhas_arquivos = "<tr><td colspan='3' style='text-align:center; padding:20px; color:#777;'>Nenhuma planilha criada ainda.</td></tr>"

    return HTMLResponse(f"""
    {CSS}
    <div class="container">
        <div style="display:flex; justify-content:space-between; margin-bottom:20px; align-items:center;">
            <h2 style="color:#34495e;">⚙️ Painel de Controle</h2>
            <a href="/"><button class="btn-manage" style="width:auto; padding: 10px 20px;">⬅ Voltar</button></a>
        </div>

        <div class="card alert-box">
            <h3 style="color:#c0392b; margin-bottom:10px;">🔥 Correção Rápida (Apagar Linha)</h3>
            <p style="margin-top:0;">Viu uma nota errada no Excel? Digite o número dela aqui e eu removo do sistema e atualizo a planilha.</p>
            
            <form action="/apagar_por_numero_form" method="post" style="display:flex; gap:10px; margin-top:15px;">
                <input type="text" name="numero_nf" placeholder="Digite o número da Nota Fiscal..." required>
                <button type="submit" class="btn-red" style="width:200px;">🗑️ Apagar Nota</button>
            </form>
        </div>

        <div class="card">
            <h3 style="margin-bottom:15px;">📂 Suas Planilhas (Por Empresa)</h3>
            <table>
                <thead>
                    <tr>
                        <th>Nome do Arquivo</th>
                        <th colspan="2" style="text-align:center;">Ações</th>
                    </tr>
                </thead>
                <tbody>
                    {linhas_arquivos}
                </tbody>
            </table>
        </div>
    </div>
    """)

# --- ROTAS FUNCIONAIS ---

@app.get("/download/{file_name}")
def download(file_name: str):
    path = f"spreadsheets/{file_name}"
    if os.path.exists(path): return FileResponse(path, filename=file_name)
    return RedirectResponse("/gerenciar")

@app.get("/apagar_planilha/{file_name}")
def apagar_planilha(file_name: str):
    # 1. Apaga o Arquivo
    path = f"spreadsheets/{file_name}"
    if os.path.exists(path): os.remove(path)
    
    # 2. Reseta o Banco para essa empresa
    cliente_nome = file_name.replace(".xlsx", "")
    delete_cliente_completo(cliente_nome)
    
    return RedirectResponse(url="/gerenciar", status_code=303)

@app.post("/apagar_por_numero_form")
async def apagar_por_numero_form(numero_nf: str = Form(...)):
    nota = get_nota_por_nf(numero_nf)
    
    if nota:
        # Nota existe: apaga e recria excel
        delete_nota(nota[0])
        try: atualizar_planilha_cliente(nota[1])
        except: pass
        msg_titulo = "✅ Sucesso"
        msg_texto = f"A Nota Fiscal <b>{numero_nf}</b> foi apagada e a planilha atualizada."
        cor = "#27ae60"
    else:
        # Nota não existe
        msg_titulo = "❌ Não encontrada"
        msg_texto = f"Não encontrei nenhuma nota com o número <b>{numero_nf}</b> no sistema."
        cor = "#c0392b"

    # Tela de feedback simples
    return HTMLResponse(f"""
    {CSS}
    <div class="container" style="text-align:center; margin-top:50px;">
        <div class="card">
            <h1 style="color:{cor}; font-size:50px; margin:0;">ℹ️</h1>
            <h2>{msg_titulo}</h2>
            <p>{msg_texto}</p>
            <br>
            <a href="/gerenciar"><button class="btn-manage">Voltar</button></a>
        </div>
    </div>
    """)