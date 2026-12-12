<p align="center">
  <img src="assets/logo.svg" width="84" alt="LootGate logo">
</p>

<h1 align="center">LootGate</h1>

<p align="center">
  <strong>Stop broken generated RPG content from reaching your game.</strong><br>
  LootGate validates procedurally generated RPG content before it enters your game —
  catching balance violations, incompatible abilities, invalid items and
  contradictory quests, with plain-language reasons.
</p>

<p align="center">
  <img src="assets/demo.svg" width="760" alt="Terminal demonstration: LootGate rejecting an overpowered sealed ability">
</p>

Procedural generators and AI pipelines create RPG content faster than anyone
can playtest it. The result is familiar: a sword with ten times the intended
budget, a quest that requires the item it grants, a boss two tiers too strong.
LootGate is the gate in front of your game — deterministic, dependency-free,
CI-friendly. It does not run your game; it tells you whether the content is
_fit to ship_, and why not when it isn't.

Built for roguelike and procedural-RPG developers first; the formats and
rules are engine- and genre-neutral JSON, so other generated content
(abilities, items, enemies, quests in any system) validates the same way.

## Why this exists

Combat simulators (Monte Carlo win-rate tools) answer "is this fight fair?"
LootGate answers the earlier question: **"is this content pack internally
legal?"** — power budgets per rarity, stat ranges and caps, primitive
compatibility, quest prerequisite graphs, enemy difficulty bands, and sealed
abilities whose hidden power still has to obey the rules. Design-time gate,
engine-agnostic JSON, explanations a designer can act on.

## Quickstart

```bash
pip install .   # from this checkout (not yet published to PyPI)
lootgate validate examples/vr-abilities.json    # exit 1: one ability is broken on purpose
lootgate validate examples/roguelike-items.json
lootgate validate examples/quests-enemies.json
lootgate duel examples/ember-bolt.json
lootgate explain examples/ember-bolt.json       # why it passes, line by line
```

Exit codes: `0` valid · `1` validation failed · `2` usage/parse error.
`--format json` anywhere for machine-readable output.

## Tune the rules, don't fork the code

Every constant — rarity envelopes, win-rate caps, sealed discount, stat
budgets, enemy bands — lives in one JSON rule pack (`rules/default.json`).
Copy it, edit numbers, pass `--rules yours.json`. See
[docs/rule-packs.md](docs/rule-packs.md).

## CI in ten seconds

```yaml
- run: pip install .
- run: lootgate validate content/pack.json
```

Broken content fails the build with the reason in the log. More snippets:
[docs/ci-integration.md](docs/ci-integration.md).

## How it works

<p align="center">
  <img src="assets/architecture.svg" width="720" alt="Architecture: pack JSON and rule pack feed the deterministic validator, which emits a text or JSON report and an exit code">
</p>

A pack is JSON: abilities, items, enemies, quests. The validator checks
budgets, ranges, compatibility, sealed-ability economics, duel bands and
the prerequisite graph — deterministically, offline, in milliseconds.
Your engine then consumes the validated JSON however it likes
(Unity, Unreal, Godot, custom). Details: [docs/architecture.md](docs/architecture.md),
[docs/validation-rules.md](docs/validation-rules.md).

## Status

Pre-release prototype (v0.1.0). Python ≥3.10, standard library only.
Licence selection is pending the maintainer's decision — **this project is
not yet published or approved for redistribution.** APIs and rule formats
may change before 1.0; changes will be logged in [CHANGELOG.md](CHANGELOG.md).

## Documentation

- [Getting started](docs/getting-started.md) · [Rule packs](docs/rule-packs.md)
- [Validation rules](docs/validation-rules.md) · [CLI reference](docs/cli-reference.md)
- [Python API](docs/python-api.md) · [CI integration](docs/ci-integration.md)
- [Architecture](docs/architecture.md) · [Limitations](docs/limitations.md) · [Troubleshooting](docs/troubleshooting.md)

## Contributing

Issues and pull requests welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Rule-pack proposals and new content kinds are especially useful.
Security reports: see [SECURITY.md](SECURITY.md).
