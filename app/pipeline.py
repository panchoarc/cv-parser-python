import time

from app.file_extractor import extract_text
from app.parser import parse_cv


def process_cv(filepath):

    try:
        text = extract_text(filepath)

        if not text:
            return {"error": "Empty document"}

        start = time.time()
        data = parse_cv(text)

        print("Sequential:", time.time() - start)

        return data

    except Exception as e:
        print(f"Error processing CV: {e}")
        return {"error": str(e)}

