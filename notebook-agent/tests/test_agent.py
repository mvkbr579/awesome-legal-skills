import json
import os
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from agent import criteria, parse  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(__file__))
CFG = criteria.load_config(os.path.join(ROOT, "config.json"))


class ParseTests(unittest.TestCase):
    def test_prices_ignore_installments(self):
        pix, lst = parse.parse_prices("R$ 2.399 em 10x R$ 239,90 sem juros")
        self.assertIsNone(pix)
        self.assertEqual(lst, 2399.0)

    def test_pix_price(self):
        pix, _ = parse.parse_prices("De R$ 3.499 por R$ 2.833 no Pix 19% OFF")
        self.assertEqual(pix, 2833.0)

    def test_specs(self):
        t = "Notebook Lenovo IdeaPad Slim 3i i5-13420H 16GB DDR5 512GB SSD 15.3\" Win11 83NS0001BR"
        self.assertEqual(parse.parse_cpu(t)[1:], (5, "intel"))
        self.assertEqual(parse.parse_mem_storage(t), (16, 512))
        self.assertEqual(parse.parse_screen(t), 15.3)
        self.assertTrue(parse.parse_abnt2(t))

    def test_gpu_vram_not_ram(self):
        self.assertEqual(parse.parse_mem_storage("i5 RTX 4050 6GB 16GB 512GB"), (16, 512))

    def test_us_keyboard_flag(self):
        self.assertFalse(parse.parse_abnt2("Inspiron 14 I5440-5463BLK-PUS"))

    def test_delivery(self):
        d = parse.parse_delivery("Chegará grátis até 22 de dezembro", date(2026, 12, 14))
        self.assertEqual(d, "2026-12-22")


class RankTests(unittest.TestCase):
    def test_budget_and_deadline_rejects(self):
        o = criteria.enrich({"title": "Notebook i5 16GB 512GB 14\" USB-C", "price_pix": 3500.0,
                             "delivery_by": "2027-01-05", "keyboard_abnt2": True, "ram_upgradable": True})
        st, why, _ = criteria.evaluate(o, CFG)
        self.assertEqual(st, "REJECT")
        self.assertTrue(any("teto" in w for w in why))
        self.assertTrue(any("entrega" in w for w in why))

    def test_soldered_ram_rejected(self):
        o = criteria.enrich({"title": "ASUS Vivobook 15 i5-1334U 16GB 512GB 15.6\" USB-C", "price_pix": 2900.0})
        self.assertEqual(criteria.evaluate(o, CFG)[0], "REJECT")

    def test_unverified_never_pass(self):
        o = criteria.enrich({"title": "Dell Latitude 5420 i5 16GB 512GB 14\" USB-C ABNT2", "price_pix": 2500.0,
                             "delivery_by": "2026-12-20", "keyboard_abnt2": True})
        self.assertEqual(criteria.evaluate(o, CFG)[0], "VERIFY")  # verified=False

    def test_full_pass_when_verified(self):
        o = criteria.enrich({"title": "Dell Latitude 5420 i5 16GB 512GB 14\" USB-C", "price_pix": 2500.0,
                             "delivery_by": "2026-12-20", "keyboard_abnt2": True, "verified": True})
        self.assertEqual(criteria.evaluate(o, CFG)[0], "PASS")

    def test_seed_ranks_latitude_first(self):
        with open(os.path.join(ROOT, "data", "seed_candidates.json"), encoding="utf-8") as f:
            offers = [criteria.enrich(r) for r in json.load(f)["offers"]]
        rows = criteria.rank(offers, CFG)
        top = [r for r in rows if r["status"] != "REJECT"][0]["offer"].title.lower()
        self.assertIn("latitude", top)
        # Positivo (RAM sem expansao) e ThinkBook (acima do teto) nao podem passar
        for r in rows:
            if "positivo" in r["offer"].title.lower() or "thinkbook" in r["offer"].title.lower():
                self.assertEqual(r["status"], "REJECT")

    def test_coupon_only_when_verified(self):
        cfg = dict(CFG, coupons=[{"store": "*", "type": "percent", "value": 10, "verified": False}], oab_discounts=[])
        o = criteria.enrich({"title": "x i5 16GB 512GB", "price_pix": 3100.0, "store": "kabum"})
        self.assertEqual(criteria.effective_price(o, cfg), 3100.0)
        self.assertEqual(criteria.effective_price(o, cfg, apply_unverified=True), 2790.0)


if __name__ == "__main__":
    unittest.main()
