from docling.document_converter import DocumentConverter

# ---------- GENERAL ----------
def extract_text(path: str):
    try:
        converter = DocumentConverter()
        doc = converter.convert(path).document
        return doc.export_to_markdown()
    except Exception as e:
        print(f"Error extracting text: {e}")
        return ""