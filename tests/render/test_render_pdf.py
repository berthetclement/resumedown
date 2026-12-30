import re
import sys
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

from resumedown.conventions import ASSETS_FOLDER_NAME
from resumedown.render import renderer_pdf
from resumedown.render.renderer_pdf import _html_to_pdf, render_pdf
from resumedown.template.markdown_writer import init_resume

# check conftest.py for more details if needed
if TYPE_CHECKING:
    from playwright.sync_api import Page


# no need ["pdf"] extra lib installed
def test_render_pdf_raise_md_not_found(tmp_path: Path) -> None:
    # given
    md_path = tmp_path / "nothing.md"

    # then
    with pytest.raises(FileNotFoundError, match=re.escape(f"{md_path} does not exist or is not a file")):
        render_pdf(md_path)


def test_render_pdf_import_lib_not_found(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # given
    monkeypatch.setitem(sys.modules, "playwright", None)

    # then
    with pytest.raises(ImportError, match=re.escape("render_pdf needs the [pdf] extra: pip install resumedown[pdf]")):
        render_pdf(tmp_path / "nothing.md")


def test_render_pdf_with_no_asset_folder(tmp_path: Path) -> None:
    # given
    md_file = tmp_path / "empty.md"
    md_file.write_text("empty")

    # then
    with pytest.raises(
        NotADirectoryError,
        match=re.escape(f"{md_file.parent / ASSETS_FOLDER_NAME} not found: run init_resume() first"),
    ):
        render_pdf(md_file)


# test html to pdf processing
@pytest.mark.pdf
def test_html_to_pdf_timeout_reports_page_errors(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # given
    monkeypatch.setattr(renderer_pdf, "_PAGED_TIMEOUT_MS", 500)

    # 'throw' raise an error for javascript with type 'Error'
    html_content_test = "<script>throw new Error('test')</script>"
    html_path = tmp_path / "error.html"

    html_path.write_text(html_content_test, encoding="utf-8")

    # then
    with pytest.raises(RuntimeError, match=re.escape("Java Script report 'pageerror': test")):
        _html_to_pdf(html_path)


@pytest.mark.pdf
@pytest.mark.parametrize("as_input", [str, Path])
def test_render_pdf_writes_pdf_next_to_md(tmp_path: Path, as_input: Callable[[Path], str | Path]) -> None:
    # given
    test_path = tmp_path / "test_render_pdf"
    md_path = init_resume(path=test_path)

    # when
    output_pdf_path = render_pdf(as_input(md_path))

    # then
    assert output_pdf_path == md_path.with_suffix(".pdf")
    assert output_pdf_path.read_bytes().startswith(b"%PDF")


@pytest.mark.pdf
def test_sidebar_starts_level_with_main_on_page_one(tmp_path: Path, paged_page: Callable[[Path], "Page"]) -> None:
    """The sidebar sits at the top of page 1, not pushed below the header (#31)."""
    from resumedown.render.renderer import render_resume

    # given
    md_path = init_resume(path=tmp_path / "sidebar")
    html_path = render_resume(md_path)

    # when
    page = paged_page(html_path)

    # then
    contact_top = page.locator('[data-id="contact"]').first.bounding_box()
    main_top = page.locator('[data-id="main"]').first.bounding_box()
    assert contact_top is not None
    assert main_top is not None

    # same top, within 1 px: the sidebar is at the top of the page
    assert abs(contact_top["y"] - main_top["y"]) < 1


@pytest.mark.pdf
def test_fontawesome_icons_render_correctly(tmp_path: Path, paged_page: Callable[[Path], "Page"]) -> None:
    """Test that Font Awesome icons are loads correctly by Chromium"""
    from resumedown.render.renderer import render_resume

    # given
    md_path = init_resume(path=tmp_path / "test_fontawesome")
    fa_icone = '<i class="fa-brands fa-github"></i>'
    md_path.write_text(f"# Resume\n\nSome text.\n\n# Font Awesome\n\n{fa_icone}", encoding="utf-8")
    html_path = render_resume(md_path)

    # when
    page = paged_page(html_path)

    # then
    statuses = page.evaluate(
        """async () => {await document.fonts.ready;
        return [...document.fonts]
        .filter(f => f.family.replace(/["']/g, '') === 'Font Awesome 7 Brands')
        .map(f => f.status);}"""
    )
    assert statuses == ["loaded"]


@pytest.mark.pdf
def test_fontawesome_fa_icons_survive_to_pagedjs_transform(
    tmp_path: Path, paged_page: Callable[[Path], "Page"]
) -> None:
    """Test that Font Awesome icons values survive the paged.js transform"""
    from resumedown.render.renderer import render_resume

    # given
    md_path = init_resume(path=tmp_path / "test_fontawesome_values")
    html_path = render_resume(md_path)

    # when
    page = paged_page(html_path)

    # then
    fa_suitcase_code = '"\uf0f2"'
    fa_location_code = '"\uf3c5"'

    icons = page.evaluate(
        """() => [
        getComputedStyle(document.querySelector('#experiences h2'), '::before').content,
        getComputedStyle(document.querySelector('.entry:has(> h4) > p:nth-child(3)'), '::before').content,
        ]"""
    )
    assert icons == [fa_suitcase_code, fa_location_code]


@pytest.mark.pdf
def test_disclaimer_is_in_bottom_of_aside_page_one(tmp_path: Path, paged_page: Callable[[Path], "Page"]) -> None:
    """Test that "disclaimer" section is correctly pagined by Chromium (only with one page).
    Compare pixel coordinates (coordinates for x or y dont start at 0 cause they are dimensions of content page).
    """
    from resumedown.render.renderer import render_resume

    # given
    md_path = init_resume(path=tmp_path / "test_disclaimer")
    disclaimer_section_content = "{#disclaimer}\n\n::: section\n\n- Built with [**resumedown**](https://github.com/berthetclement/resumedown)\n\n:::"
    md_path.write_text(
        f"# Resume\n\nSome text.\n\n# Other header\n\n Some text.\n\n{disclaimer_section_content}", encoding="utf-8"
    )
    html_path = render_resume(md_path)

    # when
    page = paged_page(html_path)

    # then
    assert page.locator(".pagedjs_page").count() == 1
    disclaimer = page.locator('[data-id="disclaimer"]').first.bounding_box()
    all_page = page.locator(".pagedjs_page_content").first.bounding_box()
    assert disclaimer is not None
    assert all_page is not None

    # "disclaimer" is on bottom of the page
    assert disclaimer["y"] > all_page["y"]
    assert disclaimer["y"] == pytest.approx(all_page["height"] + all_page["y"] - disclaimer["height"], abs=1)

    # "disclaimer" is at right of the page, in the sidebar
    assert disclaimer["x"] == pytest.approx(all_page["width"] + all_page["x"] - disclaimer["width"], abs=1)
