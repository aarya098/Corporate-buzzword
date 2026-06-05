"""Document Processing and File Handling"""

from typing import List, Optional, Dict, Tuple
import os
import mimetypes
from pathlib import Path


class DocumentProcessor:
    """Process uploaded documents (TXT, PDF, DOCX)."""
    
    ALLOWED_EXTENSIONS = {".txt", ".pdf", ".docx"}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
    
    @staticmethod
    def validate_file(filename: str, file_size: int) -> Tuple[bool, Optional[str]]:
        """Validate uploaded file."""
        # Check extension
        ext = Path(filename).suffix.lower()
        if ext not in DocumentProcessor.ALLOWED_EXTENSIONS:
            return False, f"File type not supported. Allowed: {DocumentProcessor.ALLOWED_EXTENSIONS}"
        
        # Check size
        if file_size > DocumentProcessor.MAX_FILE_SIZE:
            return False, f"File too large. Max size: {DocumentProcessor.MAX_FILE_SIZE / 1024 / 1024} MB"
        
        return True, None
    
    @staticmethod
    def read_txt_file(file_path: str) -> Optional[str]:
        """Read TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error reading TXT file: {e}")
            return None
    
    @staticmethod
    def read_pdf_file(file_path: str) -> Optional[str]:
        """Read PDF file."""
        try:
            import PyPDF2
            text = []
            with open(file_path, 'rb') as f:
                pdf_reader = PyPDF2.PdfReader(f)
                for page in pdf_reader.pages:
                    text.append(page.extract_text())
            return "\n".join(text)
        except ImportError:
            print("PyPDF2 not installed. Install with: pip install PyPDF2")
            return None
        except Exception as e:
            print(f"Error reading PDF file: {e}")
            return None
    
    @staticmethod
    def read_docx_file(file_path: str) -> Optional[str]:
        """Read DOCX file."""
        try:
            from docx import Document
            doc = Document(file_path)
            text = []
            for para in doc.paragraphs:
                text.append(para.text)
            return "\n".join(text)
        except ImportError:
            print("python-docx not installed. Install with: pip install python-docx")
            return None
        except Exception as e:
            print(f"Error reading DOCX file: {e}")
            return None
    
    @staticmethod
    def read_document(file_path: str) -> Optional[str]:
        """Read document based on file type."""
        ext = Path(file_path).suffix.lower()
        
        if ext == ".txt":
            return DocumentProcessor.read_txt_file(file_path)
        elif ext == ".pdf":
            return DocumentProcessor.read_pdf_file(file_path)
        elif ext == ".docx":
            return DocumentProcessor.read_docx_file(file_path)
        else:
            print(f"Unsupported file type: {ext}")
            return None
    
    @staticmethod
    def extract_text_chunks(text: str, chunk_size: int = 500, overlap: int = 100) -> List[str]:
        """
        Extract overlapping chunks from text.
        Useful for processing large documents.
        """
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks


class FileManager:
    """Manage file operations."""
    
    UPLOAD_DIR = "./uploads"
    
    @staticmethod
    def ensure_upload_dir():
        """Ensure upload directory exists."""
        os.makedirs(FileManager.UPLOAD_DIR, exist_ok=True)
    
    @staticmethod
    def save_uploaded_file(filename: str, content: bytes) -> Tuple[bool, str]:
        """Save uploaded file."""
        FileManager.ensure_upload_dir()
        
        try:
            # Sanitize filename
            filename = os.path.basename(filename)
            file_path = os.path.join(FileManager.UPLOAD_DIR, filename)
            
            with open(file_path, 'wb') as f:
                f.write(content)
            
            return True, file_path
        except Exception as e:
            print(f"Error saving file: {e}")
            return False, ""
    
    @staticmethod
    def delete_file(file_path: str) -> bool:
        """Delete a file."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
            return True
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    @staticmethod
    def cleanup_old_files(days: int = 7):
        """Clean up old uploaded files."""
        import time
        
        FileManager.ensure_upload_dir()
        
        try:
            current_time = time.time()
            cutoff_time = current_time - (days * 24 * 3600)
            
            for filename in os.listdir(FileManager.UPLOAD_DIR):
                file_path = os.path.join(FileManager.UPLOAD_DIR, filename)
                if os.path.isfile(file_path):
                    file_mtime = os.path.getmtime(file_path)
                    if file_mtime < cutoff_time:
                        os.remove(file_path)
            
            return True
        except Exception as e:
            print(f"Error cleaning up files: {e}")
            return False
