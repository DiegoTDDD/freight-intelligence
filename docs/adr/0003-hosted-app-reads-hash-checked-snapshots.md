# 0003. The hosted app reads small hash-checked snapshots

Status: accepted

## Context
The FAF pipeline produces about 97.6 million Silver rows; the free host has 512 MiB of memory and
an ephemeral disk. A production memory failure (see [memory_incident.md](../memory_incident.md))
showed how little headroom there is.

## Decision
The pipeline runs locally or in CI. The hosted dashboard and API read versioned public aggregates
whose manifests record each file's size and SHA-256; they refuse to start a view whose files do not
match. Opening the app never starts ingestion.

## Consequences
Refreshing data is an explicit, reviewed commit. The container check in CI runs the image with
512 MiB, a read-only filesystem and no network, so the limits are tested before deploy.
