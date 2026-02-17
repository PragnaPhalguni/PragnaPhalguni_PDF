import os
import re
import json
import time
from datetime import datetime
from PyPDF2 import PdfReader
from PyPDF2.errors import PdfReadError

# ---------------- CONFIG ----------------
MAX_FILE_SIZE_MB = 15
ALLOWED_EXTENSION = ".pdf"


# ---------------- VALIDATION ----------------
def validate_pdf(file_path):
    if not os.path.isfile(file_path):
        raise FileNotFoundError("File does not exist.")

    if not file_path.lower().endswith(ALLOWED_EXTENSION):
        raise ValueError("Only .pdf files are allowed.")

    size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise ValueError(f"File exceeds {MAX_FILE_SIZE_MB}MB limit.")


# ---------------- TEXT CLEANING ----------------
def preprocess_text(text):
    text = re.sub(r'\s+', ' ', text)   # Remove extra spaces
    return text.strip()


# ---------------- TEXT EXTRACTION ----------------
def extract_text_from_pdf(file_path):
    page_content = {}
    full_text = ""

    try:
        with open(file_path, "rb") as file:
            reader = PdfReader(file)

            for page_num, page in enumerate(reader.pages, start=1):
                text = page.extract_text()

                if text:
                    cleaned = preprocess_text(text)
                    page_content[page_num] = cleaned
                    full_text += cleaned + " "
                else:
                    page_content[page_num] = "No readable text found on this page."

        return page_content, full_text.strip()

    except PdfReadError:
        raise ValueError("Corrupted or invalid PDF file.")


# ---------------- STRUCTURED CONTENT EXTRACTION ----------------
def extract_structured_content(text):
    structured = {}

    # Title (Assume first 15 words)
    words = text.split()
    structured["Title"] = " ".join(words[:15]) if words else "Not Found"

    # Author (simple pattern)
    author_match = re.search(r'By\s+([A-Za-z ,]+)', text)
    structured["Author"] = author_match.group(1) if author_match else "Not Found"

    # Abstract
    abstract_match = re.search(r'Abstract(.*?)(Introduction|Keywords)', text, re.IGNORECASE)
    structured["Abstract"] = abstract_match.group(1).strip() if abstract_match else "Not Found"

    # Keywords
    keywords_match = re.search(r'Keywords?:\s*(.*?)\.', text, re.IGNORECASE)
    structured["Keywords"] = keywords_match.group(1) if keywords_match else "Not Found"

    # References
    references_match = re.search(r'References(.*)', text, re.IGNORECASE)
    structured["References"] = references_match.group(1) if references_match else "Not Found"

    structured["MainBody"] = text

    return structured


# ---------------- MAIN PROCESS ----------------
def process_pdf(file_path):
    start_time = time.time()

    validate_pdf(file_path)

    page_dict, full_text = extract_text_from_pdf(file_path)

    if not full_text:
        raise ValueError("No readable text found in the PDF.")

    structured_content = extract_structured_content(full_text)

    result = {
        "ExtractedAt": datetime.now().isoformat(),
        "Pages": page_dict,
        "StructuredContent": structured_content
    }

    end_time = time.time()
    print(f"Processing completed in {round(end_time - start_time, 2)} seconds.")

    return result


# ---------------- SAVE JSON ----------------
def save_json(data, filename="extracted_content.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


# ---------------- ENTRY POINT ----------------
if __name__ == "__main__":

    while True:
        pdf_name = input("\nEnter PDF file name (or type 'exit'): ").strip()

        if pdf_name.lower() == "exit":
            print("Exiting system.")
            break

        if not pdf_name.lower().endswith(".pdf"):
            pdf_name += ".pdf"

        file_path = os.path.join(os.getcwd(), pdf_name)

        try:
            result = process_pdf(file_path)
            save_json(result)
            print("✅ Content extracted successfully.")
            print("JSON saved as extracted_content.json")

        except Exception as e:
            print(f"❌ Error: {str(e)}")
