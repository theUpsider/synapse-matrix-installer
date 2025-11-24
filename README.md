# Synapse Config Init Image

This folder builds the `synapse-config-init` helper image that prepares all configuration files for the Synapse + Element Call + LiveKit stack. It renders a set of templates using environment variables, writes them into the shared volumes, and makes sure Synapse can read the results.

## Environment variables

| Variable             | Required           | Description                                                       |
| -------------------- | ------------------ | ----------------------------------------------------------------- |
| `SERVER_NAME`        | yes                | Base domain used for Matrix, Element Call, and LiveKit endpoints. |
| `POSTGRES_PASSWORD`  | yes                | Password for the Synapse Postgres database user.                  |
| `LIVEKIT_API_KEY`    | yes                | LiveKit API key also embedded in the Element Call config.         |
| `LIVEKIT_API_SECRET` | yes                | Secret paired with the API key for LiveKit and the JWT service.   |
| `UID`                | no (default `991`) | File owner UID for generated Synapse config files.                |
| `GID`                | no (default `991`) | File owner GID for generated Synapse config files.                |

## Build locally

```
docker build -t synapse-config-init .
```

## Continuous delivery

The workflow in `.github/workflows/publish.yml` builds and pushes the container to GitHub Container Registry (`ghcr.io/<owner>/synapse-config-init`) every time the `main` branch is updated (or when triggered manually via _workflow_dispatch_).
