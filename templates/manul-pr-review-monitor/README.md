# Manul scheduled GitHub PR review monitor

This template captures the workflow of an existing configured Manul monitor:
periodically poll a user-selected set of GitHub repositories for eligible PRs,
then create a Todo root/`/manul` child pair for a downstream review task. The
monitor itself does **not** review PRs, read diffs, comment, or modify code.
Eligibility, deduplication, intent persistence, and review policy belong to the
poller and rules supplied for the installation. The prompt below requires a
poller that provides the documented interface; do not point it at an unrelated
script.

This template intentionally contains no copied repository list, operator
login, monitor ID, workspace path, context capability token, or live monitor
state. Supply those values only on the target machine after confirming them.

## Prerequisites

- A supported Manul installation and `manul-monitor` CLI in an initialized
  shell environment. Check `manul --help` and `manul-monitor --help` in that
  same shell before proceeding.
- GitHub CLI (`gh`) authenticated as the intended operator, with read access to
  the selected repositories. Check `gh auth status`; never paste or export a
  token into template files.
- A configured Manul runtime with the required Todo MCP task creation and
  read-back tools available to the monitor's agent.
- A poller in the persistent monitor workspace that implements the `poll`,
  `intent <candidate-key>`, `complete <candidate-key> --root-id ID --child-id
  ID` and offline `self-test` commands. It must persist candidate and intent
  state atomically, re-fetch eligibility immediately before task creation, and
  fail without accepting stale candidate output. Configure repositories and
  operator identity in that poller using confirmed values.
- Python 3 and a local `poller-config.json` copied from
  `poller-config.example.json`. Choose the monitor's enrollment baseline
  timestamp deliberately: only PRs created after that UTC timestamp are
  considered newly eligible. The monitor's persistent `state.json` may
  optionally record `baseline_timestamp`, `baseline_prs`, and
  `processed_prs`; it is distinct from Manul global state.
- Read-only GitHub permissions sufficient for PR, review, comment, commit, and
  mergeability metadata. Do not grant write access for monitor polling.

If the runtime's schema, CLI contract, required integrations, or operator
identity cannot be confirmed, stop and ask. Do not guess or use a different
monitoring mechanism.

## Configure, validate, install

1. Create a private staging directory outside this repository. Copy
   `poll_prs.py`, `validate_config.py`, `poller-config.example.json`,
   `monitor.json.example`, and `review-rules.example.md` there as
   `poll_prs.py`, `validate_config.py`, `poller-config.json`, `monitor.json`,
   and `review-rules.md`. Replace repository/operator placeholders with
   confirmed values and set the enrollment baseline timestamp in UTC. Keep the
   staging directory out of version control. Choose a unique monitor ID.
   Manul injects this monitor's context marker into its execution prompt; do
   not generate or store a marker in the poller configuration.
2. Copy `monitor.json.example` to a private local file. Replace every
   `CHANGE_ME` value, including a unique monitor ID and human-readable name.
   Keep the prompt's poller command as `python3 ./poll_prs.py poll`; Manul runs
   it in the persistent monitor workspace. Use the
   configured `agent` role only if its exact name is confirmed; otherwise leave
   it unset. Confirm the interval and timeout.
3. Confirm the rules in staged `review-rules.md` and edit the prompt
   so it copies that file verbatim into downstream child tasks and follows it.
   When workspace access is needed, copy the exact context marker injected in
   this monitor run's execution prompt into the child task only. Do not copy
   it into the root, poller output, logs, or reports.
   Define eligibility, exclusions, deduplication, rereview baseline, conflict
   behavior, and safe recovery. Keep repository/operator values as local
   machine-specific inputs, not committed literals.
4. Validate all staged files and prerequisites before invoking any
   state-changing CLI:

   ```bash
   STAGING_DIR="$HOME/CHANGE_ME-ai-template-staging"
   python3 -m json.tool "$STAGING_DIR/monitor.json" >/dev/null
   python3 "$STAGING_DIR/validate_config.py" "$STAGING_DIR/monitor.json"
   python3 -m json.tool "$STAGING_DIR/poller-config.json" >/dev/null
   python3 "$STAGING_DIR/poll_prs.py" validate-config
   python3 "$STAGING_DIR/poll_prs.py" self-test
   command -v gh >/dev/null && gh auth status
   manul-monitor --help
   manul-monitor list --json
   ```

5. Inspect `manul-monitor list --json`. If the configured ID exists, inspect it
   with `manul-monitor show <id>` and stop; update only through the separate
   explicit-confirmation update flow below. If the list cannot establish
   whether that exact ID exists, stop and ask. Never use `create` as an
   implicit replacement.
6. Do not use `poll` as a setup check because it contacts GitHub and writes
   state. Only after the user confirms the target ID/config and all checks
   pass, create the disabled monitor with the supported CLI:

   ```bash
   manul-monitor create --config monitor.json
   manul-monitor show <confirmed-id>
   ```

7. Read the workspace path reported by `show` (do not infer it). Copy the
   staged poller, private config, and confirmed rules into that exact workspace
   beside each other, preserving Manul-owned files. Set `WORKSPACE` only to the
   path just returned by `show`; verify the three files exist, then run
   `python3 "$WORKSPACE/poll_prs.py" validate-config` and
   `python3 "$WORKSPACE/poll_prs.py" self-test`. Do not run `poll`.
   Use only the context marker injected into this monitor's execution prompt;
   do not print, paste, or include its token in logs or task reports. Validate
   the poller config once more.
8. Only after those checks pass and the user confirms activation, change the
   config's `enabled` to `true` and run
   `manul-monitor update <id> --config monitor.json`; then verify with `show`.
   This two-phase setup prevents execution before the workspace is ready. Never
   run the monitor as an installation test.

The example prompt defines the task-tree contract: persist intent before task
creation, create one root and one child using the individual task API, read the
tree back, verify parentage and content, then record completion. If any step
fails, leave intent incomplete and report exact failures; never create a second
root as an automatic retry. If follow-up tasks need access to the monitor
workspace, use the installed Manul version's documented context-marker
workflow and generate its marker through a supported interface. Never copy a
marker/capability token from another installation.

## Updates

### Update this template copy

If this template was cloned from this repository, inspect the change before
updating and preserve local configuration/state:

```bash
git fetch origin
git status --short
git pull --ff-only
```

If the working tree is dirty or fast-forward fails, stop and reconcile rather
than reset, checkout over, or overwrite local files. Re-run validation and
review changes before applying them to an installation.

### Update an installed monitor

1. Back up the monitor definition and inspect state using `manul-monitor show
   <id>`; do not access or edit Manul databases directly.
2. Edit a copy of the current config, retaining the exact installed monitor ID
   and confirming every change with the operator. Preserve the current enabled
   state unless activation/deactivation was explicitly requested. Validate
   JSON, values, CLI availability, and the poller's offline self-test before
   mutation.
3. Only after explicit confirmation that the intended existing monitor is the
   target, use the supported update command:

   ```bash
   manul-monitor update <id> --config monitor.json
   manul-monitor show <id>
   ```

   Manul's documented update flow preserves the ID, capability token,
   persistent workspace, and run history. Never delete/recreate, edit the
   registry database, run, pause, or resume as an update shortcut. If show,
   validation, or update fails, stop and report the error; do not attempt a
fallback mutation.

The bundled `poll_prs.py` implements the metadata polling and idempotency
interface; `poller-config.json` and the monitor-owned state files must live in
the persistent workspace beside it. The poller locates its config relative to
its own file, so keep these filenames together. Manul runs the prompt in the
monitor's persistent workspace (see the [monitor schema and workspace
contract](https://github.com/mariuszmarzec/manul/blob/master/skills/manul-github-bot/MONITORS.md)).
It calls the authenticated `gh` CLI for
open PR metadata, latest PR state, reviews, comments, and commits. It never
fetches diffs or submits GitHub reviews/comments. The poller's `self-test` is
offline. `poll` contacts GitHub and updates local poller state/output; run it
only as a scheduled/explicitly authorized monitor operation.

The example prompt is a portable adaptation, not a direct export. It must copy
the marker injected into this monitor's execution prompt to the `/manul` child
only when downstream work needs access to the persistent workspace. Do not
generate, copy from another monitor, or store a capability marker in the
poller configuration or this repository.

## Poller and task policy checklist

The existing workflow this template reproduces separates fast eligibility
polling from full review. Before using a poller, confirm it implements at least:

- open/non-draft state, age threshold, author/operator exclusion, conflict or
  unknown-mergeability deferral, distinct eligible human-reviewer limit;
- for rereviews, a confidently established newer head after the configured
  operator's latest qualifying review/comment, and at-most-once tasking per
  head;
- candidate output as the only source for task creation (no independent second
  scan), plus persisted intent before external task creation;
- exact one root and one `/manul` child via the individual create API, followed
  by read-back verification of IDs, parent relationship, PR URL, repository,
  complete review rules, and exactly one locally generated context marker on
  the child only when that capability is needed;
- completion recorded only after read-back succeeds; failures leave an
  incomplete intent for explicit reconciliation;
- downstream review-only policy, latest-head/state recheck, critical-only
  request-changes threshold, and durable decision/head records.

This checklist describes behavior observed in the source monitor, not a
replacement for the poller implementation or a guarantee that every Manul
version has the same CLI/integration contracts. Check current supported docs
before adapting it.
