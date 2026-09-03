# controle-nota_fiscal

Sistema web para gestÃ£o de notas fiscais: faz a leitura de arquivos XML de notas fiscais brasileiras, calcula a margem de lucro a partir do custo informado e organiza tudo automaticamente em planilhas Excel por cliente.

## Funcionalidades

- Upload de XML de nota fiscal com extraÃ§Ã£o automÃ¡tica de cliente, nÃºmero, data e valor
- CÃ¡lculo de margem de lucro (valor de venda x custo informado)
- GeraÃ§Ã£o e organizaÃ§Ã£o de planilhas Excel por cliente
- Painel web para consultar, baixar e excluir notas processadas

## Stack

- **Backend:** Python, FastAPI
- **Dados:** Pandas, SQLite
- **ExportaÃ§Ã£o:** Excel (openpyxl/pandas)

## Como rodar localmente

```bash
git clone https://github.com/EduardoAlkimim/controle-nota-fiscal.git
cd controle-nota_fiscal
pip install -r requirements.txt
python app.py
```

> No Windows, `IniciarSistema.bat` inicia o sistema automaticamente.
