# Releasing

Releases go to PyPI through **Trusted Publishing** (OIDC), so the repo holds no PyPI token. Pushing a `v*` tag runs
[`.github/workflows/release.yml`](.github/workflows/release.yml): build → publish to PyPI → publish to the MCP registry → GitHub release.

## One-time setup (maintainer, on pypi.org)

1. Sign in at https://pypi.org (enable 2FA if it isn't on).
2. Go to **Your account → Publishing → Add a new pending publisher** (https://pypi.org/manage/account/publishing/)
   and fill in:

   | Field | Value |
   |---|---|
   | PyPI project name | `lorascope` |
   | Owner | `Joaquincuevas` |
   | Repository name | `lorascope` |
   | Workflow name | `release.yml` |
   | Environment name | `pypi` |

3. The GitHub environment `pypi` already exists in the repo (Settings → Environments). Optionally add yourself as a
   required reviewer there, so every publish waits for a click.

The pending publisher turns into a normal one the first time the workflow uploads `lorascope`.

## Every release

```bash
git switch main && git pull
uv version --bump patch            # or minor / major; edits pyproject.toml
uv lock
git commit -am "chore: publicar v$(uv version --short)"
git push
git tag "v$(uv version --short)" && git push origin "v$(uv version --short)"
```

The workflow refuses to publish if the tag doesn't match the version in `pyproject.toml`.

Then check:

```bash
uvx lorascope@latest --help 2>/dev/null; uv run python scripts/smoke_stdio.py --from lorascope
```

## MCP registry

The `mcp-registry` job sets the tag version in `server.json` and publishes to the official MCP registry with GitHub
OIDC, after PyPI. Glama and Smithery are one-time manual steps: see [`docs/registries.md`](docs/registries.md).
