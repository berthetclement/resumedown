# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


## [Unreleased]
### Added
- The starter resume has a photo slot at the top of the sidebar, with a placeholder
  `photo.svg` in `resumedown_files/` (#31).
- Python 3.14 support, tested on Linux, Windows and macOS (#27).
  - Python 3.15 is not supported yet: [PyYAML](https://pypi.org/project/PyYAML/) has no wheels for it (#28).
- Font Awesome Free 7.3.1 icons: write `<i class="fa-brands fa-github"></i>` in the `.md` (#35).
- Font Awesome icons in front of the main section titles (experiences, education,
  personal projects, languages), centred on the timeline (#38).
- A location icon before each entry's place; pick another one with `--location-icon`
  in `theme.css` (#38).
- New resumes end with a disclaimer at the bottom of the last page's sidebar: a
  "Built with resumedown" link and the creation date. Delete its block from the `.md`
  to remove it (#39).

### Changed
- Links are coloured, so they read as clickable in the PDF (#37).
- More room for the main column: the sidebar is narrower (58mm), and the sidebar,
  entry subtitles and bullet points use a smaller font (#37).
- New resumes start from a fuller example: Font Awesome icons and links (GitHub, X,
  website) in the contact block, skills grouped by domain, and a consistent career
  and education timeline (#37).
- The date column is back to 12mm, which leaves more room for the text: write
  short dates (`2021-09`), or widen `--date-width` in `theme.css` for "Sept. 2021".
  The gap between the dates and the text is wider (10mm) (#38).

### Fixed
- A long skills list no longer pushes the main column to page 2: new resumes
  write `#contact` and `#skills` before `#main`, with a compact skills list.
  A sidebar taller than page 1 is still a known limit (#31).
- Dates such as "Sept. 2021" no longer overflow their column: the
  default `--date-width` is now 18mm (#23).


## [0.1.0] - 2026-11-11
### Added
- `init_resume(path)` creates a resume folder with a starter `.md` and its
  assets (layout `resume.css`, an editable `theme.css`, paged.js).
- `render_resume(md_path)` renders the Markdown to HTML next to the `.md`.
- `preview_resume(md_path)` serves the page locally and opens it in the
  browser for an edit / render / refresh loop; `stop_preview()` stops it.
- `render_pdf(md_path)` produces a paginated PDF through Playwright and
  Chromium.
- Optional YAML frontmatter: `css` adds your own stylesheets after the layout.
