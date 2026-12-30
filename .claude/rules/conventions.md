---
paths:
  - "src/resumedown/**"
  - "tests/**"
---

# Conventions: Markdown, model and CSS

The contract between the generated Markdown, the pydantic model and the stylesheet.

- Executable form: `src/resumedown/conventions.py`.
  - Leaf module, imports nothing. Read by `models/`, `template/` and `render/`, so the
    writer and the parser cannot drift apart.
  - Pure functions about the format only. Anything needing `FieldInfo`, `BaseModel`,
    `Token` or a `Path` goes in `template/` or `render/`.

## Heading levels: exactly four

| Level | Meaning | Where it comes from |
|---|---|---|
| `#` | document title (the person's name) | `MarkdownH1` hint on `Main.user_name` |
| `##` | section title (`Contact Information`) | `Field(title=...)` on the `Resume` field |
| `###` | entry title, **opens an `.entry` box** | `MarkdownH3` hint on the entry's first field (`Entry.title`, `TitledEntry.title`, `Main.title_position`) |
| `####` | entry subtitle, **anchors the metadata lines** | `MarkdownH4` hint on `Entry.subtitle`, nowhere else |

- `main`: no `Field(title=...)`, so no `##`. Only section with the `#`. No special case
  in code.
- `####`: only inside an entry, right after its `###`. Opens nothing (`wrap_entries()`
  reacts to `h3` alone). Fixed point the metadata selectors count from.

## Section markup

```markdown
{#experiences}

::: section

## Work Experience

### Consultant Data Scientist

#### Acme Corp

Paris, France

2021

2022

- Led the R package chain.
- Released to CRAN.

:::
```

- One `::: section` per `Resume` field, `id` = field name.
- Line order inside an entry is fixed: see "Entry field order".
- One field = one block:
  - list field: `- item` lines joined by a single newline, in one block
  - field with a heading hint: that heading
  - any other field: one bare line
- No optional field: `_write_model_to_markdown` has no `None` branch. An unset
  optional would write the string "None".
- `{#id}`: on its own line, **before** the block it targets.
  - Trailing form (`## Title {#id}`) does not work with `attrs_block_plugin`.
  - Binds to the next block of any kind; blank lines change nothing (measured). A
    stray attrs line silently decorates whatever follows.
  - Optional icon class: `{#experiences .fa-suitcase}` gives
    `<div id="experiences" class="fa-suitcase section">`; `.section h2::before` reads
    the `--fa` variable that Font Awesome sets on that class.
  - Only `attrs_section_builder()` (`conventions.py`) writes this line: it owns the
    `{`, `#`, `.`, `}`. The class comes from the field's
    `json_schema_extra={FONT_AWESOME_FIELD: "fa-..."}`, stored without the dot.
  - Invalid syntax (`.a.b`, a space in the id) renders as a plain `<p>`, silently.
- The container wraps the whole section, heading included: every direct child of a
  CSS Grid is its own item, so heading and content must move as one.
- Separators: one blank line between blocks, two between sections.
  - One is load-bearing: CommonMark merges adjacent lines into one `<p>`.
  - Two is ergonomics: shows where a section ends in a hand-edited file.
  - Only `join_blocks()` writes them (`PARAGRAPH_BREAK`, `SECTION_BREAK`). A value
    carrying its own separator is the bug that function prevents.

## Entry boxes

- `wrap_entries()` (`render/entries.py`) opens `<div class="entry">` at every `###`
  inside a `::: section`. Closes at the next `###` or at the container end.
- Level is absolute (`h3`). Relative heuristics broke on titled sections.
- No `###`, no entry (`contact`, `skills`, `disclaimer`). Correct, not a gap.
- `main`'s `###` (job headline) makes an entry too. Intended: mirrors pagedown's
  `--section-divs`; `break-inside: avoid` keeps the headline with its paragraph.
- Why a box: `break-inside: avoid` needs an element; metadata selectors must count
  within one entry, not the whole section.
- Rejected: nested `::: entry` containers.
  - Same HTML (checked), but one `::: entry` / `:::` pair per job.
  - The outer fence must then be longer (`:::: section`).
  - A forgotten fence silently loses `break-inside: avoid`, visible only in the PDF.

## Entry models: three shapes, fixed arity

| | `BriefEntry` | `TitledEntry` | `Entry` |
|---|---|---|---|
| sections | `contact`, `skills`, `disclaimer` | `languages` | `experiences`, `education`, `personal_projects` |
| emits `###` | no | yes | yes |
| emits `####` | no | no | yes |
| `.entry` box | no | yes | yes |

- `BriefEntry`: free content under its `##`. No `###`, so no entry and no positional
  contract (same as a hand-written plain list).
- `TitledEntry` (and `main`): no `####`, so its paragraph is prose, not metadata. The
  stylesheet knows it without knowing the section.
- Three classes, not one with optional fields:
  - selectors count what is present after the `<h4>`
  - missing trailing field: harmless
  - missing middle field: everything after shifts by one slot, no error, no failing
    test, visible only on the page
- Empty value = hole too: `""` writes an empty block, CommonMark emits no `<p>`, the
  next line moves up (measured).
  - A default of `""` is forbidden by the all-fields-required test.
  - An explicit `location=""` is not checked.
- New entry class:
  - its fields are a **prefix** of "Entry field order": optional by truncation, never
    by holes
  - metadata starts with the `####` subtitle; lines with no `<h4>` before are prose
  - `description` as `str` counts as a `<p>`; as a list it renders `<ul>`, outside the
    count

## Entry field order

- Position is meaning. A model's field declaration order is a public contract.
- Reordering restyles the wrong thing; neither mypy nor a presence test notices.
- Same contract as pagedown (`ps[0]` place, `ps[1]` location, `ps[2]` date), written
  down here and pinned by a test.

| Order | Field | Element | Selector |
|---|---|---|---|
| 1 | `title` | `<h3>` | `.entry > h3` |
| 2 | `subtitle` | `<h4>` | `.entry > h4` |
| 3 | `location` | `<p>` | `.entry > h4 + p` |
| 4 | `start_date` | `<p>` | `.entry > h4 + p + p` |
| 5 | `end_date` | `<p>` | `.entry > h4 + p + p + p` |
| 6 | `description` | `<ul><li>` | `.entry > ul > li` |

- `description` as a plain `str`: a fourth `<p>` (`.entry > h4 + p + p + p + p`).
- Location icon: `.entry:has(> h4) > p:nth-child(3)::before`, so `location` must stay
  the 3rd child. A `+` selector loses its `::before` in paged.js (skill `resume-stylesheet`).
- Never `p:nth-of-type(n)` from the entry start: cannot tell metadata from prose (made a
  `TitledEntry` paragraph bold once).
- Keep the child combinator: `.entry > h4`, not `.entry h4`. Nothing nested (a loose
  list item is `<li><p>`) can enter the chain; the user hand-edits the file.
- The order test must **not** derive from the model: write the expected sequence out.
  Presence tests do iterate `model_fields`.

## Heading hints

- Data shown as a heading: `Annotated` + `Field(json_schema_extra=...)`, via
  `MarkdownH1` / `MarkdownH3` / `MarkdownH4` (`models/resume_model.py`).
  - Never bare `Field(..., markdown=...)`: deprecated in pydantic v2, removed in v3.
  - Stored value: the level as an `int`, never the markup. `heading_marker()` alone
    turns it into `#`..`####` and rejects anything else.
- Labels (section titles): `Field(title=...)`, read via `model_fields[name].title`. The
  `##` never comes from an `Annotated` hint; there is no `MarkdownH2`.
- Rule: `Field(title=...)` is shared by every instance, so it holds a label only.
  Anything that varies per resume is data, in a field.

## Frontmatter

- Optional YAML block. Only `css` is read: one path or a list, relative to the `.md`.
- Other keys ignored: room for the user's own metadata. Closing the block would make
  every future key a breaking change.
- Raises only if: the block is not a mapping; `css` is not a string or a list.
- `js` is not read, on purpose:
  - no current need
  - a script configuring paged.js (`window.PagedConfig`) must load before the polyfill,
    others after: needs its own design
  - to instrument a render, use Playwright's `add_init_script`

## Assets and the rendered page

- `render_resume(md_path)` writes `md_path.with_suffix(".html")` next to the `.md` and
  returns it. No output-path argument: every `href`/`src` is relative to the HTML file.
  `render_pdf()` follows the same rule.
- `init_resume(path)`: one folder per resume (like `rmarkdown::draft(create_dir = TRUE)`).
  - `init_resume("cvs/jane")` writes `cvs/jane/jane.md` and `cvs/jane/resumedown_files/`;
    a trailing `.md` is dropped.
  - `path` exists, even empty: `FileExistsError` before writing anything.
  - No `force`: a customised `theme.css` is never touched. Start over = delete by hand.
  - The page never points into the installed package.
- Load order, fixed by the renderer. Each stylesheet can override the ones before it:
  1. `resumedown_files/fontawesome/css/all.min.css` (third-party icons)
  2. `resumedown_files/resume.css` (the layout: can restyle icons)
  3. frontmatter `css` entries, in order (a user theme overrides everything above)
  4. `resumedown_files/paged.polyfill.min.js`, the only script, last in `<body>`

## CSS and layout choices

- Every section div has its `id` and `class="section"`: `#contact h2` and
  `#experiences h2` are styled independently; `#experiences .entry > h4` targets one
  job's subtitle.
- Sidebar = `#contact` + `#skills` only, written **before** `#main` (field order of
  `Resume`). paged.js breaks in DOM order: a sidebar after `#main` that does not fit
  drags the main column to page 2. Same as pagedown.
- Sidebar taller than page 1: known limit, no automatic fix. The README says how to
  save lines.
- No bullets in the sidebar (as pagedown): a skill line is a label; a marker costs
  indent in a narrow column. Users add them back in `theme.css`.
- End date above start date in the gutter: entries run most-recent-first. The model
  keeps start then end; the CSS places them.
- Disclaimer (`#disclaimer`): bottom of the sidebar, on the last page.
  - Last field of `Resume`, so last in the DOM, so on the last page.
  - `position: absolute; bottom: 0; right: 0`, against `.pagedjs_page_content`; same
    width and paddings as `#contact` / `#skills`.
  - No `Field(title=...)`, so no `##` (as `main`).
  - Absolute reserves no space: it can cover a sidebar that reaches the page bottom.
  - No flag to turn it off: the user deletes its whole block from the `.md`.
  - The date is written once by `init_resume` ("Created on"). It goes stale after
    later edits: accepted for now.
- Photo: very first block of `#contact`, above the `##` (the writer emits it first).
  Placeholder `photo.svg` shipped in `resumedown_files/`, sized 35mm in `resume.css`.
