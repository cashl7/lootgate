"""Rule packs: all balance constants live in JSON, not code.

A rule pack is a JSON document (see rules/default.json). Projects copy
it and tune numbers; the validator code never changes for balance tuning.
rules_version is semver: same-major packs are accepted, higher minor
warns, higher major is refused.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class RulePack:
    rules_version: str = "1.0"
    rarity_envelopes: dict = field(default_factory=lambda: {
        "common": 10.0, "uncommon": 16.0, "rare": 24.0, "epic": 34.0, "legendary": 48.0})
    winrate_caps: dict = field(default_factory=lambda: {
        "common": 0.58, "uncommon": 0.62, "rare": 0.68, "epic": 0.74, "legendary": 0.80})
    sealed_discount: float = 0.7
    min_seal_difficulty: float = 5.0
    unlock_difficulty: dict = field(default_factory=lambda: {
        "discover_ritual": 8.0, "defeat_guardian": 10.0, "required_material": 6.0,
        "reach_skill": 5.0, "defeat_enemy": 4.0})
    high_power_threshold: float = 24.0
    high_power_min_cooldown_s: float = 5.0
    # power = sum over effects of coefficient * relevant magnitude
    power_coefficients: dict = field(default_factory=lambda: {
        "damage": 0.1, "shield": 0.0667, "drain": 0.125, "bind": 0.1667,
        "stun": 0.25, "reflect": 0.0833, "summon": 4.0, "transform": 4.0,
        "projectile": 2.0, "teleport": 3.0, "chain": 3.0, "area": 2.5,
        "trigger": 1.0, "seal": 0.0})
    incompatible_pairs: list = field(default_factory=lambda: [
        ["bind", "teleport"], ["shield", "reflect"], ["summon", "transform"]])
    elements: list = field(default_factory=lambda: [
        "physical", "fire", "ice", "shadow", "lightning",
        "gravity", "water", "earth", "light", "void"])
    # per-kind stat budgets: {stat: [min, max]}, plus optional sum caps.
    # In-code defaults mirror rules/default.json (kept in sync by tests
    # that load the shipped file and compare behaviour).
    stat_ranges: dict = field(default_factory=lambda: {
        "item": {"damage": [0, 60], "defense": [0, 40], "durability": [1, 500]},
        "enemy": {"attack": [0, 200], "defense": [0, 120], "hp": [1, 5000]}})
    stat_sum_caps: dict = field(default_factory=lambda: {
        "item": {"common": 40, "uncommon": 70, "rare": 110, "epic": 160, "legendary": 230}})
    enemy_bands: dict = field(default_factory=lambda: {
        "minion": [0, 80], "brute": [70, 220], "boss": [180, 450]})
    required_fields: dict = field(default_factory=lambda: {
        "ability": ["id", "kind", "name", "effects"],
        "item": ["id", "kind", "name", "stats"],
        "enemy": ["id", "kind", "name", "stats"],
        "quest": ["id", "kind", "name", "level"]})
    duel_baselines: dict = field(default_factory=lambda: {
        "attacker_baseline_dps": 8.0, "defender_dps": 8.0, "hp": 100.0, "trials": 200})

    @staticmethod
    def from_dict(data: dict) -> "RulePack":
        pack = RulePack()
        version = str(data.get("rules_version", "1.0"))
        major = int(version.split(".")[0] or 1)
        if major > 1:
            raise ValueError(
                f"unsupported rules_version {version!r}: validator supports major 1.x")
        for key in ("rarity_envelopes", "winrate_caps", "unlock_difficulty",
                    "power_coefficients", "stat_ranges", "stat_sum_caps",
                    "enemy_bands", "required_fields", "duel_baselines"):
            if key in data:
                setattr(pack, key, data[key])
        for key in ("sealed_discount", "min_seal_difficulty",
                    "high_power_threshold", "high_power_min_cooldown_s"):
            if key in data:
                setattr(pack, key, float(data[key]))
        if "incompatible_pairs" in data:
            pack.incompatible_pairs = [list(x) for x in data["incompatible_pairs"]]
        if "elements" in data:
            pack.elements = [str(x) for x in data["elements"]]
        pack.rules_version = version
        return pack

    @staticmethod
    def load(path) -> "RulePack":
        return RulePack.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))

    @staticmethod
    def default() -> "RulePack":
        # 1) bundled copy inside the installed package
        bundled = Path(__file__).resolve().parent / "default_rules.json"
        if bundled.exists():
            return RulePack.load(bundled)
        # 2) repo checkout layout (src/lootgate -> repo root -> rules/)
        here = Path(__file__).resolve().parent.parent.parent
        candidate = here / "rules" / "default.json"
        if candidate.exists():
            return RulePack.load(candidate)
        # 3) in-code defaults
        return RulePack()
