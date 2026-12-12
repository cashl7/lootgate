"""lootgate — design-time validation for generated game content.

Validate ability/item/enemy/quest JSON packs against tunable rule
packs before the content enters your game: power budgets, stat ranges,
compatibility, sealed-ability economics, duel win-rate bands and quest
graph consistency. Deterministic, dependency-free, explains itself.
"""
from .model import Effect, Item, load_pack
from .rules import RulePack
from .validate import Validator, Report
from .duel import simulate_duels, ability_power

__all__ = ["Effect", "Item", "load_pack", "RulePack", "Validator",
           "Report", "simulate_duels", "ability_power"]
__version__ = "0.1.0"
