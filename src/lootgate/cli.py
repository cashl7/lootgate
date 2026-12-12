"""Command-line interface.

  lootgate validate <pack.json> [--rules rules.json] [--format text|json]
  lootgate duel     <ability.json> [--trials N] [--format text|json]
  lootgate explain  <ability.json> [--rules rules.json] [--format text|json]

Exit codes: 0 valid · 1 validation failed · 2 usage/IO/parse error · 3 internal.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .duel import ability_power, simulate_duels, unlock_difficulty
from .model import load_pack
from .rules import RulePack
from .validate import Validator


MAX_INPUT_BYTES = 5_000_000


def _load_items(path: str):
    if path == "-":
        text = sys.stdin.read(MAX_INPUT_BYTES + 1)
        if len(text.encode("utf-8")) > MAX_INPUT_BYTES:
            raise ValueError(f"input exceeds {MAX_INPUT_BYTES} byte limit")
    else:
        p = Path(path)
        if p.stat().st_size > MAX_INPUT_BYTES:
            raise ValueError(f"input exceeds {MAX_INPUT_BYTES} byte limit: {path}")
        text = p.read_text(encoding="utf-8")
    return load_pack(json.loads(text))


def _load_rules(path):
    if path:
        return RulePack.load(path)
    return RulePack.default()


def cmd_validate(args) -> int:
    items = _load_items(args.file)
    rules = _load_rules(args.rules)
    report = Validator(rules).validate_pack(items)
    if args.format == "json":
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(report.render_text())
    return 0 if report.valid else 1


def cmd_duel(args) -> int:
    items = _load_items(args.file)
    if len(items) != 1 or items[0].kind != "ability":
        print("duel expects a single ability item", file=sys.stderr)
        return 2
    rules = _load_rules(args.rules)
    if args.trials:
        rules.duel_baselines = {**rules.duel_baselines, "trials": args.trials}
    item = items[0]
    result = simulate_duels(item, rules)
    cap = rules.winrate_caps.get(item.rarity.lower(), 0.58)
    result = {"ability": item.id, "rarity": item.rarity, **result,
              "winrate_cap": cap, "band_ok": result["winrate"] <= cap}
    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        verdict = "PASS" if result["band_ok"] else "FAIL"
        print(f"[{verdict}] {item.id} ({item.rarity}) winrate "
              f"{result['winrate']:.2f} vs cap {cap:.2f} "
              f"({result['wins']}/{result['trials']} trials, "
              f"atk {result['attacker_dps']} dps vs def {result['defender_dps']} dps)")
    return 0 if result["band_ok"] else 1


def cmd_explain(args) -> int:
    items = _load_items(args.file)
    rules = _load_rules(args.rules)
    lines = []
    for item in items:
        if item.kind != "ability":
            lines.append(f"{item.id} ({item.kind}): use 'validate' for non-ability items")
            continue
        lines.append(f"== {item.id} — {item.name} ({item.rarity}"
                     f"{', sealed' if item.sealed else ''}) ==")
        raw = 0.0
        for e in item.effects:
            from .duel import effect_power
            p = effect_power(e, rules.power_coefficients)
            raw += p
            detail = ""
            if e.type == "damage":
                detail = f"damage={e.damage:g}"
            elif e.type in ("bind", "stun"):
                detail = f"duration={e.duration_s:g}s"
            elif e.type in ("shield", "drain", "reflect", "summon", "transform"):
                detail = f"magnitude={e.magnitude:g}"
            lines.append(f"  {e.type:<10} {e.element:<10} -> {e.target:<8} power {p:5.2f}  {detail}")
        power = ability_power(item, rules)
        env = rules.rarity_envelopes.get(item.rarity.lower(), 10.0)
        lines.append(f"  raw power {raw:.2f}"
                     + (f" x sealed discount {rules.sealed_discount:g} = {power:.2f}"
                        if item.sealed else f" = {power:.2f}")
                     + f"  (envelope {env:g} for {item.rarity})")
        if item.sealed:
            lines.append(f"  unlock difficulty {unlock_difficulty(item, rules):g}"
                         f" (minimum {rules.min_seal_difficulty:g})"
                         f" conditions: {item.unlock_conditions}")
        lines.append(f"  cooldown {item.cooldown_s:g}s  mana {item.mana_cost:g}"
                     f"  counterplay: {item.counterplay or '(none declared)'}")
    print("\n".join(lines))
    return 0


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # ✗/✓ glyphs on Windows consoles
    except (AttributeError, ValueError):
        pass
    parser = argparse.ArgumentParser(
        prog="lootgate",
        description="Design-time validator for generated game content.")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, fn in (("validate", cmd_validate), ("duel", cmd_duel), ("explain", cmd_explain)):
        p = sub.add_parser(name)
        p.add_argument("file", help="content JSON file (or - for stdin)")
        p.add_argument("--rules", help="rule pack JSON (default: shipped default.json)")
        p.add_argument("--format", choices=["text", "json"], default="text")
        if name == "duel":
            p.add_argument("--trials", type=int, default=0)
        p.set_defaults(func=fn)
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        print(f"error: cannot read input: {exc.filename}", file=sys.stderr)
        return 2
    except json.JSONDecodeError as exc:
        print(f"error: invalid JSON: {exc}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
