# force_reindex.py
import os
import shutil
from core.scanner import DriveScanner

def force_reindex():
    """Completely clear and rebuild index"""
    print("🔄 FORCE REINDEXING ALL FILES")
    print("=" * 50)
    
    # Clear index
    index_dir = "data/indexes"
    if os.path.exists(index_dir):
        shutil.rmtree(index_dir)
        print("✅ Cleared existing index")
    
    # Rescan
    scanner = DriveScanner()
    test_folder = "C:\\Users\\Dell\\OneDrive\\Documents"  # Change to your folder
    
    if os.path.exists(test_folder):
        print(f"📁 Scanning: {test_folder}")
        scanner.scan_drive(test_folder)
        print("✅ Reindexing completed!")
    else:
        print("❌ Test folder not found")

if __name__ == "__main__":
    force_reindex()