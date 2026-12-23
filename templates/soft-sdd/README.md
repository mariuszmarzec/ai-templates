# Soft SDD — documentation stays with the code

A lightweight documentation discipline for repositories that want agents to
keep canonical docs accurate whenever they change implementation. It uses the
shared Globalskills `documentation-standard` skill. It does **not** introduce
a specification-first workflow, mandatory Specification PRs, approval gates,
requirement registries, or a CI gate.

## What to install in a target repository

Copy or adapt these templates into the target repository:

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
2. Read the Globalskills
   [`documentation-standard` skill](https://github.com/mariuszmarzec/globalskills/tree/master/skills/documentation-standard).
3. Add or merge the `Soft documentation sync` rules from
   [AGENTS.md.template](AGENTS.md.template) into the root `AGENTS.md`.
   Require agents to load `documentation-standard` from their local skill
   system before creating, updating, or reviewing documentation. If unavailable,
   they must report the missing prerequisite rather than pretend to have
   followed it.
4. Create or adapt `docs/README.md` only when needed. Replace placeholders
   and link to existing documentation instead of copying it; do not create an
   empty docs tree just to satisfy the template.
5. Add `docs/architecture.md` only when the project has meaningful components,
   boundaries, or data flows not adequately explained elsewhere.
6. Verify every relative documentation link and command against the repository.

## The contract

For every implementation change, the agent checks whether documentation would
become incomplete or misleading. If behavior, public interfaces, configuration,
architecture, operational procedures, dependencies, or development workflows
change, update the affected documentation in the same change.

A behavior-neutral refactor does not need a documentation edit. The agent
should still perform the check and state that no documentation change was
needed. Avoid documentation churn, speculative claims, duplicate sources of
truth, and mandatory design paperwork for small changes.

Globalskills owns the shared documentation standard; the project repository
owns its documentation and source of truth. Do not copy the full skill into
each project.

## Selecting another workflow

Use [SDD project setup](../sdd-project-setup/README.md) when the user asks to
choose or change a repository workflow:

- `none`: keep the ordinary workflow and do not install this Soft SDD policy.
- `soft`: apply this template and the shared documentation standard.
- `full`: use Globalskills
  [`specification-driven-development`](https://github.com/mariuszmarzec/globalskills/tree/master/skills/specification-driven-development)
  and its explicit baseline/approval process. Do not treat this template as
  Full SDD.

## Existing SDD / specification workflows

This template is not a replacement for Full SDD. Repositories that already use
a specification workflow should keep it as their source of truth and add only
the documentation-standard obligation where it is missing. Do not introduce a
parallel specification or documentation process.

## Adoption checklist

- [ ] Root `AGENTS.md` requires loading `documentation-standard`.
- [ ] Agent instructions require checking documentation impact for every change.
- [ ] The documentation index links to canonical project docs.
- [ ] Existing specifications and generated API docs are reused, not duplicated.
- [ ] No Full SDD config or approval gates were added for Soft SDD.
- [ ] Links and documented commands have been checked.
