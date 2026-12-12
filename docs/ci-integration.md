# CI integration

LootGate is built for pipelines: deterministic output, meaningful exit
codes, no network, no credentials.

## GitHub Actions

```yaml
name: content
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install .   # this checkout (package not yet on PyPI)
      - run: lootgate validate content/pack.json --rules rules/default.json
```

Broken content fails the job with the validator's explanation in the log.
Pin the tool version (`pip install lootgate==0.1.0`) once published.

## GitLab CI

```yaml
validate-content:
  image: python:3.12-slim
  script:
    - pip install .   # this checkout (package not yet on PyPI)
    - lootgate validate content/pack.json --format json > report.json
  artifacts:
    reports:
      junit: report.json
```

(JUnit conversion is not built in — the JSON report contains everything
a converter needs; a native `--format junit` is a possible future addition.)

## Pre-commit

```yaml
repos:
  - repo: local
    hooks:
      - id: lootgate
        name: lootgate
        entry: lootgate validate
        language: system
        files: \.json$
```

## Editor import hooks (Unity / Unreal / Godot)

Design-time only: run the CLI from your editor's import pipeline or a
build-preprocess step and block import of packs that fail. The validated
JSON is then consumed by your engine's normal loaders — LootGate never
needs to run inside the game. Editor-native integrations are not shipped;
the CLI contract (files in, verdict + exit code out) is the integration surface.
