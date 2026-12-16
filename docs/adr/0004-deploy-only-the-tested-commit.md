# 0004. Deploy only the exact commit that passed CI

Status: accepted

## Context
The Render service was created from a public repository URL, which does not get Render's native
Git auto-deploy. Auto-deploy would also have started before the tests finished.

## Decision
`ci_pipeline.yml` runs the Windows and Linux tests, the API containers and the dashboard image.
Only on a push to `main`, after all of them pass, `scripts/deploy_dashboard.py` calls the Render
deploy hook with the full tested SHA as `ref` and records the deploy id Render returns. The hook URL lives only
in the `RENDER_DEPLOY_HOOK_URL` repository secret; the job has read-only permissions, deploys are
serialized and pull requests never deploy.

## Consequences
A commit pushed while CI is running is not deployed by mistake. When commits land minutes apart,
the service's "wait" overlap policy makes Render answer HTTP 202 with no deploy id: the deploy is
queued behind the one in progress, and the script reports it as queued (a forced back-to-back test
on 16 Dec showed this; it had been misread as a failure). Busy answers (HTTP 409 or 429) are
retried up to six times a minute apart; any other answer is reported by status code and body size,
and a network failure by its error class, never with the hook URL or the body. If a deploy still fails, check the CI log and Render's deploy list before
retrying, because the provider may have accepted the request.
