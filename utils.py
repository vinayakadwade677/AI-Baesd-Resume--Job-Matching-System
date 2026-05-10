import os
from PyPDF2 import PdfReader
import docx

def extract_text_from_file(file_storage):
    """
    Extracts text from a given Werkzeug FileStorage object.
    Supports .txt, .pdf, .doc, and .docx files.
    """
    filename = file_storage.filename.lower()
    
    try:
        if filename.endswith('.pdf'):
            reader = PdfReader(file_storage)
            text = []
            for page in reader.pages:
                text.append(page.extract_text())
            return "\n".join(text)
            
        elif filename.endswith('.docx') or filename.endswith('.doc'):
            # docx can handle .docx, but .doc might be tricky without anti-word.
            # We'll try to process it with python-docx.
            doc = docx.Document(file_storage)
            text = []
            for para in doc.paragraphs:
                text.append(para.text)
            return "\n".join(text)
            
        elif filename.endswith('.txt'):
            return file_storage.read().decode('utf-8', errors='ignore')
            
        else:
            # Fallback for unsupported types, just try to read as string
            return file_storage.read().decode('utf-8', errors='ignore')
            
    except Exception as e:
        print(f"Error extracting text from {filename}: {e}")
        return ""
