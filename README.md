# resumedown

[![PyPI](https://img.shields.io/pypi/v/resumedown)](https://pypi.org/project/resumedown/) [![Python](https://img.shields.io/pypi/pyversions/resumedown)](https://pypi.org/project/resumedown/) [![License](https://img.shields.io/pypi/l/resumedown)](https://github.com/berthetclement/resumedown/blob/main/LICENSE) [![CI](https://github.com/berthetclement/resumedown/actions/workflows/ci.yml/badge.svg)](https://github.com/berthetclement/resumedown/actions/workflows/ci.yml)

This library provides you a markdown template that you can personalize and customize to have a render as your own resume.

This library was created based on the `R` library [pagedown](https://github.com/rstudio/pagedown).

You have the choice to install the library with optional dependencies:
- Display the resume with your browser and print as PDF.
- Install the pdf extra to generate the PDF directly.

## Installation

```sh
pip install resumedown
```

To render the PDF directly, install the `pdf` extra, then `Chromium`.

```sh
pip install "resumedown[pdf]"
```

Playwright prints PDFs with Chromium only (see "Notes" below after an upgrade).

```sh
playwright install chromium
```

To try the development version (`main`, not released yet):

```sh
pip install "resumedown @ git+https://github.com/berthetclement/resumedown"
```

Usage:
- Initialisation creating a folder and all you need
- You can edit the markdown file (the template show you an example)
- Generate the rendering as html file
- View the html file in your browser

```python
from resumedown import init_resume, render_resume

# default: resume/resume.md
output_path = init_resume()

# generate the html output (resume/resume.html)
render_resume(output_path)
```

Most of time, you don't want only generate the html file but visualize it. You can use directly `preview_resume()` instead of `render_resume` after initialisation step.

```python
from resumedown import preview_resume

# generate html + displaying
preview_resume("resume/resume.md")
```

At this step you can print html page to PDF with your own browser (see "Notes" section below to have a better comprehension of rendering html page).

If you have installed optional dependencies `[pdf]`, you can directly render the markdown file into a pdf file.

```python
from resumedown import render_pdf

# generate the pdf output (near markdown file)
render_pdf("resume/resume.md")
```

See the documentation of `init_resume()` to initiate with your own name and own tree directory.

```python
help(init_resume)
```

## Customize your resume

The goal is creating your own resume from the template (the markdown file). We will see we can also customize the css. All files needed are provided inside a folder `resumedown_files` (`css`, `js` files) and a folder `fontawesome`.

Let's see these steps below.

`init_resume()` creates this folder:

```
resume
    │   resume.md                   # your resume: edit this file
    └───resumedown_files
        │   paged.polyfill.min.js   # pagination
        │   photo.svg               # placeholder photo: replace it with yours
        │   resume.css              # layout
        │   theme.css               # colours and fonts, yours to edit
        └───fontawesome
            ├───css
            │       all.min.css     # Font Awesome 7 free
            └───webfonts
                    fa-brands-400.woff2
                    fa-regular-400.woff2
                    fa-solid-900.woff2
                    fa-v4compatibility.woff2
```

Follow these steps to customize it to your needs:

1. Edit `resume.md` with your information.
2. Optional: to change colours and fonts, uncomment the `css` lines in the frontmatter
   of `resume.md`, then edit `resumedown_files/theme.css`.
3. Save, then run `render_resume()` to generate html page.
4. You can display html page with `preview_resume()` or directly use `render_pdf()`.

To use `fontawesome` icons (free), check https://fontawesome.com/icons.
Then you can provide html code inside your markdown resume (for example with discord icon).

```html
<i class="fa-brands fa-discord"></i>
```

The main section titles get an icon from their attribute line: `{#experiences .fa-suitcase}`.
Replace `fa-suitcase` with another Font Awesome solid icon class (for example `.fa-briefcase`),
or remove it (`{#experiences}`) for none.
The icon before each location is set by `--location-icon` in `theme.css`.

### Write short dates

The date column is 12mm wide: write short dates (`2021-09`, `2021`). For longer ones
("Sept. 2021"), widen `--date-width` in `theme.css`.

### The sidebar must fit on page 1

The right column holds `#contact` and `#skills`, and they come first in the file, before
`#main`. If they are taller than page 1, paged.js moves the rest of the page after
them, and the main column starts on page 2. There is no automatic fix for a sidebar
taller than one page. To save lines:

- put several skills on one line, under a bold group title (`**Tools**: Git, Docker`).
- write the skills as a list (`- item` lines), with no blank line between them.
- shrink the photo, or remove its line (`![](resumedown_files/photo.svg)`).
- remove the disclaimer, or shorten it: it sits at the bottom of the last page's
  sidebar, so on a one-page resume it can cover the end of your contact and skills
  (delete its whole `{#disclaimer}` block).

Replace `photo.svg` with your own image, or point the line at another file.

## Notes

### Viewing the HTML

Open the HTML through a local server, not by double-clicking it:
`paged.js` cannot paginate a page opened as `file://`.

That's why you have to use `preview_resume()` and if you are done with testing rendering, think to stop to serve with `stop_preview()`.

You can also if you want serve by yourself using:

```sh
python -m http.server --bind 127.0.0.1 --directory resume
```

Then browse to <http://127.0.0.1:8000/resume.html>, and stop the server with `Ctrl+C`.

### PDF: Chromium after an upgrade

Playwright prints PDFs with its own Chromium, and each Playwright release expects
a specific Chromium version. After upgrading `resumedown[pdf]`, install it again:

```sh
playwright install chromium
```

## Changelog
All changes and fixes made to the library are listed in the `CHANGELOG` file, organized by version.

See [CHANGELOG.md](https://github.com/berthetclement/resumedown/blob/main/CHANGELOG.md).
