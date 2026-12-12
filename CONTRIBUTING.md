# Contributing

Thanks for considering a contribution. LootGate is a small, dependency-free
tool; the bar is "keep it small, deterministic, and explained".

## Getting started

```bash
pip install -e .
python -m unittest discover -s tests
lootgate validate examples/vr-abilities.json   # sanity check
```

## Ground rules

- **No new runtime dependencies** without discussion first. The stdlib-only
  footprint is a feature.
- **Tests first** for behaviour changes; rule changes need test vectors
  (input pack + expected verdict) so regressions are visible.
- **Determinism is sacred**: same input ⇒ same output, every machine.
  No wall-clock, no randomness outside seeded duel trials.
- **Explainability**: every new check must produce a sentence a designer
  can act on, not just a code.
- Keep the public API stable within a major version; see CHANGELOG policy.

## Pull requests

1. Branch from `main`, small focused changes.
2. Tests added/updated; `CHANGELOG.md` Unreleased entry.
3. Describe *why* in the PR — balance-model changes especially.

## Rule-pack proposals

Share your `rules.json` plus the packs it validates/rejects, and the
verdicts you expect. Rule proposals that only retune numbers for a
specific game belong in your project; proposals that change semantics
belong here with discussion.

## Licence of contributions

No open-source licence has been selected for this project yet, and no
rights to reuse this code are granted until one is published (see the
Status section of the README). By opening a pull request you agree that
your contribution may be distributed under the licence the maintainer
ultimately selects for the project, and that you have the right to
contribute it. If that is not acceptable, please discuss before
submitting code.
