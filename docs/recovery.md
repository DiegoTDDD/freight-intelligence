# Recovering LogiNexus

The recovery ZIP holds one committed revision of the code, the small public FAF and ANTT
aggregates, the Brazilian historical evaluation and the saved route example. It does not hold
Python environments, the full Docker image, secrets, session uploads, raw data or the
~100-million-row Silver table. The exact revision is in `REVISION.txt`; each dataset manifest
records its file hashes.

## Open the copy with its bundled data

Extract the ZIP and open a terminal in the `LogiNexus` folder. With Python 3.13 and the project
dependencies installed:

```bash
export LOGINEXUS_DASHBOARD_DATA_ROOT="$(pwd)/deployment/preview_data"   # PowerShell: $env:LOGINEXUS_DASHBOARD_DATA_ROOT = (Resolve-Path deployment/preview_data).Path
python -m streamlit run dashboards/app.py --server.address 127.0.0.1 --server.port 8502
```

Open http://127.0.0.1:8502/. The variable is required: the normal launcher reads the project's
local outputs and does not pick the bundled snapshot by itself. The full pipeline is not needed.

## Recover with Docker

```bash
docker build -f deployment/Dockerfile.dashboard -t loginexus-dashboard:restore .
docker run --rm -p 127.0.0.1:8502:8501 loginexus-dashboard:restore
```

This image selects the bundled snapshot automatically. Rebuilding needs access to the image and
package registries, so the archive is not a fully offline installation.

## Make another copy

From a Git checkout that already contains this tool:

```bash
python scripts/package_recovery.py --output PATH_TO_FOLDER
```

Only files from the committed revision are included. The command checks the snapshot hashes and
the ZIP integrity before writing, adds a SHA-256 file and refuses to overwrite an existing copy.

## Hosting

`deployment/render.dashboard.yaml` describes the demo host, currently
https://loginexus-dashboard-preview.onrender.com/. Another provider can rebuild the same image.
The snapshot contains FAF projections, not future observations, and session uploads are not
persistent storage.
