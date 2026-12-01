# Spec 001: Retry an ANAC transfer that the server cuts short

## Problem
The scheduled air-source audit of 2026-11-30 failed with "Empty or truncated ANAC source": the
server closed the connection before the declared Content-Length. That is a network fault, but
the audit reported it like a broken source and sent a failure e-mail.

## Requirements
- R1 Retry the download up to 3 times, 60 s apart, only after a transient fault: truncated
  transfer, URLError, ConnectionError, IncompleteRead.
- R2 Never retry a wrong redirect, an oversized response, a changed header or the elapsed budget.
- R3 The report records `download_attempts` and the retry limit.
- R4 docs/source_refresh.md says so.

## Acceptance
- Tests: a truncated transfer followed by a good one gives `unchanged` with 2 attempts; three
  truncated transfers fail after 3 openings with only the report left; a redirect or HTML body
  is opened once.
- The audit workflow passes.
