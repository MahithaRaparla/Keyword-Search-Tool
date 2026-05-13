# test_scan.py
import sys
import os
sys.path.append(os.path.dirname(__file__))

from core.scanner import DriveScanner

def test_scan():
    scanner = DriveScanner()
    
    # Test with a small folder first
    test_folder = "C:/Users/Dell/OneDrive/Desktop/DF_FORENSIC_TOOL"  # Your project folder
    
    print(f"🔍 Testing scan on: {test_folder}")
    scanner.scan_drive(test_folder)
    
    print("✅ Scan completed! Now run debug_index.py to test search")

if __name__ == "__main__":
    test_scan()