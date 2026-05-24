#from app.prompts import SKILLS_EXTRACTION_PROMPT
from app.llm import call_llm, clean_llm_json
import json


""" def extract_skills(raw_skills: str | None) -> dict:
    try:
        if not raw_skills:
            return {"hard": [], "soft": []}

        if not isinstance(raw_skills, str):
            raw_skills = str(raw_skills)

        skills_input = json.dumps(raw_skills, ensure_ascii=False)

        skills_response = call_llm(SKILLS_EXTRACTION_PROMPT, skills_input)
        skills_clean = clean_llm_json(skills_response)
        return json.loads(skills_clean)

    except Exception as e:
        print(f"Error extracting skills: {e}")
        return {"hard": [], "soft": []} """
