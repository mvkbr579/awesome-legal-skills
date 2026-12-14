# Prompt de verificação ao vivo (para Claude + navegador / browser-use / Playwright MCP)

Use depois de `python3 -m agent rank ...`, nos 3–5 primeiros itens VERIFY.

> Para cada link abaixo, abra a página do anúncio e responda em tabela, sem inventar nada (use "não encontrado"):
> 1. Título exato, condição (novo / recondicionado + grau), vendedor e se é a loja oficial ou terceiro.
> 2. Preço **no Pix** hoje; parcelado; cupons aplicáveis (teste no carrinho; anote o código e o valor final).
> 3. **Entrega para o CEP 90630-080**: informe o CEP no carrinho e copie a data prevista. Descarte se passar de 26/12/2026.
> 4. Teclado: ABNT2 com "ç"? Procure foto do teclado, "ABNT2" na descrição ou pergunte ao vendedor. Descarte US/Portugal.
> 5. Portas: existe USB-C? (Thunderbolt é bônus.)
> 6. RAM: quantos slots SODIMM, quantos livres; SSD: slots M.2 livres e formato (2230/2280). Confirme no manual de serviço/PSREF.
> 7. Garantia (prazo e quem dá), nota fiscal, política de devolução.
> 8. Reputação: nota do vendedor (ML: reputação verde/MercadoLíder), avaliações recentes citando bateria, teclado, dobradiça.
>
> Marque como **PASS** só se 2–6 estiverem confirmados e o total no Pix ≤ R$ 3.000. Registre `verified: true` no JSON.

Convênio OAB/CAARS: confirmar por telefone/e-mail antes de contar com desconto — (51) 3287-7492 · convenios@caars.org.br · portal convenio-caars.org.br.
