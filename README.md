# Qdrant

Ansible collection that deploys the Qdrant vector database in Docker, with scoped access tokens and a snapshot before each upgrade.

## Supported systems

| Role | Purpose | Systems |
| --- | --- | --- |
| [`qdrant_docker`](roles/qdrant_docker/README.md) | Deploys Qdrant with Docker Compose. | Debian 12, Debian 13, Ubuntu 22.04, Ubuntu 24.04 |

Systems are those that the role metadata declares or a Molecule scenario runs.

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

To build and install locally:

```sh
ansible-galaxy collection build
ansible-galaxy collection install ./jacobpevans-qdrant-*.tar.gz
```

## Tested with

- `ansible-core` 2.21
- `ansible-core` 2.22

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

## Support and contributing

- Report issues on the [GitHub issues page](https://github.com/jpe-ansible/ansible-collection-qdrant/issues).
- Contributions follow the [Ansible Code of Conduct](https://docs.ansible.com/ansible/latest/community/code_of_conduct.html).
- Releases follow semantic versioning; see [CHANGELOG.md](CHANGELOG.md).
- [Ansible collection contributor guide](https://docs.ansible.com/projects/ansible/latest/community/collection_contributors/collection_requirements.html)

## License

Apache-2.0
