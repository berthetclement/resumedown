# Contributing to resumedown

## Setup

- Everything goes through [uv](https://docs.astral.sh/uv/): no manual pip or venv.
- `uv sync`: installs the project and every dev group into `.venv`.
- `uv run playwright install chromium`: once per machine, the browser `render_pdf()`
  drives. Run it again after a Playwright upgrade: each release expects its own
  Chromium. `uv run playwright install --list` shows what is installed.
- `uv run pre-commit install`: once per clone, wires ruff and mypy into `git commit`.

## Checks

```bash
uv run ruff format                 # format
uv run ruff check .                # lint
uv run mypy src tests              # type-check (strict)
uv run pytest                      # tests (add -m "not pdf" without Chromium)
uv run pytest --cov=resumedown --cov-report=term-missing tests/
uv run tox -p                      # full matrix, in parallel
uv run pre-commit run --all-files  # every hook on the whole repo
```

## Tooling choices

- Dev dependencies are PEP 735 groups: `lint`, `type`, `test`, and `dev` (all three
  plus `pre-commit`, `tox`, `tox-uv`).
  - `test` lists `resumedown[pdf]`, so Playwright comes with it. `include-group`
    cannot reference an extra.
- tox runs on tox-uv's `uv-venv-lock-runner` with `package = "wheel"`:
  - every env is built by `uv sync --locked` from `uv.lock`: tox and `.venv` never
    disagree, and Playwright matches the installed Chromium
  - the lock moves only when you move it (`uv add`, `uv lock --upgrade`), never as a
    side effect of tox
  - trade-off accepted: CI no longer sees new dependency releases on its own; that
    signal comes from lock upgrades, each in its own PR, never mixed into a feature
  - tests run against the built wheel: a non-`.py` file missing from the wheel
    (template, CSS, polyfill) fails the suite
- CI (`.github/workflows/ci.yml`), on every push to any branch:
  - Ubuntu: full tox matrix (`py311` to `py314`, `lint`, `type`)
  - Windows, macOS: test envs only (lint and type are OS-independent)
  - PDF tests (marker `pdf`): Ubuntu and Windows, not macOS (`-m "not pdf"`)
    - Windows cannot be skipped: many users are on it
    - macOS is the slowest runner, with the most constrained Actions minutes
  - the exclusion is explicit, never "skip when Chromium is missing": a broken install
    would turn every PDF test into a silent skip on a green CI
  - Chromium: Ubuntu with `--with-deps` (system libraries); Windows without it (it
    would install Server-Media-Foundation, useless for a PDF)
- Versioning: hatch-vcs derives the version from git tags.
  - `src/resumedown/_version.py` is generated, gitignored, never edited by hand,
    exposed as `resumedown.__version__`.
  - It is written when the package is (re)installed. Builds, tox and CI always
    recompute it; in dev, `git describe --tags` is the truth.
  - Needs a real clone with history: a ZIP or a shallow clone gets a wrong version.
- Package metadata:
  - `license = "MIT"` with `license-files` (PEP 639), no `License ::` classifier.
  - Third-party code shipped in the wheel brings its licence into `licenses/` (today
    paged.js: update it with the `.min.js`).
  - Python classifiers list exactly the CI matrix versions: add a version to both,
    never to one.
  - The sdist holds only `src`, `tests` and `licenses`.

## Release Process

Publishing is `.github/workflows/publish.yml`, with Trusted Publishing (OIDC): no API
token anywhere.

- One `build` job uploads `dist/` as an artifact. It needs `fetch-depth: 0`, or
  hatch-vcs misses the tag.
- The publish jobs only download `dist/` and send it with `pypa/gh-action-pypi-publish`.
  `id-token: write` is set on them only.
- **TestPyPI**: "Run workflow" button (`workflow_dispatch`), environment `testpypi`,
  allowed on `main` only, no approval.
  - Never from a branch: `0.1.devN` counts commits, so a branch and `main` collide on
    the same file name, which an index accepts once, forever.
- **PyPI**: push a `v*` tag, environment `pypi`, allowed on `v*` tags only, with a
  required reviewer.
  - The job waits for approval: check the built `dist/` before approving.
  - A release cannot be withdrawn, and its metadata cannot be edited.

Steps:

1. In `CHANGELOG.md`, rename `[Unreleased]` to `[X.Y.Z] - date`. Merge to `main`.
2. Wait for `main` to be green.
3. "Run workflow" (TestPyPI). Install the result in a fresh venv and try it.
4. `git tag vX.Y.Z` on that commit, then `git push origin vX.Y.Z` (one tag, never
   `--tags`).
5. Approve the `pypi` job.
