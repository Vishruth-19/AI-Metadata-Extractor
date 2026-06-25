import base64
import docx
import os
from pypdf import PdfReader

def extract_text_from_docx(file_path):
    """Extracts raw text from a .docx file."""
    doc = docx.Document(file_path)
    full_text = [para.text for para in doc.paragraphs]
    return '\n'.join(full_text)

def encode_image_to_base64(image_path):
    """Encodes a .png image to a base64 string for Vision LLMs."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def extract_text_from_pdf(file_path):
    """Extracts raw text from a .pdf file."""
    reader = PdfReader(file_path)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted + "\n"
    return text