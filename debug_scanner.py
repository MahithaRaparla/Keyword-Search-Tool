# debug_scanner.py
import os
import time
from core.scanner import DriveScanner

def debug_scan(folder_path):
    """Debug why some files are missing"""
    print(f"🔍 DEBUG SCAN: {folder_path}")
    print("=" * 50)
    
    # Count files manually
    all_files = []
    skipped_files = []
    
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            all_files.append(file_path)
            
            # Check if scanner would skip this file
            scanner = DriveScanner()
            if scanner._should_skip_file(file_path):
                skipped_files.append(file_path)
                print(f"❌ SKIPPED: {file_path}")
    
    print(f"\n📊 STATISTICS:")
    print(f"Total files found: {len(all_files)}")
    print(f"Files that would be skipped: {len(skipped_files)}")
    print(f"Expected to scan: {len(all_files) - len(skipped_files)}")
    
    # Show skipped file types
    skipped_extensions = {}
    for file_path in skipped_files:
        ext = os.path.splitext(file_path)[1].lower()
        skipped_extensions[ext] = skipped_extensions.get(ext, 0) + 1
    
    print(f"\n🗑️  SKIPPED FILE TYPES:")
    for ext, count in sorted(skipped_extensions.items()):
        print(f"  {ext}: {count} files")
    
    return all_files, skipped_files

if __name__ == "__main__":
    folder = input("Enter folder path to debug: ").strip()
    if os.path.exists(folder):
        debug_scan(folder)
    else:
        print("❌ Folder path does not exist!")