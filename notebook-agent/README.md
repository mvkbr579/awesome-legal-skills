# notebook-agent — caçador de notebooks até R$ 3.000 no Pix

Agente que coleta ofertas (Mercado Livre, Amazon, Magalu, KaBuM, Zoom/Buscapé, Lenovo, Dell), extrai as
especificações e **ranqueia contra os requisitos**: i5+ (ou Ryzen 5+), 16 GB, 512 GB SSD, tela ≥ 14", teclado
ABNT2 com "ç", USB-C, RAM/SSD expansíveis, entrega em Porto Alegre (CEP 90630-080) até 26/12/2026, preço ≤ R$ 3.000
no Pix (com cupons/descontos configuráveis).

## Status honesto
- **Testado (12 testes, sem rede):** parser de specs, filtros, pontuação, cupons, prazo.
- **NÃO testado:** `search` e `watch` (coletor Playwright). O ambiente onde foi escrito não alcançava as lojas.
  Rode primeiro com `--headed`, confira o que foi extraído e ajuste `agent/collectors.py` se algum layout mudou.
- Shopee exige login/captcha: use o modo manual (cole os dados em um JSON e rode `rank`).
- Nenhum item sai como **PASS** sem `verified: true`. O agente propõe; a confirmação final (CEP no carrinho,
  foto do teclado, estoque, preço no Pix) é feita na página viva — veja `AGENT_PROMPT.md`.

## Uso
```bash
cd notebook-agent
python3 -m unittest discover -s tests          # testes
python3 -m agent rank data/seed_candidates.json --all   # ranqueia os achados de 14/12/2026

pip install playwright && playwright install chromium   # só para search/watch
python3 -m agent search --sites mercadolivre,amazon,kabum --headed
TELEGRAM_BOT_TOKEN=... TELEGRAM_CHAT_ID=... python3 -m agent watch --every-min 60
```
Edite `config.json` para teto, prazo, consultas, **cupons** e **desconto OAB/CAARS**. Cupom só entra no preço se
`"verified": true` (ou com `--apply-unverified-coupons`, para simulação).

## Projetos do GitHub em que se baseia (pesquisa de 14/12/2026)
| Projeto | Papel |
|---|---|
| [browser-use/browser-use](https://github.com/browser-use/browser-use) (MIT) | agente de navegador para a verificação ao vivo (CEP, teclado, estoque) |
| [microsoft/playwright-mcp](https://github.com/microsoft/playwright-mcp) | navegador via MCP para o Claude |
| [dgtlmoon/changedetection.io](https://github.com/dgtlmoon/changedetection.io) (Apache-2.0, MCP) | alternativa pronta para vigiar páginas e alertar queda de preço |
| [firecrawl/firecrawl-mcp-server](https://github.com/firecrawl/firecrawl-mcp-server) · [unclecode/crawl4ai](https://github.com/unclecode/crawl4ai) | extração de páginas (opcional, no lugar do coletor Playwright) |
| [Cybrarist/Discount-Bandit](https://github.com/Cybrarist/Discount-Bandit) | tracker self-hosted com lojas customizadas |
| [BrenoFariasdaSilva/E-Commerces-WebScraper](https://github.com/BrenoFariasdaSilva/E-Commerces-WebScraper) | referência de scrapers de Amazon/ML/Shopee |
| [DaizeDong/shopping-aggregator](https://github.com/DaizeDong/shopping-aggregator) | skill de comparação de total de checkout |

## Estrutura
`agent/parse.py` (extração) · `agent/knowledge.py` (famílias com RAM/SSD expansíveis, reputação) ·
`agent/criteria.py` (filtros, cupons, nota) · `agent/collectors.py` (Playwright) · `agent/report.py` · `agent/cli.py`
