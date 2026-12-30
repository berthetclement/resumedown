from resumedown.models.resume_model import BriefEntry, Entry, Main, Resume, TitledEntry
from resumedown.template.constants import (
    CONTACT_DESCRIPTION,
    DESCRIPTION_MAIN_VALUE,
    DISCLAIMER,
    EDUCATION,
    EXPERIENCES,
    LANGUAGES,
    PERSONAL_PROJECTS,
    SKILLS_DESCRIPTION,
    TITLE_POSITION_VALUE,
    USER_NAME_VALUE,
)

DEFAULT_RESUME = Resume(
    main=Main(user_name=USER_NAME_VALUE, title_position=TITLE_POSITION_VALUE, description=DESCRIPTION_MAIN_VALUE),
    contact=BriefEntry(description=CONTACT_DESCRIPTION),
    skills=BriefEntry(description=SKILLS_DESCRIPTION),
    experiences=[Entry.model_validate(row) for row in EXPERIENCES],
    education=[Entry.model_validate(row) for row in EDUCATION],
    personal_projects=[Entry.model_validate(row) for row in PERSONAL_PROJECTS],
    languages=[TitledEntry.model_validate(row) for row in LANGUAGES],
    disclaimer=BriefEntry(description=DISCLAIMER),
)
