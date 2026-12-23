# Repository rules for AI agents

## Shared documentation standard

Before creating, updating, reviewing, or reorganizing template documentation,
load and follow the Globalskills `documentation-standard` skill from the local
agent skill system. The canonical source is
https://github.com/mariuszmarzec/globalskills/tree/master/skills/documentation-standard.

If the skill is unavailable, report the missing prerequisite and do not claim
to have applied it. Keep template-specific safety, portability, validation,
and update-path requirements in addition to the shared documentation rules.

- Keep every template generic and portable. Never commit credentials, personal
  identifiers, machine-specific paths, runtime databases, or a user's live
  configuration. Use clearly marked placeholders for environment-specific
  inputs and require confirmation when they are unclear.
- Every template must document prerequisites and validate them before any
  install/update action. Fail closed on validation, network, CLI, or ambiguous
  state errors. Never silently overwrite an existing installation.
- Document both how to update template content and how to update any installed
  runtime object using its supported management interface.
- Do not act on a user's live runtime state unless explicitly requested. In
  particular, inspect before mutation and preserve state that the runtime
  manager owns.
- **Always update the root `README.md` template index whenever adding, removing,
  or materially renaming a template.** Verify every index link resolves.
- Keep examples runnable after placeholders are supplied, validate scripts and
  configuration, and summarize exact verification performed.
