# Repository rules for AI agents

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

## Project documentation

- Start with [docs/README.md](docs/README.md) for the repository documentation
  and template catalog.
- Treat the soft-SDD template as the canonical reusable pattern for requiring
  agents to check documentation impact and update affected docs in the same
  change. See [templates/soft-sdd/README.md](templates/soft-sdd/README.md).
- When changing a template, update its guide and any affected links or examples.
