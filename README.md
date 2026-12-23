# Qdrant

Ansible collection that deploys the Qdrant vector database in Docker, with scoped access tokens and a snapshot before each upgrade.

## Roles

| Role | Purpose |
| --- | --- |
| [`qdrant_docker`](roles/qdrant_docker/README.md) | Deploys Qdrant with Docker Compose, creates its collections and publishes the scoped tokens. |

The filter `jacobpevans.qdrant.qdrant_jwt` signs a token that reaches only the collections it names.

## Installation

Add this collection and the platform collection, which holds the Docker role, to `requirements.yml`:

```yaml
collections:
  - name: https://github.com/jpe-ansible/ansible-collection-qdrant.git
    type: git
    version: v0
  - name: https://github.com/jpe-ansible/ansible-collection-platform.git
    type: git
    version: v0
```

## Usage

```yaml
- name: Configure Qdrant
  hosts: all
  roles:
    - jacobpevans.qdrant.qdrant_docker
```

## Test

```sh
molecule test -s qdrant
python -m pytest tests
```

## Licence

Apache-2.0
