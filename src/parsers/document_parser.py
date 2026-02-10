"""
Document parsers for PDF, Word, and TXT files
"""

import fitz  # PyMuPDF
from docx import Document
from pathlib import Path
from typing import Optional


class DocumentParser:
    """Unified interface for parsing different document types"""

    @staticmethod
    def parse_file(file_path: str) -> Optional[str]:
        """Parse a document file and extract text content

        Args:
            file_path: Path to the document file

        Returns:
            Extracted text content or None if parsing fails
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        file_extension = path.suffix.lower()

        try:
            if file_extension == '.pdf':
                return DocumentParser._parse_pdf(file_path)
            elif file_extension in ['.docx', '.doc']:
                return DocumentParser._parse_word(file_path)
            elif file_extension == '.txt':
                return DocumentParser._parse_txt(file_path)
            else:
                raise ValueError(f"Unsupported file type: {file_extension}")
        except Exception as e:
            raise Exception(f"Error parsing {file_extension} file: {str(e)}")

    @staticmethod
    def _parse_pdf(file_path: str) -> str:
        """Parse PDF file using PyMuPDF

        Args:
            file_path: Path to PDF file

        Returns:
            Extracted text content
        """
        text_content = []

        # Open the PDF
        with fitz.open(file_path) as pdf_document:
            # Iterate through pages
            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text = page.get_text()
                text_content.append(f"--- Page {page_num + 1} ---\n{text}")

        return "\n\n".join(text_content)

    @staticmethod
    def _parse_word(file_path: str) -> str:
        """Parse Word document using python-docx

        Args:
            file_path: Path to Word document

        Returns:
            Extracted text content
        """
        doc = Document(file_path)
        text_content = []

        # Extract paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_content.append(paragraph.text)

        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join([cell.text.strip() for cell in row.cells])
                if row_text.strip():
                    text_content.append(row_text)

        return "\n\n".join(text_content)

    @staticmethod
    def _parse_txt(file_path: str) -> str:
        """Parse plain text file

        Args:
            file_path: Path to text file

        Returns:
            File content
        """
        encodings = ['utf-8', 'latin-1', 'cp1252']

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except UnicodeDecodeError:
                continue

        raise Exception(f"Unable to decode text file with tried encodings: {encodings}")

    @staticmethod
    def get_supported_extensions() -> list:
        """Get list of supported file extensions

        Returns:
            List of supported extensions
        """
        return ['.pdf', '.docx', '.doc', '.txt']

    @staticmethod
    def is_supported(file_path: str) -> bool:
        """Check if file type is supported

        Args:
            file_path: Path to file

        Returns:
            True if supported, False otherwise
        """
        return Path(file_path).suffix.lower() in DocumentParser.get_supported_extensions()
