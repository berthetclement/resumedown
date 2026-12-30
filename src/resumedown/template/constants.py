from datetime import datetime

from resumedown.conventions import ASSETS_FOLDER_NAME, PATH_FILE_YAML_CSS, PATH_PHOTO, join_blocks

# Constants for the resume builder template

# Main part
LAST_POSITION = "Lead Software Engineer"

USER_NAME_VALUE = "John Doe"
TITLE_POSITION_VALUE = LAST_POSITION
DESCRIPTION_MAIN_VALUE = "Experienced software engineer with a passion for developing innovative programs."

# Contact part
LINK_USER_NAME = "johndoe_test_cv"
EMAIL = "john.doe@example.com"
PHONE = "123-456-7890"
GITHUB = f"https://github.com/{LINK_USER_NAME}"
GITHUB_TEXT_LINK = LINK_USER_NAME
PERSONAL_WEBSITE = f"https://{LINK_USER_NAME}.com"
TWITTER = f"https://twitter.com/{LINK_USER_NAME}"
TWITTER_TEXT_LINK = LINK_USER_NAME

# - Font Awesome icons for contact information
FA_HTML_CODE_EMAIL = '<i class="fa-solid fa-envelope"></i>'
FA_HTML_CODE_PHONE = '<i class="fa-solid fa-phone"></i>'
FA_HTML_CODE_GITHUB = '<i class="fa-brands fa-github"></i>'
FA_HTML_CODE_TWITTER = '<i class="fa-brands fa-x-twitter"></i>'
FA_HTML_CODE_PERSONAL_WEBSITE = '<i class="fa-solid fa-globe"></i>'

EMAIL_LINE = f"{FA_HTML_CODE_EMAIL} {EMAIL}"
PHONE_LINE = f"{FA_HTML_CODE_PHONE} {PHONE}"
GITHUB_LINE = f"{FA_HTML_CODE_GITHUB} [{GITHUB_TEXT_LINK}]({GITHUB})"
TWITTER_LINE = f"{FA_HTML_CODE_TWITTER} [{TWITTER_TEXT_LINK}]({TWITTER})"
PERSONAL_WEBSITE_LINE = f"{FA_HTML_CODE_PERSONAL_WEBSITE} [{PERSONAL_WEBSITE}]({PERSONAL_WEBSITE})"

# The photo is the very first block of #contact, above the `##` title (as in pagedown,
# where it is the first line of the aside): the writer emits it before the title.
# Its size is set in resume.css.
PHOTO_LINE = f"![]({PATH_PHOTO})"

CONTACT_DESCRIPTION = join_blocks([EMAIL_LINE, PHONE_LINE, GITHUB_LINE, TWITTER_LINE, PERSONAL_WEBSITE_LINE])

# Skills part
# A list renders as one block of `- item` lines, with no blank line between them:
# the sidebar must fit on page 1, so several skills share a line under a bold title.
SKILLS_DESCRIPTION = [
    "**Languages**: TypeScript, JavaScript, Python, Java, SQL",
    "**Frontend**: React, Next.js, HTML/CSS, Tailwind",
    "**Backend**: Node.js, Django, REST, GraphQL",
    "**Databases**: PostgreSQL, MongoDB, Redis",
    "**DevOps**: Docker, Kubernetes, AWS, CI/CD (GitHub Actions)",
    "**Practices**: TDD, code review, Agile/Scrum",
]

# Work experience part
EXPERIENCES = [
    {
        "subtitle": "*Acme Corp (in italics)*",
        "title": LAST_POSITION,
        "location": "Boston, MA",
        "start_date": "2022-02",
        "end_date": "2023-01",
        "description": [
            "Developed and maintained web applications.",
            "Collaborated with cross-functional teams to define, design, and ship new features.",
        ],
    },
    {
        "subtitle": "Globex Corporation",
        "title": "Senior Software Engineer",
        "location": "New York, NY",
        "start_date": "2021-02",
        "end_date": "2022-01",
        "description": [
            "Worked on various software development projects.",
            "Collaborated with cross-functional teams to deliver high-quality products.",
        ],
    },
    {
        "subtitle": "Initech",
        "title": "Software Engineer",
        "location": "San Francisco, CA",
        "start_date": "2020-01",
        "end_date": "2021-01",
        "description": [
            "Led a team of developers to successfully deliver multiple projects on time and within budget.",
            "Implemented agile methodologies to improve team productivity and collaboration.",
        ],
    },
]


# Education part
EDUCATION = [
    {
        "subtitle": "Stanford University",
        "title": "Master of Science in Software Engineering",
        "location": "Stanford, CA",
        "start_date": "2017-09",
        "end_date": "2019-06",
        "description": [
            "Completed a thesis on machine learning algorithms.",
            "Participated in various hackathons and coding competitions.",
        ],
    },
    {
        "subtitle": "Massachusetts Institute of Technology",
        "title": "Bachelor of Science in Computer Science",
        "location": "Cambridge, MA",
        "start_date": "2013-09",
        "end_date": "2017-06",
        "description": [
            "Graduated with honors.",
            "Member of the Computer Science Club.",
        ],
    },
]


# Personal projects part
PERSONAL_PROJECTS = [
    {
        "subtitle": "Open Source Contributor",
        "title": "Contributor to various open source projects",
        "location": "Boston, MA",
        "start_date": "2018-01",
        "end_date": "Present",
        "description": [
            "Contributed to several open source projects on GitHub.",
            "Implemented new features and fixed bugs in existing projects.",
        ],
    },
    {
        "subtitle": "Personal Website",
        "title": "Developed a personal website to showcase my portfolio",
        "location": "Boston, MA",
        "start_date": "2018",
        "end_date": "2019",
        "description": "Designed and developed a personal website using HTML, CSS, and JavaScript.",
    },
]


# Languages part
LANGUAGES = [
    {
        "title": "French",
        "description": "Reading, Writing, Speaking",
    },
    {
        "title": "Spanish",
        "description": "Reading, Writing, Speaking",
    },
]

# Disclaimer part
DATE_DATETIME_TODAY = datetime.today().strftime("%Y-%m-%d")
LIB_NAME = "resumedown"
GITHUB_OWNER = "https://github.com/berthetclement"
LINK_RESUMEDOWN_GITHUB = f"{GITHUB_OWNER}/{LIB_NAME}"
DISCLAIMER = [f"Built with [**{LIB_NAME}**]({LINK_RESUMEDOWN_GITHUB})", f"Created on: {DATE_DATETIME_TODAY}"]

# yaml front matter template
YAML_FRONT_MATTER = f"""---
# Optional: your own stylesheets, loaded after resume.css, in the order below.
# Put them in a folder named "{ASSETS_FOLDER_NAME}" next to your Markdown file.
# css:
#   - {PATH_FILE_YAML_CSS}
---"""
