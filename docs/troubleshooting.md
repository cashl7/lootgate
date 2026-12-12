# Troubleshooting

**`contentgate: command not found` after install**
The console script lives in your Python Scripts directory. Reopen the
terminal after `pip install`, or run `python -m lootgate ...` which
always works. On Windows, ensure the Scripts folder is on PATH.

**Exit code 2 with a JSON error**
The input isn't valid JSON, exceeds 5 MB / 100k items, or the rule pack
has an unsupported `rules_version` major. The message names the file/key.

**Everything fails with "unknown element/primitive"**
Your content uses vocabulary outside the rule pack. Add it to
`elements` / `power_coefficients` in your rule pack (see
[Rule packs](rule-packs.md)) — or check for typos first; it's usually a typo.

**My pack passed even though it *feels* broken**
LootGate checks legality and balance envelopes, not feel. Tighten your
rule pack (envelopes, caps, bands) — or pair it with playtesting/Monte
Carlo simulation for outcome questions. See [Limitations](limitations.md).

**Duel win-rate looks wrong**
Check the assumptions in [Architecture](architecture.md#the-duel-model-assumptions-stated-plainly):
sustained-DPS logistic vs baseline gear. Tune `duel_baselines` and caps
to your game's actual baseline gear power.

**Windows console shows `?` instead of ✗/✓**
The CLI forces UTF-8 output; if your terminal still mangles glyphs, use
`--format json` (pure ASCII) in scripts and CI.
