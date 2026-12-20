# Soft SDD — documentation stays with the code

A lightweight repository setup that tells coding agents to keep documentation
accurate whenever they change implementation. It does **not** introduce a
specification-first workflow, mandatory design documents, or a CI gate.

## What to install in a target repository

Copy these templates into the target repository and customize the placeholders:

| Template | Destination | Purpose |
|---|---|---|
| [AGENTS.md.template](AGENTS.md.template) | `AGENTS.md` | Always-loaded agent contract and documentation update rule |
| [docs/README.md.template](docs/README.md.template) | `docs/README.md` | Documentation index and minimal project map |
| [docs/architecture.md.template](docs/architecture.md.template) | `docs/architecture.md` | Optional architecture guide for repositories that need one |

Do not overwrite existing files blindly. Merge the rules into an existing
`AGENTS.md`, preserve project-specific instructions, and adapt the docs index
to link to existing authoritative material.

## Setup

1. Inspect the repository's existing README, documentation, generated API
   references, specifications, and architecture notes.
2. Add or merge the `Soft documentation sync` rules from
   [AGENTS.md.template](AGENTS.md.template) into the root `AGENTS.md`.
3. Create `docs/README.md` from its template. Replace every placeholder and
   link to existing documentation instead of copying it.
4. Add `docs/architecture.md` only when the project has meaningful components,
   boundaries, or data flows not adequately explained elsewhere.
5. Verify every relative documentation link and command against the repository.

## The contract

For every implementation change, the agent checks whether documentation would
become incomplete or misleading. If behavior, public interfaces, configuration,
architecture, operational procedures, dependencies, or development workflows
change, update the affected documentation in the same change.

A behavior-neutral refactor does not need a documentation edit. The agent
should still perform the check and state that no documentation change was
needed. Avoid documentation churn, speculative claims, duplicate sources of
truth, and mandatory design paperwork for small changes.

## Existing SDD / specification workflows

This template is not a replacement for SDD. Repositories that already use a
specification workflow should keep it as their source of truth and add only the
documentation-sync obligation where it is missing. Link the existing
specification entry point from `AGENTS.md`; do not introduce a parallel
documentation process.

## Adoption checklist

- [ ] Root `AGENTS.md` links to the documentation entry point.
- [ ] Agent instructions require checking documentation impact for every change.
- [ ] `docs/README.md` describes the project and links to canonical docs.
- [ ] Existing specifications and generated API docs are reused, not duplicated.
- [ ] Links and documented commands have been checked.
