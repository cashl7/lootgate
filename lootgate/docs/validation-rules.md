# Validation rules

What is checked, why, and how to fix it. Severity: **error** = pack is
invalid (exit 1); **warning** = legal but suspicious.

## All items

- **Missing required fields** (per-kind list in the rule pack) — error.
  Fix: add the field; `explain`/`validate` names it.
- **Duplicate ids** — pack error. Ids are how items reference each other.
- **Requires pointing nowhere** — error. Every `requires` entry must be
  an id present in the pack.
- **Self-requirement** — error.

## Abilities

- **Unknown primitive / element**, negative parameters — error. The
  recognised vocabulary lives in the rule pack.
- **Incompatible primitive pairs on one target** (default: bind+teleport,
  shield+reflect, summon+transform) — error. Separate targets or drop one.
- **Power envelope** — counted power must fit your rarity's envelope.
  Sealed abilities count at `sealed_discount` × raw power.
- **Sealed economics** — a sealed ability needs real unlock conditions
  (total difficulty ≥ `min_seal_difficulty`), and even discounted its
  raw power is capped: locking must never launder unlimited damage.
  A seal with no `seal` marker effect warns (effects before the marker
  execute while locked).
- **High power** (≥ threshold): cooldown ≥ minimum and declared
  counterplay are errors if missing; missing drawbacks warn.
- **Duel band** — deterministic simulation vs baseline gear; win-rate
  above your rarity cap is an error. Cheap abilities that merely beat
  baseline gear ~55% are fine; 100% is not.

## Items

- **Stat ranges** per stat (rule pack) and **rarity stat-sum caps** —
  errors. A legendary sword with common-level stats is legal; the
  reverse is not.

## Enemies

- Stat ranges as above, plus attack+defense power inside the tier band
  (`minion`/`brute`/`boss` by default). HP/attack ratio > 60 warns
  (sponge risk).

## Quests

- **Prerequisite cycles** — error with the cycle path printed.
- **Requires-own-reward** — error (you cannot need the thing you grant).
- **Duplicate rewards across quests** — warning.
- `level` must be ≥ 1.

## What is *not* checked (yet)

Playability of levels, actual combat outcomes in your engine, economy
simulation over time, narrative quality. LootGate checks *legality and
balance envelopes of the data* — simulation teams (Monte Carlo combat,
economy sims) answer the follow-up questions. See [Limitations](limitations.md).
