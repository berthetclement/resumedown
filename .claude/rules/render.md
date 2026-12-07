---
paths:
  - "src/resumedown/render/**"
  - "tests/render/**"
---

# Rendering: HTML, PDF, preview

## Parsing

- Rendering never parses the edited Markdown back into a model: it walks the token
  stream, like pagedown/Pandoc. pydantic is used only on the way out.
- `MarkdownIt` setup: `.use(front_matter_plugin).use(attrs_block_plugin)
  .use(container_plugin, CONTAINER_NAME)`.
  - `CONTAINER_NAME` drives the fence keyword (`::: section`), the token types
    (`container_section_open` / `_close`) and the CSS class. Shared, never retyped.
  - The closing fence carries markers only (the name is forbidden there), so the open
    and close constants are asymmetric on purpose.
- Template: `render/templates/resume.html.j2`, loaded via `PackageLoader`. hatchling
  ships non-`.py` files under `src/resumedown/` in the wheel automatically.

## `render_pdf(md_path)` (`render/renderer_pdf.py`)

- Writes `md_path.with_suffix(".pdf")`.
- Contract: **a paginated PDF or an exception, never a blank PDF**. `page.pdf()`
  prints a page paged.js never touched, with no error.
- Steps, in order:
  1. `importlib.util.find_spec("playwright")` first. Missing: `ImportError` naming
     `resumedown[pdf]`. Playwright is imported inside the function only, so
     `import resumedown` works on the base install.
  2. `render_resume(md_path)`, always: checks the `.md`; an HTML left from an earlier
     render could lag behind the edited file.
  3. `resumedown_files/` next to the `.md`, else `NotADirectoryError` (not a timeout
     later).
  4. `_html_to_pdf()`, private, trusts its caller:
     - serves the folder with `local_server()` (`render/server.py`: `127.0.0.1`, port 0,
       stopped on exit even on error)
     - never `file://`: paged.js re-fetches stylesheets over XHR, Chromium blocks it
       there, pagination never runs
     - Playwright's bundled Chromium, no `channel=` (a bare Ubuntu has no Chrome)
     - waits for paged.js itself: an init script sets `window.PagedConfig.after`,
       registered **before** `goto()` (the polyfill reads its config once, on load)
     - no fixed sleep, no `networkidle`
     - timeout (`_PAGED_TIMEOUT_MS`): `RuntimeError` carrying the page's JS errors
- When the user sees a failure:
  - Python side (steps 1 to 3): at once.
  - In the page (JS error, paged.js broken or missing): only at the timeout, 30 s.
    Python cannot see paged.js fail, only the "done" signal never arriving.
  - A JS error alone fails nothing: the page may still paginate, and its PDF is
    right. Errors (`pageerror`: uncaught exceptions only, not 404s or
    `console.error`) only explain a timeout.
     - `print_background=True` (the sidebar band is a CSS background) and
       `prefer_css_page_size=True` (`@page` sets the format): both load-bearing

## `preview_resume(md_path)` (`render/server.py`)

- Renders the HTML, serves its folder with `local_server()`, opens it with
  `webbrowser`, then **returns the page URL at once**.
- Non-blocking on purpose: a version blocking on `input()` raised `EOFError` in the
  VS Code REPL (no stdin) and stopped the server before the page loaded.
- The server runs in a daemon thread: the edit / `render_resume()` / refresh loop stays
  free.
- One preview at a time: module-level `ExitStack` `_PREVIEW`.
  - Each call `close()`s the previous one before entering the new `local_server()`.
  - `stop_preview()` is that same `close()`. Quitting Python stops it too.
- Interactive use only: a script exits, and its server with it.
- Missing `resumedown_files/`: `NotADirectoryError`, like `render_pdf`.
- Tests never open a browser: monkeypatch `webbrowser.open`, read the page with
  `urlopen`, call `stop_preview()` in a `finally` (`_PREVIEW` is shared state).
