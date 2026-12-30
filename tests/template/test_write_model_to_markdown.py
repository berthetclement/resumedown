from itertools import pairwise
from pathlib import Path

from resumedown.models.constants import (
    CONTACT_SECTION_TITLE,
    EDUCATION_SECTION_TITLE,
    EXPERIENCES_SECTION_TITLE,
    LANGUAGES_SECTION_TITLE,
    PERSONAL_PROJECTS_SECTION_TITLE,
    SKILLS_SECTION_TITLE,
)
from resumedown.models.resume_model import Resume
from resumedown.template.markdown_writer import _write_model_to_markdown

"""Pin the Markdown contract that `_write_model_to_markdown` produces.

These tests check *structure*, not prose: which heading level a field becomes, what
wraps a section, in which order an entry's lines appear. The contract is the one in
.claude/rules/conventions.md — the stylesheet addresses these elements by level and by
position, so a silent change here breaks the CSS with nothing else failing.

The library ships a single resume shape (`DEFAULT_RESUME`), so these tests describe
that shape.

Presence assertions derive from the model, so they survive formatting changes.
Structure assertions are written out literally — derived ones would follow the code
and assert nothing.
"""


# ----helper track Pydantic "section" tag with ("{#id}")


# section id contains the field name, and optionally a font awesome class. The CSS addresses the section
def _find_id_in_section(lines: list[str], section_name: str) -> int:
    """Find the line number of the section id tag (equal or start with):
    - strictly equal to `section_name`
    - or starting by `section_name` + a space (currently we found only a font awesome class,
    but the syntax allows more)"""
    for i, line in enumerate(lines):
        if line == f"{{#{section_name}}}" or line.startswith(f"{{#{section_name} "):
            return i

    raise ValueError(f"Section {section_name} not found in Markdown content")


def _find_next_section(lines: list[str], start: int) -> int:
    for i in range(start + 1, len(lines)):
        if lines[i].startswith("{#"):
            return i

    return len(lines)


def _section_lines(content: str, section_name: str) -> list[str]:
    """Lines from section {#section_name}, until the next."""
    lines = content.splitlines()
    start = _find_id_in_section(lines, section_name)
    end = _find_next_section(lines, start)
    return lines[start:end]


# ----helper track plain text content
def _is_plain_text(line: str) -> bool:
    """A line that would merge into the previous paragraph — not a heading, bullet or fence."""
    return bool(line) and not line.startswith(("#", "- ", ":::", "{#"))


def test_write_model_to_markdown_creates_a_file(tmp_path: Path, default_resume: Resume) -> None:
    # given
    md_path = tmp_path / "resume.md"

    # when
    _write_model_to_markdown(default_resume, md_path)

    # then
    assert md_path.exists()
    assert md_path.read_text(encoding="utf-8").startswith("---\n# Optional:")


# test building section according to Pydantic fields
def test_each_field_gets_its_own_section(default_markdown_resume_content: str) -> None:
    # then
    lines = default_markdown_resume_content.splitlines()

    for field_name in Resume.model_fields:
        section = _section_lines(default_markdown_resume_content, field_name)
        content = [line for line in section if line]

        assert content[1] == "::: section"
        assert content.count(":::") == 1

    assert lines.count("::: section") == len(Resume.model_fields)


# The sidebar sections must come before main: paged.js breaks at one point in DOM order
def test_sidebar_sections_come_before_main(default_markdown_resume_content: str) -> None:
    # then — written out literally, a derived order would follow any reordering
    ids = [line for line in default_markdown_resume_content.splitlines() if line.startswith("{#")]
    assert ids == [
        "{#contact}",
        "{#skills}",
        "{#main}",
        "{#experiences .fa-suitcase}",
        "{#education .fa-graduation-cap}",
        "{#personal_projects .fa-laptop-code}",
        "{#languages .fa-globe}",
        "{#disclaimer}",
    ]


# the photo tops the sidebar, above the "##" title (pagedown: first line of the aside)
def test_contact_photo_comes_before_the_section_title(default_markdown_resume_content: str) -> None:
    # given
    section = _section_lines(default_markdown_resume_content, "contact")
    photo = "![](resumedown_files/photo.svg)"

    # then
    title_index = next(i for i, line in enumerate(section) if line.startswith("## "))
    assert photo in section
    assert section.index(photo) < title_index


# test title field parameter construction by Pydantic
def test_section_title_comes_from_field_title(default_markdown_resume_content: str) -> None:
    # then
    lines = default_markdown_resume_content.splitlines()

    assert f"## {CONTACT_SECTION_TITLE}" in lines
    assert f"## {SKILLS_SECTION_TITLE}" in lines
    assert f"## {EXPERIENCES_SECTION_TITLE}" in lines
    assert f"## {EDUCATION_SECTION_TITLE}" in lines
    assert f"## {PERSONAL_PROJECTS_SECTION_TITLE}" in lines
    assert f"## {LANGUAGES_SECTION_TITLE}" in lines


def test_main_has_no_section_title(default_markdown_resume_content: str) -> None:
    # then — main's heading is the h1 name, by design
    assert not [line for line in _section_lines(default_markdown_resume_content, "main") if line.startswith("## ")]


def test_disclaimer_has_no_section_title(default_markdown_resume_content: str) -> None:
    # As main's section,  no Field title is provided
    assert not [
        line for line in _section_lines(default_markdown_resume_content, "disclaimer") if line.startswith("## ")
    ]


# test json_extra_field drive well levels contructions by Pydantic
# One assertion per class that declares a hint, not per section
def test_heading_hint_drives_the_level(default_resume: Resume, default_markdown_resume_content: str) -> None:
    # then
    lines = default_markdown_resume_content.splitlines()

    # Main class
    assert f"# {default_resume.main.user_name}" in lines  # MarkdownH1
    assert f"### {default_resume.main.title_position}" in lines  # MarkdownH3

    # Entry class
    assert f"### {default_resume.experiences[0].title}" in lines  # MarkdownH3
    assert f"#### {default_resume.experiences[0].subtitle}" in lines  # MarkdownH4

    # TitledEntry class
    assert f"### {default_resume.languages[0].title}" in lines  # MarkdownH3


# BriefEntry declares no heading hint — its sections must stay entry-free
def test_brief_entry_sections_emit_no_entry_heading(default_markdown_resume_content: str) -> None:
    """Add a `MarkdownH3` field to `BriefEntry` and contact/skills become entries,
    styled by position like a job. See .claude/rules/conventions.md "Entry models".
    """
    brief_entry_names = ("contact", "skills", "disclaimer")
    for section_name in brief_entry_names:
        section = _section_lines(default_markdown_resume_content, section_name)
        assert not [line for line in section if line.startswith("### ")], section


# test blank lines necessary for Markdown plugin to not disturbing CommonMark rules
def test_fields_are_separated_by_blank_lines(default_markdown_resume_content: str) -> None:
    # then — only two consecutive plain-text lines merge into a single <p>, and no
    # stylesheet can split them again. Headings and bullets interrupt paragraphs.
    for field_name in Resume.model_fields:
        body = _section_lines(default_markdown_resume_content, field_name)

        for previous, current in pairwise(body):
            assert not (_is_plain_text(previous) and _is_plain_text(current)), (
                f"{field_name}: {previous!r} then {current!r} would merge into one paragraph"
            )


def test_generated_markdown_is_evenly_spaced(default_markdown_resume_content: str) -> None:
    """no two non-empty lines touch, except bullets of one list"""
    for field_name in Resume.model_fields:
        body = _section_lines(default_markdown_resume_content, field_name)

        for previous, current in pairwise(body):
            if previous and current:
                assert previous.startswith("- ") and current.startswith("- "), (
                    f"{field_name}: {previous!r} then {current!r} are non-empty lines"
                )


# "Entry" is a type ofsection who need a strict positioning to be used then by CSS
def test_experience_fields_appear_in_the_imposed_order(
    default_resume: Resume, default_markdown_resume_content: str
) -> None:
    """The order is the contract — CSS addresses these lines by position."""
    # given
    entry = default_resume.experiences[0]
    section = _section_lines(default_markdown_resume_content, "experiences")

    # then
    expected = [
        f"### {entry.title}",
        f"#### {entry.subtitle}",
        entry.location,
        entry.start_date,
        entry.end_date,
    ]
    positions = [section.index(line) for line in expected]

    assert positions == sorted(positions)

    # field "description" is at the end
    assert section.index(f"- {entry.description[0]}") > positions[-1]


def test_every_model_value_reaches_the_file(default_resume: Resume, default_markdown_resume_content: str) -> None:
    """Every model value appears in the text of its own section of the .md."""
    for field_name in Resume.model_fields:
        body = "\n".join(_section_lines(default_markdown_resume_content, field_name))

        section_value = getattr(default_resume, field_name)
        items = section_value if isinstance(section_value, list) else [section_value]

        for item in items:
            for value in item.model_dump().values():
                for leaf in value if isinstance(value, list) else [value]:
                    assert str(leaf) in body, f"{field_name}: {leaf!r} is missing"
