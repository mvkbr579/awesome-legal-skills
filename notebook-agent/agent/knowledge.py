"""Conhecimento de familias de notebook (upgrade de RAM/SSD, reputacao).

Cada regra traz a fonte/nivel de confianca. 'confirmado' = achado em fonte tecnica nesta pesquisa;
'geral' = conhecimento geral, CONFIRME no manual de servico antes de comprar.
"""
import re

# (regex no titulo, ram_upgradable, usbc, nota, confianca)
FAMILIES = [
    (r"latitude\s*5420", True, True, "2x SODIMM DDR4 (ate 64GB) e 1 M.2 NVMe (laptopmedia/Kingston); USB-C presente, Thunderbolt nao confirmado", "confirmado"),
    (r"latitude\s*(3440|3450|5430|5440|5400|7[0-9]{3})", True, True, "Linha corporativa com SODIMM; confirme no manual de servico", "geral"),
    (r"thinkbook\s*14.*g6.*irl|thinkbook\s*14\s*g6", True, True, "SODIMM DDR5 removivel (ate 64GB), Thunderbolt 4 (Lenovo PSREF/Kingston BR)", "confirmado"),
    (r"thinkpad\s*(t14|t480|t490|t14s|e14|l14)|thinkpad", True, True, "ThinkPad: SODIMM e M.2 na maioria dos modelos (T14s tem RAM soldada!)", "geral"),
    (r"elitebook\s*8[0-9]0", True, True, "EliteBook 840: 2x SODIMM, M.2 NVMe, USB-C", "geral"),
    (r"inspiron\s*14.*5440|inspiron\s*14\s*5440", True, None, "SODIMM DDR5, 2 slots/32GB; SSD unico M.2 2230 (upgrade limitado)", "confirmado"),
    (r"vivobook", False, None, "RAM soldada em varios Vivobook (confirme o SKU)", "geral"),
    (r"positivo\s*vision\s*i15(?!m)", False, None, "1 slot de RAM ocupado; troca de modulo, nao expansao; USB-C divergente entre fontes", "confirmado"),
    (r"ideapad\s*slim\s*3", None, None, "Slots de RAM nao confirmados na pesquisa; verificar PSREF do SKU", "pendente"),
    (r"v14\s*g5", None, None, "PSREF cita SO-DIMM DDR5; numero de slots nao confirmado", "pendente"),
    (r"aspire\s*(5|go)", None, None, "Guias dizem expansivel ate 32GB no Aspire 5; Go nao confirmado", "pendente"),
]

# reputacao/durabilidade (0-10): linhas corporativas > consumo > entrada
BRAND_TIERS = [
    (r"thinkpad|latitude|elitebook|thinkbook|probook|precision", 10),
    (r"ideapad|v14|v15|inspiron|aspire|vivobook|galaxy book|vaio|hp\s*(14|15)|swift", 6),
    (r"positivo|multilaser|philco|gutta", 3),
]


def family_info(title: str):
    s = title.lower()
    for rx, ram_up, usbc, note, conf in FAMILIES:
        if re.search(rx, s):
            return {"ram_upgradable": ram_up, "usbc": usbc, "note": note, "confidence": conf}
    return None


def brand_score(title: str) -> int:
    s = title.lower()
    for rx, sc in BRAND_TIERS:
        if re.search(rx, s):
            return sc
    return 4
