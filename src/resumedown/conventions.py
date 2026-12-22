"""
The contract between the Markdown, the model and the CSS
"""

# Pydantic model field metadata keys
CUSTOM_FIELD = "markdown"


# Conventions for Markdown headers
HEADING_MARKERS = {1: "#", 2: "##", 3: "###", 4: "####"}

# Font awesome model field metadata keys
FONT_AWESOME_FIELD = "font_awesome"


# Heading levels for Markdown sections and entries
def heading_marker(level: object) -> str | None:
    """Markdown markup for a heading level read from `json_schema_extra`.

    pydantic types that metadata as arbitrary JSON, so the value arrives
    untyped; anything outside `HEADING_MARKERS` means "not a heading".
    """
    if type(level) is not int:
        return None
    return HEADING_MARKERS.get(level)


SECTION_TITLE_LEVEL = 2  # `##` — see the heading table in .claude/rules/conventions.md
ENTRY_HEADING_LEVEL = 3  # `###` — opens an .entry box

# CSS class set on the <div> wrapping each entry (see render/entries.py)
ENTRY_CLASS = "entry"

# Conventions for Markdown blocks
PARAGRAPH_BREAK = "\n\n"  # between blocks inside a section
SECTION_BREAK = "\n\n\n"  # between sections — two blank lines


def join_blocks(blocks: list[str], separator: str = PARAGRAPH_BREAK) -> str:
    """Join Markdown blocks, separated by one blank line unless told otherwise."""
    return separator.join(blocks)


# MarkdownIt plugins values

# container_plugin
CONTAINER_NAME = "section"
FENCE_MARKER = ":::"
FENCE_OPEN = f"{FENCE_MARKER} {CONTAINER_NAME}"
FENCE_CLOSE = FENCE_MARKER


# attrs_block_plugin (id name and optional CSS class)
def attrs_section_builder(section_id: str, css_class: str | None) -> str:
    # don't forget the space to separate the id from the class
    start_with_section_id = f"{{#{section_id} "

    strict_section_id = f"{{#{section_id}}}"
    if css_class is None:
        return strict_section_id
    return f"{start_with_section_id}.{css_class}}}"


# FOLDER NAMES FOR ASSETS
ASSETS_FOLDER_NAME = "resumedown_files"
ASSET_CSS_USER_FILE_NAME = "theme.css"
ASSET_CSS_BUILTIN_FILE_NAME = "resume.css"
ASSET_JS_BUILTIN_FILE_NAME = "paged.polyfill.min.js"
ASSET_PHOTO_FILE_NAME = "photo.svg"
ASSET_FONT_AWESOME_FOLDER_NAME = "fontawesome"

# not Path objects so they do not depend on the OS path separator
PATH_CSS_BUILTIN = ASSETS_FOLDER_NAME + "/" + ASSET_CSS_BUILTIN_FILE_NAME
PATH_JS_BUILTIN = ASSETS_FOLDER_NAME + "/" + ASSET_JS_BUILTIN_FILE_NAME
PATH_PHOTO = ASSETS_FOLDER_NAME + "/" + ASSET_PHOTO_FILE_NAME
PATH_FILE_YAML_CSS = ASSETS_FOLDER_NAME + "/" + ASSET_CSS_USER_FILE_NAME
PATH_FONT_AWESOME_CSS_BUILTIN = ASSETS_FOLDER_NAME + "/" + ASSET_FONT_AWESOME_FOLDER_NAME + "/css/all.min.css"


# Default name of the Markdown file init_resume() creates
INIT_RESUME_FILE_NAME = "resume.md"
