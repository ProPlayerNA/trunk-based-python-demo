# tbd-python-demo

A working example of **trunk-based development (TBD) for a Python library**: short-lived branches, a protected `main`, CI across every supported Python version, security scanning, automatic labels, **release-please** versioning with **pre-releases**, and a **dry-run publish** through a GitHub Environment (nothing is uploaded; switching to real Trusted Publishing is one step, see [Publishing](#publishing-dry-run-github-environment-trusted-publishing)).

Every piece was merged through this flow, so the [closed PRs](../../pulls?q=is%3Apr+is%3Aclosed) and [releases](../../releases) are the walkthrough. The Node/web-service sibling, which uses runtime feature flags, is [trunk-based-demo](https://github.com/ProPlayerNA/trunk-based-demo).

**Jump to:** [Flow](#the-flow) · [CI](#ci) · [Libraries don't use feature flags](#libraries-dont-use-feature-flags) · [Versioning and pre-releases](#versioning-and-pre-releases) · [Publishing](#publishing-dry-run-github-environment-trusted-publishing) · [When `main` is broken](#when-main-is-broken) · [Setup](#setup)

## The flow

```mermaid
flowchart LR
  B["short-lived branch<br/>feat/… fix/…"] --> PR[pull request]
  PR --> CI{ci-ok}
  CI --> L[ruff + mypy]
  CI --> U[unit × py3.11–3.15<br/>≥90% coverage]
  CI --> W[build wheel → integration<br/>on installed wheel]
  CI --> T[pr-title + dependency-review]
  PR --> Q[CodeQL]
  CI -->|green: auto-merge| M[(main)]
  M --> RP[release-please<br/>release PR]
  RP -->|merge| TAG[tag vX.Y.Z / vX.Y.Z-rc.N<br/>GitHub release]
  TAG --> BUILD[build sdist + wheel]
  BUILD -->|testpypi env| PYPI[publish dry run<br/>nothing uploaded]
```

| Rule | Enforced by |
|---|---|
| `main` is the only long-lived branch and is always releasable | ruleset: no deletion, no force-push |
| Every change goes through a PR, squash-merged (one PR = one commit) | ruleset + repo settings |
| Lint, types, unit, build, integration, PR title, dependency review all pass | ruleset: single required check `ci-ok` |
| PR titles are [Conventional Commits](https://www.conventionalcommits.org) and decide the version | `pr-title` + release-please |
| Releases are tags cut from `main`, including pre-releases. No release branches | release-please |
| Only `main` can publish; every publish is recorded | `testpypi` environment |

## CI

| Job | What it proves |
|---|---|
| `lint` | `ruff check` (incl. bandit-style `S` security rules), `ruff format --check`, `mypy --strict` |
| `unit (py3.11 … py3.15)` | pytest on **every supported CPython**, ≥90% branch coverage, and **warnings are errors** |
| `build` | `uv build` produces the sdist + wheel |
| `integration (py3.11, py3.15)` | Installs the **built wheel** in a clean environment and tests that: imports come from site-packages, `py.typed` ships, `python -m tbd_demo` works, and the version metadata is right. This catches packaging mistakes that unit tests on `src/` can't. |
| `pr-title`, `dependency-review` | Conventional Commit title; no new dependency with a moderate+ CVE |
| `ci-ok` | Rolls up everything above. It's the **only** required check, so changing the Python matrix never means editing the ruleset |
| CodeQL (`python`, `actions`) | SAST on the library and on the workflows (script injection); PRs, `main`, weekly |
| `label` | `area/*`, `dependencies`, `type/*` labels |

`uv run --locked` fails if `uv.lock` is out of date. Renovate keeps `uv.lock` and the SHA-pinned actions current.

Locally:

```bash
uv run ruff check && uv run ruff format --check && uv run mypy
uv run pytest tests/unit --cov
uv build && uv run --isolated --no-project --with dist/*.whl --with pytest pytest tests/integration
```

## Libraries don't use feature flags

A web service decides at runtime what *its* users see. A library ships code to *other people's* environments, so there's no switch you can flip remotely. Libraries get the same benefits (merge unfinished work daily, change behaviour safely) from the **API and version numbers**:

| Need | Library technique | In this repo |
|---|---|---|
| Merge unfinished work to `main` daily | **Experimental namespace** with no semver promise (as in `sklearn.experimental`) | [`tbd_demo.experimental`](src/tbd_demo/experimental/) |
| Change or remove public API | **Deprecation cycle:** `@deprecated` (type checkers + `DeprecationWarning`), keep it for at least one minor release, remove in the next major (`feat!:`) | `hello()` → `greet()` |
| Let users try the next version early | **Pre-releases** (`1.1.0rc1`), which pip/uv only install when asked | [see below](#versioning-and-pre-releases) |
| Opt in to future behaviour early | Option flags (pandas `pd.set_option("future.…", True)`) or an env var | not needed here |

The experimental → stable → deprecated → removed lifecycle is the library version of a flag's add → enable → remove.

### Migrating from `hello()` (deprecated in 1.1, removed in 2.0)

```python
from tbd_demo import greet  # instead of: from tbd_demo.greet import hello

greet("Ada")  # same result as hello("Ada")
```

Type checkers flag remaining `hello()` calls (`@deprecated`). To find them at runtime, run your tests with `-W error::DeprecationWarning`.

## Versioning and pre-releases

release-please keeps one release PR open and picks the next [SemVer](https://semver.org) version from the commit types: `fix:` → patch, `feat:` → minor, `feat!:` or `BREAKING CHANGE:` → major. Merging the release PR tags `main`, publishes the GitHub release and starts the publish pipeline.

### Cutting a pre-release (no release branch)

A pre-release is just a **tag on `main`**. To cut one, put a `Release-As` trailer on the squash commit of whichever PR you're merging:

```bash
gh pr merge <N> --auto --squash --body "Release-As: 1.1.0-rc.1"
```

1. release-please updates the release PR to **`release 1.1.0-rc.1`**.
2. Merging it tags `v1.1.0-rc.1`. The workflow marks the GitHub release as a **pre-release** (not "Latest") and builds `tbd_python_demo-1.1.0rc1` (PEP 440 form).
3. The `publish-dry-run` job validates both files. With real publishing on, testers would then opt in:
   ```bash
   pip install --pre tbd-python-demo           # or pin: tbd-python-demo==1.1.0rc1
   uv add tbd-python-demo --prerelease allow
   ```
   Everyone else keeps getting `1.0.x`. pip and uv ignore pre-releases unless asked.
4. **Found a bug?** Fix it on `main` with a normal `fix:` PR, merge with `Release-As: 1.1.0-rc.2`, and repeat.
5. **Ready?** Merge the next PR with `Release-As: 1.1.0` for the final release.

PEP 440 order: `1.1.0.dev1 < 1.1.0a1 < 1.1.0b1 < 1.1.0rc1 < 1.1.0`. Use `-a.N` / `-b.N` the same way for alphas and betas.

**When would you branch?** Only if `main` gains work that must *not* go into 1.1.0 while the RC is out, and it can't wait or go in `experimental`. Then cut `release/1.1` from the RC tag, cherry-pick fixes that **already landed on `main`**, release from it, and delete it after 1.1.0. Never commit to it directly.

## Publishing: dry run, GitHub Environment, Trusted Publishing

This demo **doesn't upload anything**. After a release is tagged, the `release` workflow:

1. **`build`** builds the sdist and wheel from the tag and checks the wheel's version matches the tag.
2. **`publish-dry-run`** runs in the `testpypi` **GitHub Environment** and calls `uv publish --dry-run`. That validates the files exactly as an upload would, uploads nothing, and writes the file names and hashes to the run summary.

The environment still earns its place without an upload:
- **Branch policy:** only runs from `main` can use it, so a feature branch can never publish.
- **Deployment history:** every rehearsed release shows up under *Deployments*.
- **Not locked:** only the release-please job holds the `release` lock, so a slow or failed publish never blocks the next release.

### Turning on real publishing

1. On PyPI (or TestPyPI), add a **trusted publisher**: owner, repo, workflow `release.yml`, environment name. **No API token is stored anywhere.** The job swaps a short-lived GitHub OIDC token for upload rights.
2. Give the job `permissions: id-token: write` and replace the dry-run step with `pypa/gh-action-pypi-publish` (SHA-pinned). It also uploads Sigstore-signed **attestations** (PEP 740), so users can verify the file came from this workflow.
3. Add a **required reviewer** to the environment that targets the **real** PyPI, where versions are permanent. A rehearsal or internal staging index shouldn't need one.

## When `main` is broken

Same rule as any TBD repo: **stop the line, restore green, then fix properly** (full runbook in the [sibling repo](https://github.com/ProPlayerNA/trunk-based-demo#when-main-is-broken)). Revert the culprit PR with `gh pr revert <N> --title 'fix: revert "<title>"'` and auto-merge it.

Library-specific: **a release is immutable.** You can't replace a file on PyPI. If a bad version shipped:
1. Release a fixed patch (`fix:` → `1.1.1`) from `main`.
2. **Yank** the bad version on PyPI (*Manage → Release → Yank*, with a reason). pip and uv then skip it unless it's pinned exactly, and existing pins keep working.
3. If the bad version was an RC, just cut the next RC.

## Setup

```bash
scripts/setup-repo.sh OWNER/trunk-based-python-demo
```

The script is idempotent. It sets:
- squash-only merges, auto-delete of merged branches, auto-merge
- the [ruleset](.github/rulesets/main.json)
- read-only workflow tokens
- secret scanning and push protection, vulnerability alerts (read by Renovate), and private vulnerability reporting
- the `testpypi` environment: deploys only from `main`, no reviewer (it's a dry run)

Then, by hand (it needs your accounts):

1. **Optional: release PR CI.** PRs opened with `GITHUB_TOKEN` don't trigger CI. Either close and reopen the release PR, or create a GitHub App (Contents + Pull requests: read/write), set the repo variable `RELEASE_APP_CLIENT_ID` and the secret `RELEASE_APP_PRIVATE_KEY`.
