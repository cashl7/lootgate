# Changelog

All notable changes to this project will be documented in this file.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versioning follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Core pack validator: abilities (power envelopes, compatibility,
  sealed-ability economics, unlock difficulty, duel bands), items
  (stat ranges + rarity sum caps), enemies (tier bands), quests
  (prerequisite graph, cycles, reward contradictions).
- CLI: `validate`, `duel`, `explain` with text/JSON output and
  0/1/2 exit codes.
- Versioned JSON rule packs (`rules/default.json` shipped).
- Architecture + terminal demonstration assets generated from real CLI output.

## [0.1.0] — prototype

Initial working prototype: stdlib-only Python package, 20 tests,
three example packs. Not yet published; licence selection pending.
