# controle-nota_fiscal

Sistema web para gestão de notas fiscais: faz a leitura de arquivos XML de notas fiscais brasileiras, calcula a margem de lucro a partir do custo informado e organiza tudo automaticamente em planilhas Excel por cliente.

## Funcionalidades

- Upload de XML de nota fiscal com extração automática de cliente, número, data e valor
- Cálculo de margem de lucro (valor de venda x custo informado)
- Geração e organização de planilhas Excel por cliente
- Painel web para consultar, baixar e excluir notas processadas

## Stack

- **Backend:** Python, FastAPI
- **Dados:** Pandas, SQLite
- **Exportação:** Excel (openpyxl/pandas)

## Como rodar localmente

```bash
git clone https://github.com/EduardoAlkimim/controle-nota_fiscal.git
cd controle-nota_fiscal
pip install -r requirements.txt
python app.py
```

> No Windows, `IniciarSistema.bat` inicia o sistema automaticamente.
