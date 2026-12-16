# Spec 007: deploys survive back-to-back pushes

## Problem
Two pushes a few minutes apart made the second "Deploy tested dashboard" job fail three times on
2026-12-15 (runs for 9a54ef0, 2ca2a8e and 2aa8392), each while the previous deploy was still
building. The script collapsed every failure into one message, so the log could not say why.

## Requirement
- Retry only the answers that mean "busy, nothing accepted": HTTP 409 and 429, six attempts a
  minute apart. Any other status is final and is reported by code, never with the hook URL.
- The job timeout covers the retries.

## Tasks
- [x] T1 `_post` with bounded busy retries; HTTPError reported by status code
- [x] T2 Tests: retried until accepted, other codes final and secret-free, gives up when busy
- [x] T3 ADR 0004 updated; deploy job timeout 10 minutes
- [x] T4 The next back-to-back push deploys both commits, or the log names the real status code (16 Dec: see T5 and T6)
- [x] T5 A forced back-to-back deploy (15 Dec) failed with a message that named nothing: every
      unreadable answer and network failure now logs its HTTP status, body size or error class
- [x] T6 The log then showed HTTP 202, which Render's docs define as "queued behind the deploy in
      progress" (overlap policy Wait): 202 is reported as queued, not as a failure
