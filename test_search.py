# test_search.py
import os
import sys
sys.path.append(os.path.dirname(__file__))

from core.indexer import SearchIndexer

def test_search():
    """Test if search is working"""
    print("🔍 TESTING SEARCH FUNCTIONALITY")
    print("=" * 50)
    
    try:
        indexer = SearchIndexer()
        
        # Get index stats
        stats = indexer.get_index_stats()
        print(f"📊 Index Statistics: {stats}")
        
        # Test search with common terms
        test_queries = [
            "test",
            "hello", 
            "document",
            "file",
            "the",
            "and"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Testing query: '{query}'")
            results = indexer.search(query, limit=10)
            print(f"   Found {len(results)} results")
            
            if results:
                for i, result in enumerate(results[:3]):  # Show first 3
                    content_preview = result.get('content', '')[:100] + "..." if result.get('content') else "No content"
                    print(f"   {i+1}. {result.get('filename')} - {content_preview}")
        
        # Test wildcard to see all documents
        print(f"\n🔍 Testing wildcard search:")
        all_docs = indexer.search_wildcard(limit=20)
        print(f"   Total documents in index: {len(all_docs)}")
        
        if all_docs:
            print("   First 5 documents:")
            for i, doc in enumerate(all_docs[:5]):
                print(f"   {i+1}. {doc.get('filename')} - Type: {doc.get('filetype')}")
                
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_search()