# check_index.py
import sys
import os
sys.path.append(os.path.dirname(__file__))

from core.indexer import SearchIndexer

indexer = SearchIndexer()
stats = indexer.get_index_stats()
print(f"📊 Index Statistics: {stats}")

# Test with some common words
test_words = ["the", "and", "file", "document", "text"]
for word in test_words:
    results = indexer.search(word, limit=5)
    print(f"'{word}': {len(results)} results")