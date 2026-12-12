# CLI reference

```
contentgate validate <pack.json> [--rules FILE] [--format text|json]
contentgate duel     <ability.json> [--rules FILE] [--trials N] [--format text|json]
contentgate explain  <ability.json> [--rules FILE]
```

Input: a single item, a JSON list, or `{"items": [...]}`. `-` reads stdin.
Limits: input ≤ 5 MB, ≤ 100,000 items (clean exit 2 beyond that).

Exit codes: `0` valid · `1` validation failed · `2` usage/IO/parse error.

## validate

Checks the whole pack. Text output groups findings by item with a
summary line. JSON output:

```json
{
  "valid": false,
  "pack_errors": [],
  "items": [
    {"id": "ember-bolt", "kind": "ability", "valid": true,
     "errors": [], "warnings": [], "power": 3.0,
     "duel": {"trials": 200, "wins": 122, "winrate": 0.61,
              "attacker_dps": 9.25, "defender_dps": 8.0}}
  ]
}
```

## duel

Single ability only. Reports win-rate vs the rarity cap from your rule
pack. `--trials` overrides the rule-pack trial count. Exit 1 when the
band is exceeded — the duel is evidence you can gate on, not a verdict
by itself (see [Architecture](architecture.md) for the model + assumptions).

## explain

Per-effect power breakdown, sealed-discount arithmetic, unlock
difficulty itemisation, cooldown/mana/counterplay state. No pass/fail —
use it when a failure surprises you.
