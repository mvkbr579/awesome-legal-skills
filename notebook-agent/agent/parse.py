"""Extracao de especificacoes a partir de titulo/texto de anuncio (heuristica, sem rede)."""
from __future__ import annotations
import re
from datetime import date, timedelta
from typing import Optional

BRL = re.compile(r"R\$\s*([0-9]{1,3}(?:\.[0-9]{3})*(?:,[0-9]{2})?|[0-9]+(?:,[0-9]{2})?)")
MONTHS = {"janeiro": 1, "fevereiro": 2, "março": 3, "marco": 3, "abril": 4, "maio": 5, "junho": 6,
          "julho": 7, "agosto": 8, "setembro": 9, "outubro": 10, "novembro": 11, "dezembro": 12}


def brl(s: str) -> float:
    return float(s.replace(".", "").replace(",", "."))


def parse_prices(text: str):
    """Retorna (preco_pix, preco_lista). Pix = valor com 'pix' colado (antes/depois)."""
    pix, plain = None, []
    for m in BRL.finditer(text):
        v = brl(m.group(1))
        window = text[max(0, m.start() - 25): m.end() + 40].lower()
        # ignora parcelas ("10x de R$ 239,90")
        before = text[max(0, m.start() - 12): m.start()].lower()
        if re.search(r"\d\s*x\s*(de)?\s*$", before):
            continue
        after = text[m.end(): m.end() + 40].lower()
        if "pix" in after[:30] or re.search(r"pix\s*:?\s*$", before):
            pix = v if pix is None else min(pix, v)
        else:
            plain.append(v)
    price_list = min(plain) if plain else None
    return pix, price_list


def parse_cpu(t: str):
    s = t.lower()
    m = re.search(r"\bi([3579])[-\s]?(\d{4,5}[a-z]{0,2})?", s)
    if m:
        return f"Core i{m.group(1)}" + (f"-{m.group(2)}" if m.group(2) else ""), int(m.group(1)), "intel"
    m = re.search(r"core\s*(?:ultra\s*)?([3579])\b", s)
    if m:
        return f"Core {m.group(1)}", int(m.group(1)), "intel"
    m = re.search(r"ryzen\s*([3579])", s)
    if m:
        return f"Ryzen {m.group(1)}", int(m.group(1)), "amd"
    if re.search(r"celeron|pentium|athlon|snapdragon|\bn[0-9]{3}\b|core i3", s):
        return "basico/ARM", 3, "outro"
    return "", None, ""


def parse_mem_storage(t: str):
    """Heuristica: valores <=64 GB => RAM (primeiro encontrado); >=128 GB ou TB => SSD."""
    s = t.lower()
    ram = ssd = None
    for m in re.finditer(r"(\d+)\s?(gb|tb)\b", s):
        n, unit = int(m.group(1)), m.group(2)
        if unit == "tb":
            ssd = max(ssd or 0, n * 1024)
        elif n >= 128:
            ssd = max(ssd or 0, n)
        elif n in (4, 8, 12, 16, 24, 32, 64) and ram is None:
            # evita VRAM de GPU ("rtx 4050 6gb")
            ctx = s[max(0, m.start() - 12): m.start()]
            if "rtx" in ctx or "gtx" in ctx:
                continue
            ram = n
    return ram, ssd


def parse_screen(t: str) -> Optional[float]:
    s = t.lower().replace(",", ".")
    m = re.search(r"(1[0-9](?:\.[0-9])?)\s?(?:\"|”|''|pol\w*|-?inch|in\b)", s) or \
        re.search(r"tela\s*(?:de\s*)?(1[0-9](?:\.[0-9])?)", s)
    if m:
        return float(m.group(1))
    m = re.search(r"(?:thinkbook|thinkpad|latitude|elitebook|inspiron|vivobook|ideapad|aspire)\s*(?:slim\s*)?(?:go\s*)?(1[3-7])\b", s)
    return float(m.group(1)) if m else None


def parse_condition(t: str) -> str:
    s = t.lower()
    if re.search(r"recondicionad|seminov|usado|refurbish|renewed|outlet", s):
        return "recondicionado"
    return "novo" if re.search(r"\bnovo\b|lacrado|nf-?e|nota fiscal", s) else "desconhecido"


def parse_os(t: str) -> str:
    s = t.lower()
    if "linux" in s:
        return "linux"
    if "freedos" in s or "sem sistema" in s or "sem windows" in s:
        return "freedos"
    if "windows" in s or re.search(r"\bw1[01]\b|win ?11", s):
        return "windows"
    return ""


def parse_usbc(t: str) -> Optional[bool]:
    s = t.lower()
    if re.search(r"0x\s*usb-?c|sem\s+usb-?c", s):
        return False
    if re.search(r"usb[-\s]?c|type[-\s]?c|thunderbolt", s):
        return True
    return None


def parse_abnt2(t: str, sku: str = "") -> Optional[bool]:
    s = t.lower()
    if re.search(r"abnt\s?-?2?|portugu[eê]s\s*(do\s*)?brasil|pt-?br|teclado\s*br", s):
        return True
    if re.search(r"qwerty.{0,20}(portugu[eé]s)(?!.*brasil)|\bus\b\s*(layout|keyboard)|teclado\s*(americano|us)|ingl[eê]s|\bpus\b", s):
        return False
    # SKUs Lenovo para o mercado BR terminam em BR/BO (ex.: 83NS0001BR, 83UV000PBO)
    if re.search(r"\b[0-9][0-9a-z]{6,9}(br|bo)\b", s + " " + sku.lower()):
        return True
    return None


def parse_delivery(text: str, today: Optional[date] = None) -> Optional[str]:
    today = today or date.today()
    s = text.lower()
    if re.search(r"chegar[aá]\s+(gr[aá]tis\s+)?hoje|entrega\s+hoje", s):
        return today.isoformat()
    if re.search(r"chegar[aá]\s+(gr[aá]tis\s+)?amanh[aã]", s):
        return (today + timedelta(days=1)).isoformat()
    m = re.search(r"(?:at[eé]|em|dia)?\s*(\d{1,2})\s+de\s+([a-zç]+)", s)
    if m and m.group(2) in MONTHS:
        y = today.year if MONTHS[m.group(2)] >= today.month else today.year + 1
        try:
            return date(y, MONTHS[m.group(2)], int(m.group(1))).isoformat()
        except ValueError:
            return None
    return None
