from __future__ import annotations
import argparse
import json
import os
import time
from . import criteria, report


def _load_offers(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["offers"] if isinstance(data, dict) else data


def _run(raw, cfg, args):
    offers = [criteria.enrich(r) for r in raw]
    rows = criteria.rank(offers, cfg, getattr(args, "apply_unverified_coupons", False))
    print(report.markdown(rows, cfg, show_rejected=getattr(args, "all", False)))
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(prog="notebook-agent")
    ap.add_argument("--config", default="config.json")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("rank", help="ranqueia ofertas de um JSON (ex.: data/seed_candidates.json)")
    r.add_argument("input")
    r.add_argument("--all", action="store_true", help="mostrar tambem REJECT")
    r.add_argument("--apply-unverified-coupons", action="store_true")

    s = sub.add_parser("search", help="coleta nas lojas (Playwright) e ranqueia")
    s.add_argument("--sites", help="lista separada por virgula")
    s.add_argument("--headed", action="store_true")
    s.add_argument("--all", action="store_true")
    s.add_argument("--apply-unverified-coupons", action="store_true")
    s.add_argument("--save", default="data/raw_latest.json")

    w = sub.add_parser("watch", help="repete a busca e avisa (Telegram) sobre ofertas novas")
    w.add_argument("--every-min", type=int, default=60)
    w.add_argument("--sites")
    w.add_argument("--headed", action="store_true")

    args = ap.parse_args(argv)
    cfg = criteria.load_config(args.config)

    if args.cmd == "rank":
        _run(_load_offers(args.input), cfg, args)
        return
    from . import collectors, notify
    sites = args.sites.split(",") if args.sites else cfg["sites"]
    if args.cmd == "search":
        raw = collectors.collect(sites, cfg["queries"], headed=args.headed)
        os.makedirs(os.path.dirname(args.save) or ".", exist_ok=True)
        with open(args.save, "w", encoding="utf-8") as f:
            json.dump(raw, f, ensure_ascii=False, indent=1)
        _run(raw, cfg, args)
        return
    seen = set()
    while True:
        raw = collectors.collect(sites, cfg["queries"], headed=args.headed)
        rows = criteria.rank([criteria.enrich(x) for x in raw], cfg)
        new = [x for x in rows if x["status"] != "REJECT" and x["offer"].url not in seen]
        for x in new[:5]:
            o = x["offer"]
            seen.add(o.url)
            msg = f"{x['status']} nota {x['score']} R$ {x['price']:,.2f}\n{o.title}\n{o.url}\n" + "; ".join(x["reasons"][:4])
            print(msg)
            notify.telegram(msg)
        time.sleep(args.every_min * 60)


if __name__ == "__main__":
    main()
