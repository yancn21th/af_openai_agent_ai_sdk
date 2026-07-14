# Domain Docs

How the engineering skills should consume this repo's domain documentation when exploring the codebase.

## Before exploring, read these

- `CONTEXT.md` at the repo root
- `docs/adr/` for ADRs that touch the area being changed

If any of these files do not exist, proceed silently.

## File structure

This repo uses a single-context layout:

```text
/
|- CONTEXT.md
|- docs/
|  \- adr/
```

## Use the glossary's vocabulary

When naming domain concepts in specs, tickets, tests, or implementation notes, use the terms defined in `CONTEXT.md`.

## Flag ADR conflicts

If a proposed change contradicts an ADR, surface that contradiction explicitly instead of silently overriding it.
