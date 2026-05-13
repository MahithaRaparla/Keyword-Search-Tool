# simple_test_fixed.py
import os
import sys
import time
sys.path.append(os.path.dirname(__file__))

def clear_index_safe():
    """Safely clear index directory"""
    index_dir = "data/indexes"
    
    if os.path.exists(index_dir):
        print(f"🗑️ Clearing index directory...")
        try:
            # Try multiple times with delays
            for attempt in range(3):
                try:
                    import shutil
                    shutil.rmtree(index_dir)
                    print("✅ Index cleared successfully")
                    time.sleep(1)  # Wait a bit
                    return True
                except PermissionError:
                    print(f"⚠️ Attempt {attempt + 1}: Index locked, retrying...")
                    time.sleep(2)
            
            print("❌ Could not clear index - may be locked by another process")
            print("💡 Please close the main application and try again")
            return False
        except Exception as e:
            print(f"❌ Error clearing index: {e}")
            return False
    else:
        print("📁 No existing index found")
        return True

def simple_test():
    """Simple test to verify indexing works"""
    print("🧪 SIMPLE INDEXING TEST")
    print("=" * 50)
    
    # Clear existing index safely
    if not clear_index_safe():
        return
    
    # Create test files
    test_folder = "test_files"
    os.makedirs(test_folder, exist_ok=True)
    
    # Create test files with known content
    test_files = {
        "test1.txt": "This is a test file with searchable content. Hello world!",
        "test2.txt": "Another test file for keyword searching.",
        "test3.txt": "Document with the word file and test in it."
    }
    
    for filename, content in test_files.items():
        filepath = os.path.join(test_folder, filename)
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"📝 Created test file: {filename}")
    
    # Test the scanner
    print("\n🔍 Testing scanner...")
    from core.scanner import DriveScanner
    from core.indexer import SearchIndexer
    
    scanner = DriveScanner()
    
    def progress_callback(files_scanned):
        print(f"📊 Progress: {files_scanned} files scanned")
    
    # Scan the test folder
    scanner.scan_drive(test_folder, progress_callback)
    
    # Test search
    print("\n🔍 Testing search...")
    indexer = SearchIndexer()
    
    # Get index stats
    stats = indexer.get_index_stats()
    print(f"📊 Index Statistics: {stats}")
    
    test_queries = ["test", "hello", "file", "world"]
    for query in test_queries:
        results = indexer.search(query)
        print(f"Search '{query}': Found {len(results)} results")
        
        for result in results:
            print(f"  - {result.get('filename')}")
            if result.get('content'):
                preview = result.get('content', '')[:50] + "..." if len(result.get('content', '')) > 50 else result.get('content', '')
                print(f"    Content: {preview}")
    
    # Cleanup
    import shutil
    if os.path.exists(test_folder):
        shutil.rmtree(test_folder)
    
    print(f"\n✅ Test completed!")

if __name__ == "__main__":
    simple_test()