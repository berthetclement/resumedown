from collections.abc import Callable, Iterator
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from resumedown.models.resume_model import Resume
from resumedown.render.renderer_pdf import _PAGED_FINISHED, _PAGED_HOOK, _PAGED_TIMEOUT_MS
from resumedown.render.server import local_server
from resumedown.template.default_resume import DEFAULT_RESUME
from resumedown.template.markdown_writer import _write_model_to_markdown

# Playwright is optional ([pdf]): imported for mypy only, never at run time
# It's to avoid to import playwright for every test who don't need it
# A test who needs playwright imports it directly
if TYPE_CHECKING:
    from playwright.sync_api import Page


# Instance of Pydantic base model
@pytest.fixture
def default_resume() -> Resume:
    return DEFAULT_RESUME.model_copy(deep=True)


# Markdown file parse to str
@pytest.fixture
def default_markdown_resume_content(tmp_path: Path, default_resume: Resume) -> str:
    name_file = "test_resume.md"
    _write_model_to_markdown(default_resume, tmp_path / name_file)
    return (tmp_path / name_file).read_text(encoding="utf-8")


# TODO: temporary. Once _html_to_pdf is split, tests use renderer_pdf._paged_page
# instead (todo.md "Refactor").
@pytest.fixture
def paged_page() -> Iterator[Callable[[Path], "Page"]]:
    """Open an HTML resume in Chromium, served over HTTP, once paged.js has paginated it.

    Yields a function: each test passes its own HTML. Everything opened (servers,
    browser, Playwright) is closed when the test ends, pass or fail.
    """
    from playwright.sync_api import sync_playwright

    with ExitStack() as stack:
        playwright = stack.enter_context(sync_playwright())
        browser = playwright.chromium.launch()

        # close the browser when the test ends
        # equivalent to browser.close after "yield"
        stack.callback(browser.close)

        def open_page(html_path: Path) -> "Page":
            base_url = stack.enter_context(local_server(html_path.parent))
            page = browser.new_page()
            page.add_init_script(_PAGED_HOOK)
            page.goto(f"{base_url}/{html_path.name}")
            page.wait_for_function(_PAGED_FINISHED, timeout=_PAGED_TIMEOUT_MS)
            # a blank page cannot pass: pagination ran
            assert page.eval_on_selector_all(".pagedjs_page", "e => e.length") > 0
            return page

        yield open_page
