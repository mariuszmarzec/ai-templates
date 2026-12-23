# SDD project setup — choose the workflow, then configure the repository

Use this guide when a user asks to configure a repository's documentation or
specification workflow. This is an agent-run setup guide: inspect the target
repository and edit its existing `AGENTS.md` carefully. Do not blindly copy
files over existing project instructions.

## Choose exactly one mode

Ask the user one focused question if the requested mode is not clear. Do not
infer Full SDD from the presence of documentation or an existing `AGENTS.md`.

| User intent | Mode | Result |
|---|---|---|
| "No SDD", "no SDD flow", or ordinary repository setup | `none` | Keep the normal project workflow. Do not add `.specification/config.yaml`, SDD agents, or approval gates. |
| "Soft SDD", "documentation SDD", or "keep docs in sync with code" | `soft` | Apply the [Soft SDD template](../soft-sdd/README.md). Require the shared Globalskills `documentation-standard` skill for documentation work. |
| "Full SDD", "specification-driven development", or an explicit SDD bootstrap | `full` | Use the Globalskills `specification-driven-development` skill and its explicit baseline/approval workflow. Do not substitute Soft SDD. |

## Common preparation

1. Inspect the repository's root `AGENTS.md`, README, documentation index,
   current specifications, build/configuration files, and contribution rules.
2. Identify existing authoritative documents and local conventions. Preserve
   project-specific instructions and avoid duplicate sources of truth.
3. Confirm the target branch and repository state. Do not overwrite local or
   remote work.
4. Explain the selected mode and the files that will change before making
   material or ambiguous policy changes.

## Combining with other templates

The selected SDD mode is independent of technology, architecture, language,
and project-type templates. When the user names multiple templates, compose
them deliberately:

- Apply the selected project/domain templates for their technology and
  architecture guidance.
- Apply this setup guide only for the SDD mode and documentation policy.
- Merge all instructions into the existing `AGENTS.md`; do not replace one
  template's instructions with another's.
- Reconcile conflicting rules explicitly. Full SDD approval gates cannot be
  weakened by a technology template or by Soft SDD.
- Keep one canonical document for each topic and link between templates where
  responsibilities overlap.

## Mode: none

- Preserve the repository's ordinary development workflow.
- Do not add a SDD-specific `AGENTS.md` section or
  `.specification/config.yaml`.
- If a Soft SDD policy already exists, remove only that SDD-specific policy
  when the user explicitly selected `none`; preserve all project-specific
  documentation rules and canonical documents.
- If a Full SDD configuration already exists, do not remove or disable it
  without an explicit confirmation because that would remove mandatory
  specification approval gates.
- Do not install or activate the Full SDD agent.
- If the user still requests documentation improvements, use
  `documentation-standard` for that documentation task without enabling Soft
  SDD as a permanent repository policy.

## Mode: soft

1. Read the Globalskills `documentation-standard` skill from the local skill
   system. The canonical source is
   [documentation-standard](https://github.com/mariuszmarzec/globalskills/tree/master/skills/documentation-standard).
2. Follow the [Soft SDD template](../soft-sdd/README.md).
3. Merge its documentation policy into the existing root `AGENTS.md`; do not
   replace project-specific rules.
4. Add or adapt the documentation index only when needed. Reuse existing
   canonical pages; do not create an empty docs tree just to satisfy a
   template.
5. Require agents to load `documentation-standard` before creating, changing,
   or reviewing documentation. If unavailable, they must report the missing
   prerequisite rather than pretend to have followed it.
6. Do not create `.specification/config.yaml`, requirement registries,
   mandatory Specification PRs, or Full SDD approval gates.

## Mode: full

1. Read the Globalskills
   `documentation-standard` and
   `specification-driven-development` skills.
2. Follow the explicit `sdd bootstrap` procedure. Audit current code and docs,
   distinguish current behavior from desired behavior, and surface unresolved
   product decisions.
3. Prepare the Full SDD Baseline PR with the initial specification and
   `/.specification/config.yaml`. Do not include product-code changes.
4. Do not claim Full SDD is active until the human approves and merges the
   Baseline PR.
5. Preserve the formal separation between Specification PR and Implementation
   PR, approved specification SHA, requirement traceability, and post-merge
   documentation close-out.
6. If a valid Full SDD configuration already exists, do not bootstrap again;
   follow the existing approved specification.

## Completion checklist

- [ ] The chosen mode matches the user's explicit intent.
- [ ] Existing `AGENTS.md` instructions and project conventions were preserved.
- [ ] The right Globalskills skills were loaded and their availability verified.
- [ ] No Full SDD configuration was added for `none` or `soft`.
- [ ] Full SDD was not marked active before the Baseline PR was merged.
- [ ] Documentation links and any generated/configured files were verified.
- [ ] The final report names the selected mode, changed files, and verification.
