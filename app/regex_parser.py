import re


def extract_email(text):

    match = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)

    return match[0] if match else None


def extract_phone(text):

    match = re.findall(r"\+?\d[\d\s\-\(\)]{8,}\d", text)

    return match[0] if match else None


def extract_linkedin(text):

    match = re.findall(r"linkedin\.com/in/[^\s]+", text)

    return f"https://{match[0]}" if match else None


def extract_github(text):

    match = re.search(r"github\.com/[^\s]+", text)

    return f"https://{match.group(0)}" if match else None


def extract_name(text):

    lines = text.split("\n")

    for line in lines[:5]:  # solo primeras líneas
        line = line.strip()

        if not line:
            continue

        # ❌ descartar si parece teléfono
        if re.search(r"\+?\d[\d\s\-]{7,}", line):
            continue

        # ❌ descartar si es email
        if "@" in line:
            continue

        # ❌ descartar si es URL
        if "http" in line or "linkedin" in line.lower():
            continue

        # ✅ probablemente nombre
        return line

    return None
