# Rule packs

Every balance constant lives in one JSON file — the *rule pack* — so you
tune your game without touching code. Copy `rules/default.json`, edit
numbers, pass `--rules your-rules.json`.

## Fields

| Field | Meaning |
|---|---|
| `rules_version` | Semver of the pack format + defaults. Validator accepts same-major, refuses higher major. |
| `rarity_envelopes` | Max counted power per rarity (ability items). |
| `winrate_caps` | Max duel win-rate per rarity vs baseline gear. |
| `sealed_discount` | Sealed abilities count at this fraction of raw power (0.7). Never 0. |
| `min_seal_difficulty` | Minimum unlock difficulty for a seal to count as real (5.0). |
| `unlock_difficulty` | Score per unlock condition kind; unknown kinds score 3. |
| `high_power_threshold` | At/above this power, cooldown + counterplay become mandatory. |
| `high_power_min_cooldown_s` | Minimum cooldown at/above the threshold. |
| `power_coefficients` | Power weight per primitive (per damage point / per second / flat). |
| `incompatible_pairs` | Primitive pairs that may not target the same thing. |
| `elements` | Recognised element names. |
| `stat_ranges` | Per-kind, per-stat [min, max] ranges. |
| `stat_sum_caps` | Per-kind, per-rarity maximum stat totals. |
| `enemy_bands` | Per-tier (attack+defense) power bands for enemies. |
| `required_fields` | Fields each kind must present. |
| `duel_baselines` | Duel model constants: baseline DPS both sides, HP, trial count. |

## Tuning guidance

- Start from the shipped defaults; change **one knob at a time** and
  re-run your pack — the validator is deterministic, so diffs are exact.
- If everything fails, your envelopes are probably tighter than your
  game's actual power scale: scale `rarity_envelopes` and
  `power_coefficients` together rather than forcing content down.
- `explain` shows the arithmetic per ability; use it before tuning blind.

## Versioning your pack

Keep `rules_version` at the major you target. When you change numbers,
note it in your own changelog — verdict changes on previously-valid
content are expected when you tune, and that's fine in your project;
the *validator's* shipped defaults only change on major releases (see
CONTRIBUTING.md).
