import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from lootgate import load_pack, Validator, RulePack  # noqa: E402
from lootgate.cli import main as cli_main  # noqa: E402


def pack(*items):
    return load_pack({"items": list(items)})


def ability(**kw):
    # damage 3 on a 5s cooldown: sustained +0.6 dps over baseline,
    # duel winrate ~0.55 -- inside the common band (cap 0.58).
    base = {"id": "a1", "kind": "ability", "name": "Test Ability",
            "rarity": "common", "mana_cost": 5, "cooldown_s": 5,
            "effects": [{"type": "damage", "damage": 3}]}
    base.update(kw)
    return base


class TestAbilities(unittest.TestCase):
    def setUp(self):
        self.v = Validator(RulePack())

    def one(self, *items):
        return self.v.validate_pack(pack(*items))

    def test_valid_ability_passes(self):
        r = self.one(ability())
        self.assertTrue(r.valid, r.render_text())

    def test_sealed_balanced_passes_and_duel_in_band(self):
        r = self.one(ability(
            rarity="legendary", sealed=True,
            unlock_conditions={"discover_ritual": "Rite", "defeat_guardian": "Warden"},
            mana_cost=30, cooldown_s=14, counterplay="interrupt it",
            drawbacks=["drains mana"],
            effects=[{"type": "damage", "element": "shadow", "damage": 18},
                     {"type": "seal"},
                     {"type": "damage", "element": "shadow", "damage": 26},
                     {"type": "drain", "element": "shadow", "magnitude": 16}]))
        self.assertTrue(r.valid, r.render_text())
        self.assertLessEqual(r.items[0].duel["winrate"], 0.80)

    def test_sealed_overpowered_rejected(self):
        r = self.one(ability(
            rarity="legendary", sealed=True,
            unlock_conditions={"discover_ritual": "Rite"},
            mana_cost=999, cooldown_s=60, counterplay="none needed",
            effects=[{"type": "damage", "element": "void", "damage": 5000},
                     {"type": "seal"}]))
        self.assertFalse(r.valid)
        self.assertTrue(any("sealed raw power" in e for e in r.items[0].errors))

    def test_unknown_primitive_and_element_rejected(self):
        r = self.one(ability(effects=[{"type": "execute_python"}]))
        self.assertFalse(r.valid)
        r = self.one(ability(effects=[{"type": "damage", "element": "plasma", "damage": 5}]))
        self.assertFalse(r.valid)

    def test_incompatible_pair_rejected(self):
        r = self.one(ability(effects=[{"type": "bind", "duration_s": 6},
                                      {"type": "teleport"}]))
        self.assertFalse(r.valid)

    def test_negative_parameter_rejected(self):
        r = self.one(ability(effects=[{"type": "damage", "damage": -5}]))
        self.assertFalse(r.valid)

    def test_missing_effects_rejected(self):
        r = self.one(ability(effects=[]))
        self.assertFalse(r.valid)

    def test_sealed_without_marker_warns(self):
        r = self.one(ability(rarity="legendary", sealed=True,
                             unlock_conditions={"discover_ritual": "Rite"},
                             effects=[{"type": "damage", "damage": 20}]))
        self.assertTrue(any("seal" in w for w in r.items[0].warnings))


class TestItemsAndEnemies(unittest.TestCase):
    def setUp(self):
        self.v = Validator(RulePack())

    def one(self, *items):
        return self.v.validate_pack(pack(*items))

    def test_stat_sum_cap(self):
        r = self.one({"id": "i1", "kind": "item", "name": "Big", "rarity": "common",
                      "stats": {"damage": 30, "defense": 30}})
        self.assertFalse(r.valid)

    def test_stat_range(self):
        r = self.one({"id": "i1", "kind": "item", "name": "Big", "rarity": "legendary",
                      "stats": {"damage": 999}})
        self.assertFalse(r.valid)

    def test_missing_stats_field(self):
        r = self.one({"id": "i1", "kind": "item", "name": "Orb", "rarity": "epic"})
        self.assertFalse(r.valid)

    def test_enemy_band(self):
        r = self.one({"id": "e1", "kind": "enemy", "name": "Rat", "rarity": "minion",
                      "stats": {"attack": 4, "defense": 1, "hp": 12}})
        self.assertTrue(r.valid, r.render_text())
        r = self.one({"id": "e2", "kind": "enemy", "name": "Dragon", "rarity": "boss",
                      "stats": {"attack": 400, "defense": 380, "hp": 9000}})
        self.assertFalse(r.valid)


class TestQuests(unittest.TestCase):
    def setUp(self):
        self.v = Validator(RulePack())

    def one(self, *items):
        return self.v.validate_pack(pack(*items))

    def test_chain_ok(self):
        r = self.one(
            {"id": "q1", "kind": "quest", "name": "A", "level": 1, "rewards": ["sword"]},
            {"id": "q2", "kind": "quest", "name": "B", "level": 2,
             "requires": ["q1"], "rewards": ["shield"]})
        self.assertTrue(r.valid, r.render_text())

    def test_cycle_detected(self):
        r = self.one(
            {"id": "qa", "kind": "quest", "name": "A", "level": 1, "requires": ["qb"]},
            {"id": "qb", "kind": "quest", "name": "B", "level": 1, "requires": ["qa"]})
        self.assertFalse(r.valid)

    def test_requires_unknown(self):
        r = self.one({"id": "q1", "kind": "quest", "name": "A", "level": 1,
                      "requires": ["ghost"]})
        self.assertFalse(r.valid)

    def test_duplicate_reward_warns(self):
        r = self.one(
            {"id": "q1", "kind": "quest", "name": "A", "level": 1, "rewards": ["sword"]},
            {"id": "q2", "kind": "quest", "name": "B", "level": 2, "rewards": ["sword"]})
        allw = [w for i in r.items for w in i.warnings]
        self.assertTrue(any("also granted by" in w for w in allw))

    def test_requires_own_reward_rejected(self):
        r = self.one({"id": "q1", "kind": "quest", "name": "A", "level": 1,
                      "requires": ["sword"], "rewards": ["sword"]})
        self.assertFalse(r.valid)


class TestPackAndCli(unittest.TestCase):
    def test_duplicate_ids(self):
        r = Validator(RulePack()).validate_pack(
            pack(ability(id="dup"), ability(id="dup")))
        self.assertFalse(r.valid)
        self.assertTrue(any("duplicate" in e for e in r.pack_errors))

    def test_cli_exit_codes(self,):
        import json, tempfile, os
        with tempfile.TemporaryDirectory() as td:
            good = Path(td) / "good.json"
            good.write_text(json.dumps(ability()), encoding="utf-8")
            bad = Path(td) / "bad.json"
            bad.write_text(json.dumps(ability(
                effects=[{"type": "damage", "damage": 5000}])), encoding="utf-8")
            self.assertEqual(cli_main(["validate", str(good)]), 0)
            self.assertEqual(cli_main(["validate", str(bad)]), 1)
            self.assertEqual(cli_main(["validate", str(Path(td) / "nope.json")]), 2)
            self.assertEqual(cli_main(["duel", str(good)]), 0)

    def test_empty_pack(self):
        r = Validator(RulePack()).validate_pack([])
        self.assertTrue(r.valid)  # empty pack is trivially valid, not an error

    def test_input_limits(self):
        import json, tempfile
        from pathlib import Path as P
        from lootgate.model import load_pack as lp
        with self.assertRaises(ValueError):
            lp({"items": [{"id": f"i{i}", "kind": "item"} for i in range(100_001)]})
        with tempfile.TemporaryDirectory() as td:
            big = P(td) / "big.json"
            big.write_text('{"items": [' + '"x",' * 10 + ']}', encoding="utf-8")
            # pad past the 5MB cap cheaply is wasteful; instead monkeypatch cap
            import lootgate.cli as cli
            orig = cli.MAX_INPUT_BYTES
            cli.MAX_INPUT_BYTES = 10
            try:
                self.assertEqual(cli_main(["validate", str(big)]), 2)
            finally:
                cli.MAX_INPUT_BYTES = orig


if __name__ == "__main__":
    unittest.main()
