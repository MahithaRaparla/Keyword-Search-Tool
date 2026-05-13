# analyze_skipped.py
import os
from core.scanner import DriveScanner

def analyze_skipped_files(folder_path):
    """Analyze exactly which files are being skipped and why"""
    print(f"🔍 ANALYZING SKIPPED FILES: {folder_path}")
    print("=" * 60)
    
    scanner = DriveScanner()
    all_files = []
    skipped_files = []
    
    # Walk through all files
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(root, file)
            all_files.append(file_path)
            
            # Check why each file would be skipped
            skip_reason = scanner._should_skip_file(file_path)
            if skip_reason:
                skipped_files.append((file_path, skip_reason))
    
    print(f"📊 TOTAL FILES FOUND: {len(all_files)}")
    print(f"🔍 FILES THAT WILL BE SKIPPED: {len(skipped_files)}")
    print(f"✅ FILES THAT WILL BE SCANNED: {len(all_files) - len(skipped_files)}")
    print("\n" + "=" * 60)
    
    if skipped_files:
        print("🗑️ SKIPPED FILES ANALYSIS:")
        print("-" * 60)
        
        # Group by skip reason
        skip_reasons = {}
        for file_path, reason in skipped_files:
            if reason not in skip_reasons:
                skip_reasons[reason] = []
            skip_reasons[reason].append(file_path)
        
        # Print summary by reason
        for reason, files in sorted(skip_reasons.items()):
            print(f"\n❌ {reason.upper()}: {len(files)} files")
            for file_path in sorted(files)[:10]:  # Show first 10 of each type
                print(f"   └─ {os.path.basename(file_path)}")
            if len(files) > 10:
                print(f"   └─ ... and {len(files) - 10} more")
        
        # Show file extensions of skipped files
        print(f"\n📁 SKIPPED FILE EXTENSIONS:")
        print("-" * 60)
        skipped_extensions = {}
        for file_path, reason in skipped_files:
            ext = os.path.splitext(file_path)[1].lower()
            if ext not in skipped_extensions:
                skipped_extensions[ext] = []
            skipped_extensions[ext].append((file_path, reason))
        
        for ext, files in sorted(skipped_extensions.items()):
            print(f"\n{ext or 'no extension'}: {len(files)} files")
            for file_path, reason in sorted(files)[:5]:
                print(f"   └─ {os.path.basename(file_path)} ({reason})")
    
    return skipped_files

if __name__ == "__main__":
    folder = input("Enter folder path to analyze: ").strip()
    if os.path.exists(folder):
        analyze_skipped_files(folder)
        print("\n💡 TIP: If you want to include some skipped files, modify _should_skip_file() in scanner.py")
    else:
        print("❌ Folder path does not exist!")