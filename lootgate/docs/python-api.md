# Python API

```python
import json
from lootgate import load_pack, Validator, RulePack

items = load_pack(json.load(open("content/pack.json")))
rules = RulePack.load("rules/default.json")   # or RulePack.default()
report = Validator(rules).validate_pack(items)

print(report.valid)            # bool
print(report.render_text())    # human-readable findings
data = report.to_dict()        # JSON-serialisable
```

## Objects

- `load_pack(data)` — accepts a dict (single item), a list, or
  `{"items": [...]}`; returns `list[Item]`. Raises `ValueError` on
  malformed shapes or packs over 100,000 items.
- `Item` / `Effect` — dataclasses mirroring the JSON fields (see
  `schema/pack.schema.json`). Unknown fields are preserved on
  `Item.raw` and ignored by checks.
- `RulePack.from_dict(d)` / `RulePack.load(path)` / `RulePack.default()`
  — refuses unsupported `rules_version` majors with `ValueError`.
- `Validator(rules).validate_pack(items) -> Report` — checks a whole
  pack (including quest-graph and duplicate-id pack errors).
- `simulate_duels(item, rules)` / `ability_power(item, rules)` —
  duel evidence without full validation.

Reports are deterministic: same pack + same rule pack ⇒ byte-identical
output (used by the test suite as golden checks).
