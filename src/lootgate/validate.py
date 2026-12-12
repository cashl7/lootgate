"""Pack validation engine.

Checks a content pack (any mix of ability/item/enemy/quest items)
against a RulePack and returns a structured Report:
  - schema-ish checks (required fields, known kinds)
  - numeric ranges + stat-sum budgets (items)
  - enemy difficulty bands (attack+defense power vs tier band)
  - ability rules (primitive compat, rarity envelopes, sealed economics,
    unlock difficulty, high-power cooldown/counterplay) + duel bands
  - quest graph (requires exist, no cycles, reward duplication,
    reward-before-prerequisite contradictions)
  - duplicate ids across the pack
Errors block (exit 1); warnings advise. Every finding is a sentence a
designer can act on -- no bare codes.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .duel import ability_power, simulate_duels, unlock_difficulty
from .model import Item
from .rules import RulePack


@dataclass
class Finding:
    item_id: str
    severity: str            # error | warning
    message: str

    def to_dict(self):
        return {"item": self.item_id, "severity": self.severity,
                "message": self.message}


@dataclass
class ItemReport:
    item_id: str
    kind: str
    valid: bool
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    power: float = None
    duel: dict = None

    def to_dict(self):
        return {"id": self.item_id, "kind": self.kind, "valid": self.valid,
                "errors": self.errors, "warnings": self.warnings,
                "power": self.power, "duel": self.duel}


@dataclass
class Report:
    items: list = field(default_factory=list)     # list[ItemReport]
    pack_errors: list = field(default_factory=list)

    @property
    def valid(self) -> bool:
        return not self.pack_errors and all(i.valid for i in self.items)

    def to_dict(self) -> dict:
        return {"valid": self.valid,
                "pack_errors": self.pack_errors,
                "items": [i.to_dict() for i in self.items]}

    def render_text(self) -> str:
        lines = []
        for item in self.items:
            tag = "PASS" if item.valid else "FAIL"
            extra = ""
            if item.power is not None:
                extra = f"  power={item.power:.1f}"
                if item.duel:
                    extra += f"  duel winrate={item.duel['winrate']:.2f} ({item.duel['wins']}/{item.duel['trials']})"
            lines.append(f"[{tag}] {item.kind}:{item.item_id}{extra}")
            for e in item.errors:
                lines.append(f"    ✗ {e}")
            for w in item.warnings:
                lines.append(f"    ! {w}")
        for e in self.pack_errors:
            lines.append(f"[FAIL] pack: {e}")
        ok = sum(1 for i in self.items if i.valid)
        lines.append(f"{'VALID' if self.valid else 'INVALID'}  "
                     f"{ok}/{len(self.items)} items pass"
                     + (f", {len(self.pack_errors)} pack errors" if self.pack_errors else ""))
        return "\n".join(lines)


class Validator:
    def __init__(self, rules: RulePack = None):
        self.rules = rules or RulePack.default()

    def validate_pack(self, items: list) -> Report:
        report = Report()
        by_id = {}
        for item in items:
            if not item.id:
                report.pack_errors.append("item with empty id")
                continue
            if item.id in by_id:
                report.pack_errors.append(f"duplicate id: {item.id}")
            by_id[item.id] = item
        reports = {}
        for item in items:
            rep = self._validate_item(item, by_id, items)
            report.items.append(rep)
            reports.setdefault(item.id, rep)
        self._quest_graph_checks(items, by_id, reports)
        return report

    # ------------------------------------------------------------- item
    def _validate_item(self, item: Item, by_id: dict, pack: list) -> ItemReport:
        r = self.rules
        rep = ItemReport(item_id=item.id or "?", kind=item.kind or "?",
                         valid=True)
        errors, warnings = rep.errors, rep.warnings

        needed = r.required_fields.get(item.kind, ["id", "kind", "name"])
        for f in needed:
            if f == "id" and not item.id:
                errors.append("missing required field: id")
            elif f == "name" and not item.name:
                errors.append("missing required field: name")
            elif f == "effects" and item.kind == "ability" and not item.effects:
                errors.append("ability has no effects")
            elif f == "stats" and item.kind in ("item", "enemy") and not item.stats:
                errors.append(f"{item.kind} has no stats")
            elif f == "level" and item.kind == "quest" and not item.raw.get("level"):
                errors.append("quest has no level")

        for req in item.requires:
            if req not in by_id:
                errors.append(f"requires unknown item: {req}")
            if req == item.id:
                errors.append("item requires itself")

        # numeric ranges + sums
        ranges = r.stat_ranges.get(item.kind, {})
        for stat, value in item.stats.items():
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                errors.append(f"stat {stat} is not numeric: {value!r}")
                continue
            if stat in ranges:
                lo, hi = ranges[stat]
                if value < lo or value > hi:
                    errors.append(f"stat {stat}={value} outside [{lo}, {hi}]")
        caps = r.stat_sum_caps.get(item.kind, {})
        cap = caps.get(item.rarity)
        if cap is not None and item.stats:
            total = sum(v for v in item.stats.values()
                        if isinstance(v, (int, float)) and not isinstance(v, bool))
            if total > cap:
                errors.append(
                    f"stat sum {total} exceeds {item.rarity} cap {cap} for {item.kind}")

        if item.kind == "enemy":
            self._check_enemy(item, rep)
        if item.kind == "ability":
            self._check_ability(item, rep)
        if item.kind == "quest":
            if item.level < 1:
                errors.append(f"quest level {item.level} must be >= 1")
        rep.valid = not errors
        return rep

    def _check_enemy(self, item: Item, rep: ItemReport):
        band = self.rules.enemy_bands.get(item.rarity)
        attack = item.stats.get("attack", 0)
        defense = item.stats.get("defense", 0)
        power = attack + defense
        rep.power = float(power)
        if band is not None:
            lo, hi = band
            if power < lo or power > hi:
                rep.errors.append(
                    f"enemy power {power} outside {item.rarity} band [{lo}, {hi}]")
        if item.stats.get("hp", 0) and attack and item.stats["hp"] / max(attack, 1) > 60:
            rep.warnings.append("hp/attack ratio > 60: spongy encounter risk")

    def _check_ability(self, item: Item, rep: ItemReport):
        r = self.rules
        rarity = item.rarity.lower()
        if rarity not in r.rarity_envelopes:
            rep.errors.append(f"unknown rarity '{item.rarity}'")
            rarity = "common"
        for e in item.effects:
            if e.type not in r.power_coefficients:
                rep.errors.append(f"unknown primitive '{e.type}' (not in rule pack)")
            if e.element not in r.elements:
                rep.errors.append(f"unknown element '{e.element}'")
            if e.damage < 0 or e.magnitude < 0 or e.duration_s < 0:
                rep.errors.append(f"negative parameter in effect {e.type}")
        by_target = {}
        for e in item.effects:
            by_target.setdefault(e.target, set()).add(e.type)
        for target, types in by_target.items():
            for pair in r.incompatible_pairs:
                if pair[0] in types and pair[1] in types:
                    rep.errors.append(
                        f"incompatible primitives {'+'.join(pair)} both target '{target}'")
        if item.effects:
            power = ability_power(item, r)
            rep.power = round(power, 2)
            envelope = r.rarity_envelopes[rarity]
            if power > envelope:
                rep.errors.append(
                    f"counted power {power:.1f} exceeds {rarity} envelope {envelope:g}"
                    + (" (sealed discount applied)" if item.sealed else ""))
            if item.mana_cost < max(1.0, power * 0.8):
                rep.warnings.append(
                    f"mana_cost {item.mana_cost:g} is cheap for power {power:.1f}")
            if power >= r.high_power_threshold:
                if item.cooldown_s < r.high_power_min_cooldown_s:
                    rep.errors.append(
                        f"power {power:.1f} requires cooldown >= {r.high_power_min_cooldown_s:g}s"
                        f" (has {item.cooldown_s:g})")
                if not item.counterplay:
                    rep.errors.append(f"power {power:.1f} requires declared counterplay")
                if not item.drawbacks:
                    rep.warnings.append("high-power ability has no declared drawbacks")
            duel = simulate_duels(item, r)
            rep.duel = duel
            cap = r.winrate_caps.get(rarity, 0.58)
            if duel["winrate"] > cap:
                rep.errors.append(
                    f"duel winrate {duel['winrate']:.2f} exceeds {rarity} band cap {cap:.2f}")
            diff = unlock_difficulty(item, r)
            if item.sealed:
                if not any(e.type == "seal" for e in item.effects):
                    rep.warnings.append(
                        "sealed ability has no 'seal' marker effect: effects before "
                        "a seal marker execute while locked")
                if not item.unlock_conditions:
                    rep.errors.append("sealed ability declares no unlock conditions")
                elif diff < r.min_seal_difficulty:
                    rep.errors.append(
                        f"seal too weak: unlock difficulty {diff:g} < {r.min_seal_difficulty:g}")
                raw = sum(e2 for e2 in [power / r.sealed_discount]) if item.sealed else power
                cap_raw = envelope / r.sealed_discount
                if raw > cap_raw:
                    rep.errors.append(
                        f"sealed raw power {raw:.1f} exceeds what sealing can "
                        f"legitimise for {rarity} (cap {cap_raw:.1f})")
        rep.valid = not rep.errors

    # ------------------------------------------------------------- quests
    def _quest_graph_checks(self, items: list, by_id: dict, reports: dict):
        """Graph-level quest checks mutate the quest's own ItemReport."""
        quests = [i for i in items if i.kind == "quest"]
        if not quests:
            return
        graph = {q.id: [r for r in q.requires if r in by_id] for q in quests}
        visited = set()

        def dfs(node, path):
            if node in path:
                rep = reports.get(node)
                if rep is not None:
                    rep.errors.append(
                        "prerequisite cycle: " + " -> ".join(path + [node]))
                    rep.valid = False
                return
            if node in visited:
                return
            visited.add(node)
            path.append(node)
            for nxt in graph.get(node, []):
                if nxt in graph:
                    dfs(nxt, path)
            path.pop()

        for q in quests:
            dfs(q.id, [])
        seen_rewards = {}
        for q in quests:
            rep = reports.get(q.id)
            if rep is None:
                continue
            for reward in q.rewards:
                if reward in seen_rewards and seen_rewards[reward] != q.id:
                    rep.warnings.append(
                        f"reward '{reward}' also granted by {seen_rewards[reward]}")
                seen_rewards[reward] = q.id
            for req in q.requires:
                if req in q.rewards:
                    rep.errors.append(
                        f"quest requires '{req}' but also grants it as a reward")
                    rep.valid = False
