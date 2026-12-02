import fitz
def extract_text_from_pdf(path):
    doc=fitz.open(path); text="\n".join(page.get_text() for page in doc); doc.close(); return text
