import json
import os
import logging

from app.llm import call_llm, clean_llm_json
from app.prompts import SECTION_SPLIT_PROMPT
#from app.skills import extract_skills

logger = logging.getLogger(__name__)


# ---------------------------
# Helpers
# ---------------------------


def safe_delete(file_path: str) -> None:
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except OSError as e:
        logger.warning(f"Error deleting file: {e}")


def build_empty_result(error: str | None = None) -> dict:
    return {
        "error": error,
        "name": None,
        "email": None,
        "phone": None,
        "linkedin": None,
        "github": None,
        "profile": "",
        "skills": [],
        "experience": [],
        "education": [],
        "languages": [],
        "certifications": [],
        "projects": [],
        "references": [],
    }


def extract_sections(text: str) -> dict:
    raw = call_llm(SECTION_SPLIT_PROMPT, text)

    print(f"Raw section split response: {raw}")
    clean = clean_llm_json(raw)
    return json.loads(clean)


# ---------------------------
# Main function
# ---------------------------


def parse_cv(text: str) -> dict:
    try:
        sections = extract_sections(text)

        print(f"Extracted sections: {sections}")
        #skills = extract_skills(sections.get("skills"))

        return {
            "name": sections.get("name"),
            "email": sections.get("email"),
            "phone": sections.get("phone"),
            "linkedin": sections.get("linkedin"),
            "github": sections.get("github"),
            "profile": sections.get("profile", ""),
            "skills": sections.get("skills", []),
            "experience": sections.get("experience", []),
            "education": sections.get("education", []),
            "languages": sections.get("languages", []),
            "certifications": sections.get("certifications", []),
            "projects": sections.get("projects", []),
            "references": sections.get("references", []),
        }

    except json.JSONDecodeError as e:
        logger.error("Invalid JSON from LLM", exc_info=True)
        return build_empty_result(error="Invalid JSON from LLM")

    except Exception as e:
        logger.error("Unexpected error parsing CV", exc_info=True)
        return build_empty_result(error=str(e))
