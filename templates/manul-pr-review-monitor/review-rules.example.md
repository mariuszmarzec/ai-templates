# Review-task rules (confirm and customize)

Applies to first reviews and rereviews discovered by the monitor. Tasks are
review-only: do not modify code or push commits. The monitor must copy this
entire file verbatim into each `/manul` child task; do not rely on the task
executor having access to the monitor workspace.

## Routing and eligibility

- Include the full PR URL and explicit `Repository: <owner>/<repo>` line in
  both root and child descriptions. The child starts with `/manul`.
- Wait at least 30 minutes from the later of PR creation and first-seen time.
- Re-fetch PR state, author, head, target-branch mergeability, and reviews
  immediately before task creation and again before review.
- Never review closed/merged PRs or PRs authored by the confirmed operator.
- Defer conflicts and unknown mergeability; retry in a later poll.
- Count distinct human reviewers excluding the author, confirmed operator, and
  bots. Count submitted APPROVED, CHANGES_REQUESTED, and COMMENTED reviews;
  ignore PENDING and DISMISSED. If at least two qualify, do not create/review a
  task.

## Rereviews

- Create a rereview only after a newer PR head than the latest confirmed
  operator CHANGES_REQUESTED/COMMENTED review or comment baseline.
- Use the review commit SHA or comment commit SHA where available. For comments
  without a SHA, proceed only when a later commit timestamp is clear. If the
  baseline is uncertain, do not enqueue.
- Do not backfill baseline PRs or enqueue the same PR head more than once.
- Apply current open-state, author, conflict, reviewer-limit, latest-head, and
  task-tree checks to rereviews too.

## Review decision policy

- Re-fetch and verify OPEN state, not merged, confirmed author eligibility,
  non-conflicting mergeability, fewer than two qualifying reviewers, and the
  latest head before submitting any review. Recheck OPEN state/head immediately
  before submission.
- CRITICAL means a security hole, data loss/corruption, payment/booking
  correctness bug, crash, broken main flow, or regression making merge unsafe.
  Only critical findings justify REQUEST_CHANGES; list only critical findings.
- Medium/low findings are non-blocking and normally receive APPROVE with brief
  notes. Use COMMENT only if a medium issue truly needs attention before merge.
  Never request changes for medium/low findings; do not invent issues and
  prefer approval when uncertain.
- Persist each submitted decision and reviewed head SHA. Do not report
  completion unless the review action succeeded or the PR was safely skipped.

## Safe actions and recovery

- Polling never submits GitHub reviews/comments. Only downstream review tasks
  may do so, following the decision policy above.
- Persist task-creation intent before external task creation. On failure,
  reconcile existing Todo IDs and never create a duplicate root automatically.
- If routing, status, reviewer count, review baseline, or current head cannot be
  established confidently, do not enqueue or submit a review; record why.
