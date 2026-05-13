# core/indexer.py
import os
from whoosh import index
from whoosh.fields import Schema, TEXT, ID, STORED
from whoosh.analysis import StemmingAnalyzer
from whoosh.qparser import QueryParser, MultifieldParser
import threading
import time

class SearchIndexer:
    def __init__(self, index_dir="data/indexes"):
        self.index_dir = index_dir
        self.schema = Schema(
            path=ID(stored=True, unique=True),
            filename=TEXT(stored=True, analyzer=StemmingAnalyzer()),
            content=TEXT(stored=True, analyzer=StemmingAnalyzer()),
            filetype=STORED,
            has_ocr=STORED,
            ocr_text=TEXT(stored=True, analyzer=StemmingAnalyzer())
        )
        self._writer_lock = threading.Lock()
        self._index_lock = threading.Lock()
        
        # Create index directory if it doesn't exist
        if not os.path.exists(index_dir):
            os.makedirs(index_dir)
            print(f"📁 Created index directory: {index_dir}")
        
        # Create or open index
        with self._index_lock:
            try:
                if not index.exists_in(index_dir):
                    self.ix = index.create_in(index_dir, self.schema)
                    print("🆕 Created NEW search index")
                else:
                    self.ix = index.open_dir(index_dir)
                    print("📖 Opened EXISTING search index")
            except Exception as e:
                print(f"❌ Index initialization failed: {e}")
                # Create fresh index
                import shutil
                if os.path.exists(index_dir):
                    shutil.rmtree(index_dir)
                os.makedirs(index_dir)
                self.ix = index.create_in(index_dir, self.schema)
                print("🆕 Created FRESH index after error")
    
    def add_document(self, file_path, content="", ocr_text=""):
        """Add file to search index - WORKING VERSION"""
        try:
            with self._writer_lock:
                writer = self.ix.writer()
            
                # Clean and prepare content
                if content and len(content) > 1000000:  # 1MB limit
                    content = content[:1000000] + "... [truncated]"
            
                if ocr_text and len(ocr_text) > 100000:  # 100KB limit for OCR
                    ocr_text = ocr_text[:100000] + "... [truncated]"
            
                # Always add the document, even with minimal content
                writer.update_document(
                    path=str(file_path),
                    filename=str(os.path.basename(file_path)),
                    content=str(content) if content else "",
                    filetype=str(os.path.splitext(file_path)[1].lower()),
                    has_ocr=bool(ocr_text and ocr_text.strip()),
                    ocr_text=str(ocr_text) if ocr_text else ""
                )
            
                # Commit changes
                writer.commit()
            
                # Success logging
                print(f"✅ INDEXED: {os.path.basename(file_path)}")
                    
        except Exception as e:
            print(f"❌ FAILED to index {os.path.basename(file_path)}: {e}")
    
    def search(self, query_string, limit=100):
        """Search the index - IMPROVED VERSION"""
        try:
            if not query_string or not query_string.strip() or query_string == "*":
                return self.search_wildcard(limit)
            
            print(f"🔍 Searching for: '{query_string}'")
        
            with self._index_lock:
                with self.ix.searcher() as searcher:
                    # Search in multiple fields with different approaches
                    query_parser = MultifieldParser(["content", "ocr_text", "filename"], 
                                                schema=self.ix.schema)
                
                    # Try different query parsing strategies
                    try:
                        query = query_parser.parse(query_string)
                    except:
                        # If complex query fails, try simple term search
                        from whoosh.query import Term
                        query = Term("content", query_string)
                
                    results = searcher.search(query, limit=limit)
                
                    print(f"✅ Search found {len(results)} results for '{query_string}'")
                
                    return_results = []
                    for result in results:
                        content = result.get('content', '')
                        ocr_text = result.get('ocr_text', '')
                    
                        # Include all results, even with minimal content
                        return_results.append({
                            'path': result.get('path', ''),
                            'filename': result.get('filename', ''),
                            'filetype': result.get('filetype', ''),
                            'content': content,
                            'ocr_text': ocr_text,
                            'has_ocr': result.get('has_ocr', False)
                        })
                    
                        # Debug logging for first few results
                        if len(return_results) <= 3:
                            print(f"   📄 Result: {result.get('filename')}")
                            if content:
                                print(f"      Content: {content[:100]}...")
                            if ocr_text:
                                print(f"      OCR: {ocr_text[:100]}...")
                
                    return return_results
                
        except Exception as e:
            print(f"❌ Search error for '{query_string}': {e}")
            import traceback
            traceback.print_exc()
            return []
    
    def get_index_stats(self):
        """Get statistics about the index"""
        try:
            with self._index_lock:
                with self.ix.searcher() as searcher:
                    return {
                        'document_count': searcher.doc_count(),
                        'fields': list(self.ix.schema.names())
                    }
        except:
            return {'document_count': 0, 'fields': []}
        
    def search_wildcard(self, limit=1000):
        """Get all documents for regex searching"""
        try:
            with self._index_lock:
                with self.ix.searcher() as searcher:
                    # Get all documents
                    all_docs = []
                    for fields in searcher.all_stored_fields():
                        all_docs.append({
                            'path': fields.get('path', ''),
                            'filename': fields.get('filename', ''),
                            'filetype': fields.get('filetype', ''),
                            'content': fields.get('content', ''),
                            'ocr_text': fields.get('ocr_text', ''),
                            'has_ocr': fields.get('has_ocr', False)
                        })
                    return all_docs
        except Exception as e:
            print(f"❌ Wildcard search error: {e}")
            return []