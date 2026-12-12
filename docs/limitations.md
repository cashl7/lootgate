# Limitations

Honest boundaries of the current version (0.1.x prototype):

- **Design-time only.** LootGate validates data before it enters your
  game. It does not execute abilities, simulate your combat, or ship
  engine code. Runtime frameworks (e.g. Epic GAS and ports) are a
  different layer.
- **Duel model is a coarse proxy** (see Architecture). Win-rate bands
  are useful gates, not predictions of real fights.
- **Four built-in kinds** (ability, item, enemy, quest). New kinds need
  code changes upstream; generic checks (ranges, graph) cover the rest.
- **No JSON Schema enforcement at runtime** beyond hand checks —
  `schema/` files describe the formats for editors/tooling; the
  validator itself is the authority.
- **Balance defaults are ours.** Shipped rule-pack numbers come from one
  game's tuning. Expect to retune; `explain` exists for exactly that.
- **No networking, no database, no plugins.** Deliberate: if a feature
  needs infrastructure, it doesn't belong in v0.x.
- **Pre-release status.** APIs and rule formats may change before 1.0;
  `rules_version` and CHANGELOG entries announce breaking changes.
