"""CLI: `python -m price_tracker <command> [opts]`."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import sources
from .analysis import analyze
from .config import load_config
from .costs import compare_destinations
from .fx import live_rates
from .models import PriceRow
from .seed_data import seed_rows
from .sources.base import FetchError
from .storage import append_rows, default_log_path, read_all

log = logging.getLogger("price_tracker")


def _rows_from_log(path: Path) -> list[PriceRow]:
    """Reconstruct PriceRow objects from the CSV log (best-effort)."""
    out = []
    for d in read_all(path):
        try:
            out.append(PriceRow(
                date=__import__("datetime").date.fromisoformat(d["date"]),
                market=d["market"], channel=d["channel"], variety=d["variety"],
                price_low=float(d["price_low"]), price_high=float(d["price_high"]),
                price_unit=d["price_unit"], currency=d["currency"],
                source=d["source"], url=d["url"], grade=d.get("grade") or "UNGRADED",
                city=d.get("city") or None, origin=d.get("origin") or None,
                size_count=int(d["size_count"]) if d.get("size_count") else None,
                pack=d.get("pack") or None, notes=d.get("notes") or None,
            ))
        except (ValueError, KeyError) as e:
            log.warning("skip malformed log row: %s", e)
    return out


def _maybe_live_fx(cfg, use_live: bool):
    if use_live:
        live = live_rates()
        if live:
            cfg.fx = live
    return cfg


def cmd_list(_args):
    print(f"{'NAME':<18} {'CADENCE':<10} DESCRIPTION")
    for name, cls in sorted(sources.REGISTRY.items()):
        s = cls()
        print(f"{name:<18} {s.cadence:<10} {s.description}")
    return 0


def cmd_fetch(args):
    targets = list(sources.REGISTRY) if args.all else ([args.source] if args.source else [])
    if not targets:
        print("error: pass --source <name> or --all", file=sys.stderr)
        return 2
    log_path = Path(args.log) if args.log else default_log_path()
    total, failures = 0, []
    for name in targets:
        try:
            rows = sources.get(name).fetch()
            log.info("%s: fetched %d rows", name, len(rows))
            if args.dry_run:
                for r in rows[:5]:
                    print(f"DRY {name}: {r.to_csv_row()}")
                if len(rows) > 5:
                    print(f"DRY {name}: ... and {len(rows)-5} more")
                continue
            written = append_rows(log_path, rows)
            total += written
            print(f"{name}: appended {written} rows (fetched {len(rows)})")
        except FetchError as e:
            log.warning("%s failed: %s", name, e)
            failures.append((name, str(e)))
        except Exception as e:  # noqa: BLE001
            log.exception("%s crashed", name)
            failures.append((name, repr(e)))
    if not args.dry_run:
        print(f"\nTotal new rows: {total}  ->  {log_path}")
    if failures:
        print("\nFailures:")
        for n, m in failures:
            print(f"  - {n}: {m}")
        return 1
    return 0


def cmd_seed(args):
    log_path = Path(args.log) if args.log else default_log_path()
    n = append_rows(log_path, seed_rows())
    print(f"Seeded {n} ILLUSTRATIVE rows -> {log_path}")
    print("These are NOT live prices; replace with real fetches before acting.")
    return 0


def cmd_show(args):
    log_path = Path(args.log) if args.log else default_log_path()
    rows = read_all(log_path)
    if not rows:
        print(f"(no rows in {log_path}); try `seed` or `fetch`")
        return 0
    if args.tail:
        rows = rows[-args.tail:]
    for r in rows:
        print(f"{r['date']} | {r['market']:>2} {r.get('city',''):>3} | "
              f"{r['channel']:>11} | {r.get('origin',''):>3} | "
              f"{r['variety']:<6} {r['grade']:<8} sz={r.get('size_count',''):>3} | "
              f"{r['price_low']}-{r['price_high']} {r['currency']} {r['price_unit']} | {r['source']}")
    print(f"\n{len(rows)} rows shown.")
    return 0


def cmd_analyze(args):
    cfg = _maybe_live_fx(load_config(args.config), args.live_fx)
    # If explicit prices given, decide directly (no log needed).
    if args.au_wholesale is not None and args.sg_wholesale is not None:
        dec = compare_destinations(args.au_wholesale, args.sg_wholesale, cfg)
        print("=== Destination decision (manual prices) ===")
        print(f"  FX: {cfg.fx.note}")
        print(dec.render())
        return 0
    log_path = Path(args.log) if args.log else default_log_path()
    rows = _rows_from_log(log_path)
    if not rows:
        print(f"(no rows in {log_path}); run `seed` for a worked example, or `fetch`.")
        return 0
    res = analyze(rows, cfg)
    print("=== Avocado destination & timing analysis ===")
    print(f"  FX: {cfg.fx.note}")
    print(res.render())
    return 0


def cmd_config(args):
    cfg = _maybe_live_fx(load_config(args.config), args.live_fx)
    print(cfg.to_json())
    return 0


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    p = argparse.ArgumentParser("price_tracker")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="List available sources").set_defaults(func=cmd_list)

    pf = sub.add_parser("fetch", help="Fetch from one or all sources")
    pf.add_argument("--source"); pf.add_argument("--all", action="store_true")
    pf.add_argument("--dry-run", action="store_true"); pf.add_argument("--log")
    pf.set_defaults(func=cmd_fetch)

    ps = sub.add_parser("seed", help="Write the ILLUSTRATIVE seed dataset to the log")
    ps.add_argument("--log"); ps.set_defaults(func=cmd_seed)

    psh = sub.add_parser("show", help="Show rows from the price log")
    psh.add_argument("--tail", type=int, default=20); psh.add_argument("--log")
    psh.set_defaults(func=cmd_show)

    pa = sub.add_parser("analyze", help="Compute destination + timing decision")
    pa.add_argument("--log"); pa.add_argument("--config", help="JSON cost/FX overrides")
    pa.add_argument("--live-fx", action="store_true", help="Use live ECB FX (Frankfurter)")
    pa.add_argument("--au-wholesale", type=float, help="Manual AU wholesale AUD/kg")
    pa.add_argument("--sg-wholesale", type=float, help="Manual SG wholesale SGD/kg")
    pa.set_defaults(func=cmd_analyze)

    pc = sub.add_parser("config", help="Print effective config (FX + costs)")
    pc.add_argument("--config"); pc.add_argument("--live-fx", action="store_true")
    pc.set_defaults(func=cmd_config)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
