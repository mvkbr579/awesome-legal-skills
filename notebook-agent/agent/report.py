from datetime import datetime


def _brl(v):
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def markdown(rows, cfg, show_rejected=False) -> str:
    out = [f"# Notebooks até {_brl(cfg['budget_pix_brl'])} no Pix — CEP {cfg['cep']}, entrega até {cfg['deadline']}",
           f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. PASS = atende tudo e foi verificado; "
           "VERIFY = candidato com itens a confirmar; REJECT = falha em requisito._", ""]
    for status in ("PASS", "VERIFY") + (("REJECT",) if show_rejected else ()):
        sel = [r for r in rows if r["status"] == status]
        if not sel:
            continue
        out += [f"## {status} ({len(sel)})", "",
                "| # | Nota | Modelo | Loja | Preço (Pix) | Cond. | Pendências / motivos | Link |",
                "|---|---|---|---|---|---|---|---|"]
        for i, r in enumerate(sel, 1):
            o = r["offer"]
            p = _brl(r["price"]) if r["price"] else "—"
            why = "; ".join(r["reasons"])[:400]
            out.append(f"| {i} | {r['score']} | {o.title[:70]} | {o.store} | {p} | {o.condition} | {why} | {o.url} |")
        out.append("")
    return "\n".join(out)
