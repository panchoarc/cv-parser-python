import os
import logging

logger = logging.getLogger(__name__)


def safe_delete(file_path: str) -> None:
    try:
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except OSError as e:
        logger.warning(f"Error deleting file: {e}")


def build_empty_result(error_message: str) -> dict:
    return {
        "error": error_message,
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

