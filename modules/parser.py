"""
parser.py — Resume text extraction from PDF and DOCX files.
"""

import os
import re

def extract_text_from_pdf(filepath: str) -> str:
    """Extract text from a PDF file using pdfminer.six."""
    try:
        from pdfminer.high_level import extract_text
        text = extract_text(filepath)
        return clean_text(text)
    except Exception as e:
        return f"[PDF Parsing Error]: {str(e)}"


def extract_text_from_docx(filepath: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    try:
        from docx import Document
        doc = Document(filepath)
        paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
        # Also extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        return clean_text("\n".join(paragraphs))
    except Exception as e:
        return f"[DOCX Parsing Error]: {str(e)}"


def extract_text(filepath: str) -> str:
    """Detect file type and extract text accordingly."""
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(filepath)
    elif ext in (".docx", ".doc"):
        return extract_text_from_docx(filepath)
    else:
        return "[Unsupported file format]"


def clean_text(text: str) -> str:
    """Clean extracted text: remove excessive whitespace and non-printable characters."""
    if not text:
        return ""
    # Remove non-printable characters except newlines/tabs
    text = re.sub(r'[^\x09\x0A\x0D\x20-\x7E]', ' ', text)
    # Collapse multiple spaces
    text = re.sub(r'[ \t]+', ' ', text)
    # Collapse multiple newlines (keep max 2)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def extract_sections(text: str) -> dict:
    """
    Detect which major sections are present in the resume text.
    Returns a dict of {section_name: bool}.
    """
    text_lower = text.lower()

    section_keywords = {
        "contact":    ["phone", "email", "linkedin", "github", "address", "mobile", "@", "contact"],
        "summary":    ["summary", "objective", "profile", "about me", "career objective"],
        "skills":     ["skills", "technical skills", "core competencies", "technologies", "tools"],
        "education":  ["education", "academic", "university", "college", "b.tech", "b.e.", "b.sc",
                       "degree", "school", "10th", "12th", "hsc", "ssc"],
        "experience": ["experience", "work experience", "employment", "internship", "intern",
                       "worked at", "job"],
        "projects":   ["project", "projects", "personal projects", "academic projects"],
        "certifications": ["certification", "certificate", "certified", "coursera", "udemy",
                           "nptel", "award"],
        "achievements": ["achievement", "award", "honor", "recognition", "scholarship"],
    }

    found = {}
    for section, keywords in section_keywords.items():
        found[section] = any(kw in text_lower for kw in keywords)

    return found
