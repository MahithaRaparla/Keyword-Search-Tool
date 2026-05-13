# debug_index.py
import sys
import os
sys.path.append(os.path.dirname(__file__))

from core.indexer import SearchIndexer

def test_indexer():
    print("🔍 Testing Indexer...")
    
    # Test the indexer
    indexer = SearchIndexer()
    
    # Test search with a common word
    test_queries = ["the", "file", "python", "import", "document"]
    
    for query in test_queries:
        print(f"\n📝 Searching for: '{query}'")
        results = indexer.search(query, limit=10)
        print(f"   Found {len(results)} results")
        
        if results:
            for i, result in enumerate(results[:3]):  # Show first 3
                print(f"   {i+1}. {result.get('filename', 'Unknown')}")
                print(f"      Path: {result.get('path', 'Unknown')}")
                print(f"      Content preview: {result.get('content', '')[:100]}...")
        else:
            print("   ❌ No results found")

if __name__ == "__main__":
    test_indexer()