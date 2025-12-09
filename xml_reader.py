import xml.etree.ElementTree as ET
from datetime import datetime

def parse_xml(file_path):
    tree = ET.parse(file_path)
    root = tree.getroot()

    # Remove namespaces para facilitar a leitura das tags
    for elem in root.iter():
        if '}' in elem.tag:
            elem.tag = elem.tag.split('}', 1)[1]

    # Nome do Cliente
    dest = root.find(".//dest")
    cliente = dest.find("xNome").text if dest is not None and dest.find("xNome") is not None else "Consumidor Final"

    # Data da Nota
    ide = root.find(".//ide")
    dh_emi = ide.find("dhEmi").text
    # Converte data para formato simples (AAAA-MM-DD)
    data_formatada = datetime.fromisoformat(dh_emi).strftime("%Y-%m-%d")

    # Número da NF
    numero_nf = ide.find("nNF").text

    # Valor Total
    total = root.find(".//total")
    valor_venda = float(total.find(".//ICMSTot/vNF").text)

    return cliente, data_formatada, numero_nf, valor_venda