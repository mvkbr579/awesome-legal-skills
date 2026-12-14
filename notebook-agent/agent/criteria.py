from __future__ import annotations
import json
from datetime import date
from typing import List, Optional
from .models import Offer
from . import parse, knowledge


def enrich(raw: dict, today: Optional[date] = None) -> Offer:
    """Transforma um dict bruto (title/url/store/text/precos) em Offer com specs inferidas."""
    title = raw.get("title", "")
    text = " ".join(filter(None, [title, raw.get("text", "")]))
    pix, plain = parse.parse_prices(raw.get("text", "") or "")
    pix = raw.get("price_pix", pix)
    plain = raw.get("price_list", plain)
    cpu, tier, vendor = parse.parse_cpu(text)
    ram, ssd = parse.parse_mem_storage(text)
    o = Offer(
        title=title, url=raw.get("url", ""), store=raw.get("store", ""),
        price_pix=pix, price_list=plain,
        condition=raw.get("condition") or parse.parse_condition(text),
        cpu=cpu, cpu_tier=tier, cpu_vendor=vendor,
        ram_gb=raw.get("ram_gb", ram), ssd_gb=raw.get("ssd_gb", ssd),
        screen_in=raw.get("screen_in", parse.parse_screen(text)),
        os=parse.parse_os(text),
        usbc=raw.get("usbc", parse.parse_usbc(text)),
        keyboard_abnt2=raw.get("keyboard_abnt2", parse.parse_abnt2(text, raw.get("sku", ""))),
        delivery_by=raw.get("delivery_by") or parse.parse_delivery(raw.get("text", "") or "", today),
        raw_text=raw.get("text", ""), notes=list(raw.get("notes", [])),
        verified=bool(raw.get("verified", False)), observed=raw.get("observed", ""),
        ram_upgradable=raw.get("ram_upgradable"),
    )
    fam = knowledge.family_info(title)
    if fam:
        if o.ram_upgradable is None:
            o.ram_upgradable = fam["ram_upgradable"]
        if o.usbc is None:
            o.usbc = fam["usbc"]
        o.notes.append(f"[{fam['confidence']}] {fam['note']}")
    return o


def effective_price(o: Offer, cfg: dict, apply_unverified: bool = False) -> Optional[float]:
    base = o.price_pix if o.price_pix is not None else o.price_list
    if base is None:
        return None
    price = base
    for d in cfg.get("coupons", []) + cfg.get("oab_discounts", []):
        if d.get("store", "*") not in ("*", o.store.lower()):
            continue
        if not (d.get("verified") or apply_unverified):
            continue
        v = float(d.get("value", 0))
        if v <= 0:
            continue
        price = price * (1 - v / 100) if d.get("type") == "percent" else price - v
    return round(price, 2)


def evaluate(o: Offer, cfg: dict, apply_unverified: bool = False):
    """Retorna (status, reasons, score). status: PASS | VERIFY | REJECT."""
    rej, ver = [], []
    price = effective_price(o, cfg, apply_unverified)
    budget = cfg["budget_pix_brl"]
    if price is None:
        ver.append("preco nao exibido no trecho coletado: abrir o anuncio")
    elif price > budget:
        rej.append(f"preco R$ {price:,.2f} acima do teto R$ {budget:,.2f}")
    if o.price_pix is None and price is not None:
        ver.append("preco no Pix nao confirmado (usando preco a vista/lista)")

    if o.cpu_tier is None:
        ver.append("processador nao identificado")
    elif o.cpu_vendor == "outro" or o.cpu_tier < 5:
        rej.append(f"processador abaixo de i5 ({o.cpu})")
    elif o.cpu_vendor == "amd" and not cfg.get("allow_amd_equivalent", True):
        rej.append("AMD nao aceito pela config")
    elif o.cpu_vendor == "amd":
        ver.append("AMD Ryzen tratado como equivalente a i5+")

    if o.ram_gb is None:
        ver.append("RAM nao identificada")
    elif o.ram_gb < cfg["min_ram_gb"]:
        rej.append(f"RAM {o.ram_gb}GB < {cfg['min_ram_gb']}GB")
    if o.ssd_gb is None:
        ver.append("SSD nao identificado")
    elif o.ssd_gb < cfg["min_ssd_gb"]:
        rej.append(f"SSD {o.ssd_gb}GB < {cfg['min_ssd_gb']}GB")
    if o.screen_in is None:
        ver.append("tela nao identificada")
    elif o.screen_in < cfg["min_screen_in"]:
        rej.append(f"tela {o.screen_in}\" < {cfg['min_screen_in']}\"")

    if cfg.get("require_abnt2"):
        if o.keyboard_abnt2 is False:
            rej.append("teclado sem ABNT2 (US/Portugal)")
        elif o.keyboard_abnt2 is None:
            ver.append("confirmar ABNT2 com 'ç' (foto do teclado/ficha)")
    if cfg.get("require_usbc"):
        if o.usbc is False:
            rej.append("sem USB-C")
        elif o.usbc is None:
            ver.append("confirmar USB-C")
    if cfg.get("require_upgradable"):
        if o.ram_upgradable is False:
            rej.append("RAM soldada/sem expansao")
        elif o.ram_upgradable is None:
            ver.append("confirmar slot de RAM livre/SSD M.2")
    if o.condition == "recondicionado":
        if not cfg.get("allow_refurbished", True):
            rej.append("recondicionado nao aceito")
        else:
            ver.append("recondicionado: conferir grau, garantia e nota fiscal")

    deadline = cfg.get("deadline")
    if o.delivery_by:
        if o.delivery_by > deadline:
            rej.append(f"entrega {o.delivery_by} depois de {deadline}")
    else:
        ver.append(f"simular CEP {cfg['cep']} no carrinho (prazo ate {deadline})")
    if not o.verified:
        ver.append("preco/estoque nao verificados ao vivo")

    status = "REJECT" if rej else ("VERIFY" if ver else "PASS")
    return status, rej + ver, score(o, price, cfg)


def score(o: Offer, price: Optional[float], cfg: dict) -> int:
    s = 0.0
    if price:
        s += max(0.0, 1 - price / cfg["budget_pix_brl"]) * 25
    s += {True: 20, None: 5, False: 0}[o.ram_upgradable]
    s += {True: 10, None: 3, False: 0}[o.usbc]
    s += {True: 15, None: 4, False: 0}[o.keyboard_abnt2]
    s += knowledge.brand_score(o.title)
    s += {"novo": 10, "desconhecido": 5, "recondicionado": 4}.get(o.condition, 5)
    if o.delivery_by and o.delivery_by <= cfg["deadline"]:
        s += 10
    elif not o.delivery_by:
        s += 3
    if o.cpu_tier and o.cpu_tier >= 7:
        s += 3
    return round(s)


def rank(offers: List[Offer], cfg: dict, apply_unverified: bool = False):
    rows = []
    for o in offers:
        st, why, sc = evaluate(o, cfg, apply_unverified)
        rows.append({"offer": o, "status": st, "reasons": why, "score": sc,
                     "price": effective_price(o, cfg, apply_unverified)})
    order = {"PASS": 0, "VERIFY": 1, "REJECT": 2}
    rows.sort(key=lambda r: (order[r["status"]], -r["score"], r["price"] or 1e9))
    return rows


def load_config(path="config.json") -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)
