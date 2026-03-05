import os
from typing import List
from PyPDF2 import PdfReader
from docx import Document
from research.qdrant_manager import QdrantManager
from dotenv import load_dotenv

load_dotenv()

class ResumeIngestor:
    def __init__(self):
        self.qdrant = QdrantManager()

    def parse_pdf(self, file_path: str) -> str:
        reader = PdfReader(file_path)
        text = ""
        for page in reader.pages:
            text += page.extract_text()
        return text

    def parse_docx(self, file_path: str) -> str:
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])

    def chunk_text(self, text: str, chunk_size: int = 500) -> List[str]:
        # Simple character-based chunking for skeleton
        # In practice, use semantic or recursive character splitting
        return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

    def ingest(self, file_path: str):
        if file_path.endswith(".pdf"):
            text = self.parse_pdf(file_path)
        elif file_path.endswith(".docx"):
            text = self.parse_docx(file_path)
        else:
            print("Unsupported file format.")
            return

        chunks = self.chunk_text(text)
        print(f"Ingesting {len(chunks)} chunks into Qdrant...")
        self.qdrant.add_experiences(chunks, metadatas=[{"source": file_path}] * len(chunks))
        print("Ingestion complete.")

if __name__ == "__main__":
    ingestor = ResumeIngestor()
    # Replace with actual path to your resume
    # ingestor.ingest("data/resume.pdf")
