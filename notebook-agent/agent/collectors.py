"""Coletores de ofertas. EXPERIMENTAL: nao foram testados contra as lojas reais
(o ambiente de desenvolvimento nao tinha acesso a elas). Use primeiro com --headed,
confira o que foi extraido e ajuste SEARCH_URLS se alguma loja mudar o layout.

Estrategia generica (independe de seletor CSS): em cada pagina de busca, procura links
cujo bloco ancestral contenha 'R$' e devolve titulo/URL/texto do bloco. O parse de specs
e feito depois, em criteria.enrich().
"""
from __future__ import annotations
import re
import time
import urllib.parse

SEARCH_URLS = {
    "mercadolivre": lambda q: "https://lista.mercadolivre.com.br/" + re.sub(r"\s+", "-", q.strip()),
    "amazon": lambda q: "https://www.amazon.com.br/s?k=" + urllib.parse.quote_plus(q),
    "magalu": lambda q: "https://www.magazineluiza.com.br/busca/" + urllib.parse.quote_plus(q) + "/",
    "kabum": lambda q: "https://www.kabum.com.br/busca/" + re.sub(r"\s+", "-", q.strip()),
    "zoom": lambda q: "https://www.zoom.com.br/busca/" + urllib.parse.quote_plus(q),
    "buscape": lambda q: "https://www.buscape.com.br/busca/" + urllib.parse.quote_plus(q),
    "lenovo": lambda q: "https://www.lenovo.com/br/pt/search?text=" + urllib.parse.quote_plus(q),
    "dell": lambda q: "https://www.dell.com/pt-br/search/" + urllib.parse.quote(q),
    # Shopee exige login/captcha e bloqueia automacao: use o modo manual (comando `import`).
}

EXTRACT_JS = r"""
() => {
  const out = [], seen = new Set();
  for (const a of document.querySelectorAll('a[href]')) {
    const href = a.href; if (!href || seen.has(href)) continue;
    let node = a, text = '';
    for (let i = 0; i < 6 && node; i++, node = node.parentElement) {
      const t = (node.innerText || '').trim();
      if (t.includes('R$') && t.length < 900) { text = t; break; }
    }
    const title = (a.innerText || a.getAttribute('title') || a.getAttribute('aria-label') || '').trim();
    if (text && title.length > 20) { seen.add(href); out.push({title: title.split('\n')[0], url: href, text}); }
  }
  return out;
}
"""


def collect(sites, queries, headed=False, delay=2.0, log=print):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:  # pragma: no cover
        raise SystemExit("Instale: pip install playwright && playwright install chromium") from e
    results = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not headed)
        ctx = browser.new_context(locale="pt-BR", viewport={"width": 1366, "height": 900})
        page = ctx.new_page()
        for site in sites:
            if site not in SEARCH_URLS:
                log(f"[skip] {site}: sem coletor (use `import`)")
                continue
            for q in queries:
                url = SEARCH_URLS[site](q)
                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=45000)
                    page.wait_for_timeout(2500)
                    items = page.evaluate(EXTRACT_JS)
                except Exception as e:  # rede/captcha/timeout
                    log(f"[erro] {site} '{q}': {e}")
                    continue
                for it in items:
                    it["store"] = site
                    it["observed"] = time.strftime("%Y-%m-%d %H:%M") + f" via {site}"
                results.extend(items)
                log(f"[ok] {site} '{q}': {len(items)} itens")
                time.sleep(delay)
        browser.close()
    return results
