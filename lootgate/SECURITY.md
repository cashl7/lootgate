# Security policy

## Reporting a vulnerability

Please report suspected vulnerabilities privately via GitHub's private
vulnerability reporting on this repository (Security → Report a
vulnerability), once the repository is public. Until then, contact the
maintainer directly. Do not open a public issue for security reports.

## Scope & posture

LootGate is a local, offline, dependency-free CLI/library: it reads JSON
you point it at, validates it, and prints a report. It makes no network
calls, executes no code from its inputs, and writes nothing except stdout.

Known input-hardening measures in place:
- Input size capped at 5 MB and 100,000 items per pack (clean exit 2 beyond).
- Malformed JSON and unsupported rule-pack versions fail closed (exit 2)
  with the offending location named.

Supported versions: only the latest release receives security fixes.
