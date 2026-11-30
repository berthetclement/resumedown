# resumedown

Python lib to generate resumes (Markdown -> HTML/PDF), modeled on R's **pagedown**.

Keep this file **normative, stable and short**: what every task needs. If a sentence
goes stale the moment you commit, it does not belong here: put transient status in the
branch.

Where the rest lives:

- `.claude/rules/conventions.md`: the contract between the Markdown, the model and the
  CSS. Loaded when you touch `src/` or `tests/`.
- `.claude/rules/render.md`: HTML, PDF and preview rendering. Loaded when you touch
  `src/resumedown/render/` or `tests/render/`.
- Skill `resume-stylesheet`: rules and verification loop for the CSS and the rendered page.
- `CONTRIBUTING.md`: dev setup, tooling choices, CI, release process.

## Code review

When reviewing code:
- If the diff touches `src/` or `tests/`, read `.claude/rules/conventions.md` first
  (and `.claude/rules/render.md` for `render/`). A diff read with `gh pr diff` does not
  load them.
- Design: does this fit the existing architecture, not fight it.
- Functionality: does it actually do what it claims, including edge cases.
- Complexity: could this be simpler.
- Tests: real coverage, not padding — flag missing tests and weakened/removed assertions.
- Naming: clear, PEP8-compliant, no collisions with existing names.
- Consistency: matches existing patterns and conventions in the repo.
- Verify library/API behavior before trusting it — don't assume.
- Reuse existing utilities before adding new ones.
- No abstractions without a concrete, current benefit.
- Decisions made in discussion must land in the code, its tests, this file or the
  files listed above. A choice that lives only in a conversation is lost.

## Working from GitHub (@claude)

When triggered by an `@claude` comment on an issue or a pull request:

- **Plan by default.** On an issue, unless the comment explicitly asks to implement,
  answer with a plan as a comment and change nothing. When unsure, ask.
- **One issue, one small PR.** Work on your own branch, never on `main`. The PR body
  links the issue with `Closes #N`. Commit messages follow the repo style
  (`fix: ...`, `feat: ...`, `docs: ...`).
- **Changelog.** A PR that changes what a user sees (feature, fix, supported
  versions) adds one line under `[Unreleased]` in `CHANGELOG.md`, written for
  the user, not as a commit message. `ci:`, `docs:` and refactor-only PRs add
  none. Never rename `[Unreleased]` to a version: that happens at release.
- **Check before pushing**, in this order: `uv run ruff format`, `uv run ruff check .`,
  `uv run mypy src tests`, `uv run pytest -m "not pdf"`. The PDF tests need Chromium,
  which this job does not install: `ci.yml` runs them on the push.
- **Out of bounds:** `.github/workflows/` (including `publish.yml`), version tags,
  releases, `uv.lock` upgrades. Never merge.
- **Follow the conventions as written.** Read `.claude/rules/conventions.md` before
  planning any change to the Markdown, the models or the CSS. If the issue seems to
  require changing a convention, say so in a comment instead of changing it.
- **Answer like a maintainer.** Lead with the answer in one or two sentences:
  what the user can do today, then what you would change. Add only what the
  reader needs to decide. No headings for a short answer, no alternatives
  section and no test plan unless asked. Same for PR descriptions: what
  changed and why, in a few lines.
- **Never present an estimate as a measurement.** If you did not render or run
  it, say "estimated". Do not narrate your process ("I read X, I changed
  nothing"): state the result.

## Architecture

- `Resume` (pydantic) → `_write_model_to_markdown()` writes a starter `.md` → the user
  hand-edits it → `render_resume()` parses it into HTML via Jinja2, written next to it
  → paged.js → Playwright → PDF (`render_pdf()`).
- `init_resume()` creates the folder; `preview_resume()` serves the HTML for the
  edit / render / refresh loop.
- pydantic is used only on the way out: rendering walks the Markdown token stream and
  never parses the edited file back into a model.
- Tests live in `tests/`, mirroring the `src/resumedown/` package structure.

## Stack

- **uv** for everything (`uv add`, `uv sync`, `uv run`), no manual pip/venv.
- Build: **hatchling** + **hatch-vcs** (version from git tags; `_version.py` is
  generated, never edited).
- Python `>=3.11`, dev on **3.13**. CI matrix and classifiers: 3.11 to 3.14, always
  changed together.
- Runtime: **markdown-it-py[plugins]**, **pydantic**, **jinja2**, **pyyaml**.
- Extra `[pdf]`: **playwright**. Chromium is installed apart, once per machine.
- Dev: **ruff**, **mypy** (strict), **pytest**, **pre-commit**, **tox** + **tox-uv**, in
  PEP 735 groups `lint` / `type` / `test` / `dev`.
- tox builds every env from `uv.lock` and tests the built wheel. Lock upgrades go in
  their own PR.
- PDF tests carry the pytest marker `pdf`; macOS CI runs `-m "not pdf"`.
- Why each choice, CI details and release steps: `CONTRIBUTING.md`.

## Available commands

```bash
uv sync                                    # installs deps (project + dev group) and creates/syncs the .venv
uv run playwright install chromium         # one-time per machine: the browser render_pdf() drives
uv run playwright install --list           # where Chromium is installed, and for which Playwright version
uv build                                   # generates wheel + sdist in dist/
uv run python -c "import resumedown"   # sanity-checks that the package imports

uv run pre-commit install                  # one-time per clone: wires up the git commit hook
uv run pre-commit run --all-files          # run ruff check/format + mypy against the whole repo

uv run ruff check .                        # lint
uv run mypy src tests                      # type-check (strict) — src and tests both, kept in sync with pre-commit/tox
uv run pytest                              # run tests
uv run pytest --cov=resumedown --cov-report=term-missing tests/ # coverage
uv run tox -p                              # run the full matrix (py311/py312/py313/py314/lint/type) in parallel, local dev only (CI runs it sequentially, see CONTRIBUTING.md)
```
