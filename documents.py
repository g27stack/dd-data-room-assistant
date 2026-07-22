from pathlib import Path

from pypdf import PdfReader

DATA_DIR = Path(__file__).resolve().parent / "data"


def load_documents():
    documents = []
    for pdf_path in sorted(DATA_DIR.glob("*.pdf")):
        reader = PdfReader(str(pdf_path))
        text = "\n".join(page.extract_text() for page in reader.pages)
        documents.append({"filename": pdf_path.name, "text": text})
    return documents


if __name__ == "__main__":
    for doc in load_documents():
        print(f"{doc['filename']}: {len(doc['text'])} chars")
