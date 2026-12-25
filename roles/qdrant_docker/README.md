# Qdrant Docker role

Deploys Qdrant as a Docker container and manages its persistent storage.

## Usage

Set `qdrant_docker_http_port` and `qdrant_docker_grpc_port` in the inventory.
The API key defaults to the `QDRANT_API_KEY` entry in
`bao_local_llm_secrets`; set `qdrant_docker_api_key` directly to override it.
When publishing scoped tokens, set `qdrant_docker_bao_role_id` and
`qdrant_docker_bao_secret_id` in the inventory. Set
`qdrant_docker_bao_addr` if the `openbao_secrets_active_addr` fact on
`localhost` is unavailable; otherwise the address defaults to that fact.

```yaml
- hosts: vector_store
  roles:
    - role: jacobpevans.qdrant.qdrant_docker
```

## Restoring a pre-upgrade snapshot

Full-storage snapshots are stored in `qdrant_docker_snapshots_dir` on the host
and mounted at `/qdrant/snapshots` in the container. List available snapshots
with Qdrant's `GET /snapshots` API using the configured API key.

To restore a full-storage snapshot, stop the Qdrant container, then start
Qdrant with `--storage-snapshot <path>` pointing to the snapshot file, or use
the snapshot recover API documented for the Qdrant release in use.
