# Architecture

```
pack.json ──► load_pack() ──► Validator(rules) ──► Report ──► text/JSON + exit code
                                  ▲
                          RulePack (JSON)
modules: model · rules · duel · validate · cli   (stdlib only)
```

## Principles

- **Data in, verdict out.** No engine runtime, no services, no state
  between runs. The same pack + rule pack always yields the same report.
- **Rules are data.** Balance constants live in rule-pack JSON; code
  changes only when the *kind* of check changes.
- **Explainability over scores.** Every finding is a sentence naming the
  item, the rule, and the offending value. No aggregate "balance score".

## The duel model (assumptions, stated plainly)

Design-time evidence, not a combat simulation:
sustained DPS = baseline weapon DPS + ability damage ÷ cooldown;
win probability maps the DPS ratio through a logistic curve
(skill-variance scale 0.35); bind/stun reduce defender DPS.
Trials are seeded by content hash. The model answers "does this
ability's output sit inside the band we chose for its rarity against
baseline opposition?" — it does not model dodging, positioning, or
your actual combat code. If those matter, yours is the right simulator
and LootGate is the gate in front of it.
