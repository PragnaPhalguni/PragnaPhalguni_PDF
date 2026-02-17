import os
import json
import mimetypes
from datetime import datetime
from pypdf import PdfReader
from pypdf.errors import PdfReadError

# ---------------- CONFIGURATION ----------------
MAX_FILE_SIZE_MB = 20
ALLOWED_EXTENSION = ".pdf"
ALLOWED_MIME_TYPE = "application/pdf"


# ---------------- VALIDATION FUNCTION ----------------
def validate_pdf(file_path):
    if not os.path.isfile(file_path):
        raise FileNotFoundError("File does not exist in current directory.")

    if not file_path.lower().endswith(ALLOWED_EXTENSION):
        raise ValueError("Only .pdf files are allowed.")

    mime_type, _ = mimetypes.guess_type(file_path)
    if mime_type != ALLOWED_MIME_TYPE:
        raise ValueError("Invalid MIME type. Must be application/pdf.")

    file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
    if file_size_mb > MAX_FILE_SIZE_MB:
        raise ValueError(f"File exceeds {MAX_FILE_SIZE_MB}MB limit.")


# ---------------- OS METADATA EXTRACTION ----------------
def extract_os_metadata(file_path):
    stats = os.stat(file_path)

    return {
        "FileName": os.path.basename(file_path),
        "AbsolutePath": os.path.abspath(file_path),
        "FileSizeBytes": stats.st_size,
        "CreatedTimestamp": datetime.fromtimestamp(stats.st_ctime).isoformat(),
        "ModifiedTimestamp": datetime.fromtimestamp(stats.st_mtime).isoformat(),
        "LastAccessTimestamp": datetime.fromtimestamp(stats.st_atime).isoformat()
    }


# ---------------- PDF METADATA EXTRACTION ----------------
def extract_pdf_metadata(file_path):
    try:
        with open(file_path, "rb") as file:
            reader = PdfReader(file)

            encryption_status = reader.is_encrypted
            if encryption_status:
                try:
                    reader.decrypt("")
                except:
                    return {
                        "Error": "Encrypted PDF - Unable to decrypt.",
                        "EncryptionStatus": True
                    }

            metadata = reader.metadata or {}

            # Get PDF version safely
            file.seek(0)
            header = file.readline().decode(errors="ignore").strip()
            pdf_version = header if header.startswith("%PDF") else "Unknown"

            return {
                "Title": metadata.get("/Title"),
                "Author": metadata.get("/Author"),
                "Subject": metadata.get("/Subject"),
                "Keywords": metadata.get("/Keywords"),
                "Producer": metadata.get("/Producer"),
                "Creator": metadata.get("/Creator"),
                "PDFInternalCreationDate": metadata.get("/CreationDate"),
                "PDFInternalModificationDate": metadata.get("/ModDate"),
                "PDFVersion": pdf_version,
                "NumberOfPages": len(reader.pages),
                "EncryptionStatus": encryption_status
            }

    except PdfReadError:
        return {"Error": "Invalid or corrupted PDF file."}
    except Exception as e:
        return {"Error": str(e)}


# ---------------- MAIN PROCESS FUNCTION ----------------
def process_pdf(file_path):
    validate_pdf(file_path)

    return {
        "OperatingSystemMetadata": extract_os_metadata(file_path),
        "EmbeddedPDFMetadata": extract_pdf_metadata(file_path)
    }


# ---------------- SAVE JSON OUTPUT ----------------
def save_json_output(data, output_filename="metadata_output.json"):
    with open(output_filename, "w", encoding="utf-8") as json_file:
        json.dump(data, json_file, indent=4)


# ---------------- ENTRY POINT ----------------
if __name__ == "__main__":

    while True:
        pdf_name = input("\nEnter PDF file name (without path) or type 'exit': ").strip()

        if pdf_name.lower() == "exit":
            print("Exiting system.")
            break

        # Automatically add extension if missing
        if not pdf_name.lower().endswith(".pdf"):
            pdf_name += ".pdf"

        # Construct full path using current directory
        file_path = os.path.join(os.getcwd(), pdf_name)

        try:
            result = process_pdf(file_path)
            save_json_output(result)

            print("\n✅ Metadata extracted successfully.")
            print("JSON file saved as metadata_output.json")

        except Exception as e:
            print(f"\n❌ Error: {str(e)}")
