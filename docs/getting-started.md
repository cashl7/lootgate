# Getting started

## Install

Requires Python 3.10 or newer. No third-party dependencies.

```bash
pip install .                 # from this checkout (recommended while pre-release)
pip install -e .              # editable/development install
```

## Your first check (60 seconds)

```bash
contentgate validate examples/vr-abilities.json
```

You should see one ability pass, one fail with three reasons, and one
pass — and exit code 1, because the pack *contains* a broken ability on
purpose. That exit code is the point: wire it into CI and broken content
fails the build with an explanation, not a shrug.

Try the others:

```bash
contentgate validate examples/roguelike-items.json   # stat budgets
contentgate validate examples/quests-enemies.json    # graph + bands
contentgate duel examples/ember-bolt.json            # duel evidence
contentgate explain examples/ember-bolt.json         # why it passes
```

## Next steps

- [Writing rule packs](rule-packs.md) — tune every number to your game
- [Validation rules](validation-rules.md) — exactly what is checked
- [CLI reference](cli-reference.md) — flags, formats, exit codes
- [CI integration](ci-integration.md) — GitHub Actions / GitLab snippets
