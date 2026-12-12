"""Content model: a pack is a list of items (JSON objects).

Item kinds in the prototype: ability, item, enemy, quest.
Common fields: id, kind, name, rarity (optional), stats (dict),
requires (list of item ids), rewards (list of item ids).
Ability items additionally carry: effects, sealed, unlock_conditions,
mana_cost, cooldown_s, counterplay, drawbacks.
"""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Effect:
    type: str                      # primitive: damage|drain|bind|seal|...
    element: str = "physical"
    target: str = "target"
    damage: float = 0.0
    magnitude: float = 0.0
    duration_s: float = 0.0

    @staticmethod
    def from_dict(d: dict) -> "Effect":
        return Effect(
            type=d.get("type", ""),
            element=d.get("element", "physical"),
            target=d.get("target", "target"),
            damage=float(d.get("damage", 0) or 0),
            magnitude=float(d.get("magnitude", 0) or 0),
            duration_s=float(d.get("duration_s", 0) or 0),
        )


@dataclass
class Item:
    id: str
    kind: str
    name: str = ""
    rarity: str = "common"
    level: int = 1
    stats: dict = field(default_factory=dict)
    requires: list = field(default_factory=list)    # item ids this needs first
    rewards: list = field(default_factory=list)     # item ids this grants
    effects: list = field(default_factory=list)     # list[Effect] (abilities)
    sealed: bool = False
    unlock_conditions: dict = field(default_factory=dict)
    mana_cost: float = 0.0
    cooldown_s: float = 0.0
    counterplay: str = ""
    drawbacks: list = field(default_factory=list)
    raw: dict = field(default_factory=dict)         # original JSON (forward compat)

    @staticmethod
    def from_dict(d: dict) -> "Item":
        return Item(
            id=str(d.get("id", "")),
            kind=str(d.get("kind", "")),
            name=str(d.get("name", "") or d.get("id", "")),
            rarity=str(d.get("rarity", "common")),
            level=int(d.get("level", 1) or 1),
            stats=dict(d.get("stats", {}) or {}),
            requires=[str(x) for x in (d.get("requires") or [])],
            rewards=[str(x) for x in (d.get("rewards") or [])],
            effects=[Effect.from_dict(e) for e in (d.get("effects") or [])],
            sealed=bool(d.get("sealed", False)),
            unlock_conditions=dict(d.get("unlock_conditions", {}) or {}),
            mana_cost=float(d.get("mana_cost", 0) or 0),
            cooldown_s=float(d.get("cooldown_s", 0) or 0),
            counterplay=str(d.get("counterplay", "")),
            drawbacks=[str(x) for x in (d.get("drawbacks") or [])],
            raw=dict(d),
        )


def load_pack(data) -> list:
    """Accept a single item dict or {"items": [...]} or a bare list."""
    if isinstance(data, list):
        rows = data
    elif isinstance(data, dict) and "items" in data:
        rows = data["items"]
    elif isinstance(data, dict):
        rows = [data]
    else:
        raise ValueError("pack must be an item object, a list, or {'items': [...]}")
    if len(rows) > 100_000:
        raise ValueError(f"pack has {len(rows)} items (limit 100000)")
    return [Item.from_dict(r) for r in rows]
