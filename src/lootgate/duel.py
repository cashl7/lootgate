"""Deterministic duel simulation (design-time balance evidence).

Model: sustained DPS = baseline weapon DPS + ability damage per
activation / cooldown. Win probability maps the DPS ratio through a
logistic with a skill-variance scale (duels are not pure DPS races:
dodging, defence and execution variance soften raw ratios).
Seeded per trial -> identical results on every machine and run.
"""
from __future__ import annotations

import hashlib
import json
import math

from .model import Item
from .rules import RulePack


def effect_power(effect, coefficients: dict) -> float:
    coef = coefficients.get(effect.type)
    if coef is None:
        return 0.0
    if effect.type == "damage":
        return effect.damage * coef
    if effect.type == "bind":
        return effect.duration_s * coef
    if effect.type == "stun":
        return effect.duration_s * coef
    if effect.type == "summon":
        return max(effect.magnitude, 1.0) * coef
    if effect.type == "transform":
        return coef + effect.magnitude * 0.1
    if effect.type in ("shield", "drain", "reflect"):
        return effect.magnitude * coef
    return coef


def ability_power(item: Item, rules: RulePack) -> float:
    raw = sum(effect_power(e, rules.power_coefficients) for e in item.effects)
    return raw * rules.sealed_discount if item.sealed else raw


def unlock_difficulty(item: Item, rules: RulePack) -> float:
    return sum(rules.unlock_difficulty.get(c, 3.0) for c in item.unlock_conditions)


def simulate_duels(item: Item, rules: RulePack) -> dict:
    base = rules.duel_baselines
    per_activation = sum(e.damage for e in item.effects if e.type == "damage")
    if any(e.type == "chain" for e in item.effects):
        per_activation *= 1.15
    if per_activation <= 0:
        per_activation = 2.0
    atk_dps = float(base.get("attacker_baseline_dps", 8.0)) + \
        per_activation / max(item.cooldown_s, 1.0)
    bind_s = sum(e.duration_s for e in item.effects if e.type in ("bind", "stun"))
    eff_def = float(base.get("defender_dps", 8.0)) * max(0.5, 1.0 - bind_s / 30.0)
    ratio = atk_dps / max(eff_def, 0.01)
    p_win = 1.0 / (1.0 + math.exp(-math.log(max(ratio, 1e-6)) / 0.35))
    trials = int(base.get("trials", 200))
    hp = float(base.get("hp", 100.0))
    wins = 0
    seed_srcbase = json.dumps(item.raw, sort_keys=True, default=str)
    for t in range(trials):
        h = hashlib.sha256(f"{seed_srcbase}:{t}:{hp}".encode()).hexdigest()[:6]
        if (int(h, 16) % 1000) / 1000.0 < p_win:
            wins += 1
    return {"trials": trials, "wins": wins,
            "winrate": round(wins / trials, 4) if trials else 0.0,
            "attacker_dps": round(atk_dps, 2), "defender_dps": round(eff_def, 2)}
