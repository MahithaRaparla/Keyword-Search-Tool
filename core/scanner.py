# core/scanner.py
import os
import threading
from queue import Queue
import time
import traceback

# For direct execution
try:
    from .ocr_engine import OCREngine
    from .indexer import SearchIndexer
except ImportError:
    # Fallback for direct execution
    from ocr_engine import OCREngine
    from indexer import SearchIndexer

class DriveScanner:
    def __init__(self, index_dir="data/indexes"):
        try:
            self.ocr_engine = OCREngine()
        except Exception as e:
            print(f"⚠️ OCR engine initialization failed: {e}")
            self.ocr_engine = None
            
        self.indexer = SearchIndexer(index_dir)
        self.scan_queue = Queue()
        self.is_scanning = False
        self.scanned_files = 0
        self.skipped_files = 0
        self.failed_files = 0
        
    def scan_drive(self, drive_path, progress_callback=None):
        """Scan drive/folder and index files - INCLUDES EVERYTHING"""
        self.is_scanning = True
        self.scanned_files = 0
        self.skipped_files = 0
        self.failed_files = 0
        
        print(f"🚀 Starting COMPLETE SCAN of: {drive_path}")
        print("⚠️ WARNING: Scanning ALL files including executables!")
        
        try:
            # Count files first for progress
            total_files = self.count_files(drive_path)
            print(f"📊 Total files found: {total_files}")
            
            # Start worker threads
            threads = []
            for i in range(1):  # Single thread for stability
                thread = threading.Thread(target=self._worker, args=(progress_callback,))
                thread.daemon = True
                thread.start()
                threads.append(thread)
            
            # Walk through file system
            file_count = 0
            skipped_count = 0
            
            for root, dirs, files in os.walk(drive_path):
                if not self.is_scanning:
                    break
                    
                for file in files:
                    file_path = os.path.join(root, file)
                    
                    # Check if we should skip this file (VERY FEW files skipped)
                    skip_reason = self._should_skip_file(file_path)
                    if skip_reason:
                        self.skipped_files += 1
                        skipped_count += 1
                        if skipped_count <= 10:
                            print(f"⏭️ SKIPPED [{skip_reason}]: {os.path.basename(file_path)}")
                        continue
                        
                    self.scan_queue.put(file_path)
                    file_count += 1
                    
            print(f"📁 File enumeration complete:")
            print(f"   - Queued for processing: {file_count} files")
            print(f"   - Skipped: {skipped_count} files")
            print(f"   - Total found: {file_count + skipped_count} files")
            
            # Wait for all tasks to complete
            self.scan_queue.join()
            
        except Exception as e:
            print(f"❌ Scan error: {e}")
            print(traceback.format_exc())
        finally:
            self.is_scanning = False
        
        print(f"🎉 Scan completed!")
        print(f"   ✅ Successfully processed: {self.scanned_files} files")
        print(f"   ⏭️ Skipped: {self.skipped_files} files") 
        print(f"   ❌ Failed: {self.failed_files} files")
        print(f"   📊 Total: {self.scanned_files + self.skipped_files + self.failed_files} files")
    
    def _should_skip_file(self, file_path):
        """INCLUDE VIRTUALLY EVERYTHING - Only skip absolute essentials"""
        try:
            file_name = os.path.basename(file_path).lower()
            
            # Only skip Office temporary files (they're locked and cause errors)
            if file_name.startswith('~$'):
                return "office temporary file (locked)"
                
            # Skip only these specific system files that cause issues
            if file_name in ['thumbs.db']:
                return "windows thumbnail cache"
            
            # Skip extremely large files (>2GB) to prevent memory issues
            try:
                file_size = os.path.getsize(file_path)
                if file_size > 2000 * 1024 * 1024:  # 2GB limit
                    return f"extremely large file ({file_size/(1024*1024):.1f}MB)"
            except:
                return "size check failed"
            
            # INCLUDE EVERYTHING ELSE:
            # - .exe, .dll, .bat, .cmd files ✅
            # - .zip, .rar archives ✅  
            # - System files ✅
            # - Everything else ✅
            return None
                
        except (OSError, PermissionError):
            return "permission error"
        except Exception as e:
            return f"check error: {e}"
    
    def _worker(self, progress_callback):
        """Worker thread - SIMPLIFIED WORKING VERSION"""
        while self.is_scanning:
            try:
                file_path = self.scan_queue.get(timeout=10)
            
                file_ext = os.path.splitext(file_path)[1].lower()
                content = ""
                ocr_text = ""
            
                # Always include at least the filename
                content = f"File: {os.path.basename(file_path)}"
            
                # Try to read text files
                if self._is_text_file(file_path):
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            text_content = f.read(50000)  # Read first 50KB
                            if text_content.strip():
                                content = text_content
                    except:
                        pass
            
                # Try OCR for images
                elif self._is_image_file(file_path) and self.ocr_engine:
                    try:
                        ocr_text = self.ocr_engine.extract_text(file_path)
                    except:
                        pass
            
                # ALWAYS ADD TO INDEX
                self.indexer.add_document(file_path, content, ocr_text)
            
                self.scanned_files += 1
                if progress_callback:
                    progress_callback(self.scanned_files)
                
                self.scan_queue.task_done()
            
            except:
                break
    
    def _extract_executable_info(self, file_path):
        """Extract basic info from executable files"""
        try:
            file_size = os.path.getsize(file_path)
            file_name = os.path.basename(file_path)
            
            info = [
                f"Executable: {file_name}",
                f"Size: {file_size} bytes",
                f"Type: {os.path.splitext(file_path)[1].upper()} file"
            ]
            
            # Try to get version info for Windows executables
            try:
                import win32api
                info.append("Windows executable")
            except:
                pass
                
            return " | ".join(info)
        except:
            return f"Executable file: {os.path.basename(file_path)}"
    
    def _extract_text_content(self, file_path):
        """Extract content from text-based files"""
        try:
            file_size = os.path.getsize(file_path)
            if file_size > 50 * 1024 * 1024:  # 50MB limit for text files
                return f"Large text file: {os.path.basename(file_path)} ({file_size} bytes)"
            
            # Try multiple encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1', 'windows-1252', 'mbcs']
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding, errors='ignore') as f:
                        content = f.read(10 * 1024 * 1024)  # Read up to 10MB
                        return content
                except (UnicodeDecodeError, UnicodeError):
                    continue
                except Exception as e:
                    continue
            
            return f"File: {os.path.basename(file_path)}"
                
        except Exception as e:
            return f"Error reading: {os.path.basename(file_path)} - {str(e)}"
    
    def _extract_document_content(self, file_path):
        """Extract content from document files"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_ext == '.pdf':
                return self._extract_pdf_content(file_path)
            elif file_ext in ['.docx', '.doc']:
                return self._extract_docx_content(file_path)
            elif file_ext in ['.xls', '.xlsx']:
                return self._extract_excel_content(file_path)
            elif file_ext in ['.ppt', '.pptx']:
                return self._extract_powerpoint_content(file_path)
            else:
                return f"Document: {os.path.basename(file_path)}"
                
        except Exception as e:
            print(f"⚠️ Document extraction failed for {file_path}: {e}")
            return f"Document: {os.path.basename(file_path)}"
    
    def _extract_pdf_content(self, file_path):
        """Extract text from PDF files"""
        try:
            import PyPDF2
            content = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages[:20]:  # First 20 pages only
                    text = page.extract_text()
                    if text:
                        content += text + "\n"
            
            return content if content.strip() else f"PDF: {os.path.basename(file_path)}"
            
        except Exception as e:
            return f"PDF: {os.path.basename(file_path)}"
    
    def _extract_docx_content(self, file_path):
        """Extract text from DOCX files"""
        try:
            from docx import Document
            doc = Document(file_path)
            content = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    content += paragraph.text + "\n"
            
            return content if content.strip() else f"DOCX: {os.path.basename(file_path)}"
            
        except Exception as e:
            return f"DOCX: {os.path.basename(file_path)}"
    
    def _extract_excel_content(self, file_path):
        """Extract text from Excel files"""
        try:
            import pandas as pd
            content = ""
            # Try to read Excel file
            excel_file = pd.ExcelFile(file_path)
            for sheet_name in excel_file.sheet_names[:5]:  # First 5 sheets
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                # Convert dataframe to string
                content += f"Sheet: {sheet_name}\n"
                content += df.to_string() + "\n\n"
            
            return content if content.strip() else f"Excel: {os.path.basename(file_path)}"
            
        except Exception as e:
            return f"Excel: {os.path.basename(file_path)}"
    
    def _extract_powerpoint_content(self, file_path):
        """Extract text from PowerPoint files"""
        try:
            from pptx import Presentation
            prs = Presentation(file_path)
            content = ""
            for slide_number, slide in enumerate(prs.slides, 1):
                content += f"Slide {slide_number}:\n"
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        content += shape.text + "\n"
                content += "\n"
            
            return content if content.strip() else f"PowerPoint: {os.path.basename(file_path)}"
            
        except Exception as e:
            return f"PowerPoint: {os.path.basename(file_path)}"
    
    def _is_text_file(self, file_path):
        """Text-based files that can be read directly"""
        text_extensions = {
            # Documents
            '.txt', '.rtf', '.md', '.rst', '.tex', '.log',
            
            # Code
            '.py', '.java', '.cpp', '.c', '.h', '.hpp', '.cs', '.js', '.ts',
            '.html', '.htm', '.css', '.scss', '.php', '.rb', '.pl', '.pm',
            '.sql', '.xml', '.json', '.yaml', '.yml', '.toml', '.ini',
            '.bat', '.ps1', '.sh', '.bash', '.zsh', '.fish', '.cmd',
            '.cfg', '.conf', '.config', '.properties', '.env',
            
            # Data
            '.csv', '.tsv', '.jsonl', '.xml',
            
            # Web
            '.asp', '.aspx', '.jsp', '.jsf', '.vue', '.jsx', '.tsx',
            
            # Configurations
            '.gitignore', '.dockerignore', '.editorconfig',
            
            # Other text formats
            '.ini', '.inf', '.reg', '.url', '.webloc',
        }
        return os.path.splitext(file_path)[1].lower() in text_extensions
    
    def _is_document_file(self, file_path):
        """Document files that need special extraction"""
        document_extensions = {
            '.pdf', '.doc', '.docx', '.odt', '.ott', '.rtf',
            '.xls', '.xlsx', '.ods', '.ots', '.ppt', '.pptx', '.odp', '.otp',
            '.mdb', '.accdb', '.epub', '.mobi', '.chm'
        }
        return os.path.splitext(file_path)[1].lower() in document_extensions
    
    def _is_image_file(self, file_path):
        """Image files for OCR"""
        image_extensions = {
            '.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.gif', 
            '.webp', '.svg', '.eps', '.raw', '.cr2', '.nef', '.arw',
            '.heic', '.heif', '.ico', '.psd', '.ai'
        }
        return os.path.splitext(file_path)[1].lower() in image_extensions

    def _is_executable_file(self, file_path):
        """Executable files"""
        executable_extensions = {
            '.exe', '.dll', '.sys', '.drv', '.ocx', '.scr',
            '.msi', '.com', '.pif', '.application', '.bat', '.cmd'
        }
        return os.path.splitext(file_path)[1].lower() in executable_extensions

    def _is_archive_file(self, file_path):
        """Archive files"""
        archive_extensions = {
            '.zip', '.rar', '.7z', '.tar', '.gz', '.bz2', '.xz',
            '.iso', '.img', '.cab', '.jar', '.war', '.ear'
        }
        return os.path.splitext(file_path)[1].lower() in archive_extensions

    def count_files(self, path):
        """Count total files for progress tracking"""
        count = 0
        try:
            for root, dirs, files in os.walk(path):
                count += len(files)
        except Exception as e:
            print(f"Error counting files in {path}: {e}")
        return count
