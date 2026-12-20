# AI agent templates

Portable, safety-first templates for reproducing useful AI-agent setups across
machines. Each template documents prerequisites, validates them before making
changes, fails closed on ambiguous or critical errors, and includes a supported
update path.

## Templates

| Template | Purpose | Guide |
|---|---|---|
| Maincoon — Personal AI Operating System | Architecture and operating model for a personal multi-agent system composing Slack, task orchestration, shared knowledge, agent skills, and reusable workflows. | [Template guide](templates/maincoon/README.md) |
| Slack PR Review workflow | Route explicit Slack PR-review requests through Sphinx, Maincoon, Manul, Todo, Globalskills, and the existing review policy, with guarded outbound reporting. | [Template guide](templates/slack-pr-review/README.md) |
| Manul scheduled GitHub PR review monitor | Reproduce a two-stage monitor that polls configured repositories for eligible pull requests and creates verified follow-up review tasks. The monitor only polls and routes work; downstream tasks perform reviews. | [Template guide](templates/manul-pr-review-monitor/README.md) |

## Using a template

1. Read its prerequisites and safety notes.
2. Copy the example configuration and replace every CHANGE_ME value. Do not
   run setup until the validator passes and all environment-specific choices
   have been confirmed.
3. Run the documented install or update path. Templates never silently replace
   existing managed configuration or runtime state.

See [AGENTS.md](AGENTS.md) for repository contribution and safety rules.
