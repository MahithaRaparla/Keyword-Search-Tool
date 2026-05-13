# debug_ocr.py
import sys
import os
sys.path.append(os.path.dirname(__file__))

from core.ocr_engine import OCREngine

def test_ocr():
    ocr = OCREngine()
    
    # Test with your image
    image_path = "test_image.jpg.png"
    
    if not os.path.exists(image_path):
        print("❌ test_image.jpg not found in main folder!")
        return
    
    print(f"Testing OCR on: {image_path}")
    print(f"File exists: {os.path.exists(image_path)}")
    print(f"File size: {os.path.getsize(image_path)} bytes")
    
    # Extract text
    text = ocr.extract_text(image_path)
    
    print("\n" + "="*50)
    print("EXTRACTED TEXT:")
    print("="*50)
    print(text)
    print("="*50)
    
    if text.strip():
        print("✅ OCR SUCCESS - Text extracted!")
        print(f"Text length: {len(text)} characters")
        
        # Show what words to search for
        words = text.strip().split()
        if words:
            print(f"Try searching for: '{words[0]}' or '{words[1] if len(words) > 1 else words[0]}'")
    else:
        print("❌ OCR FAILED - No text extracted")
        print("Possible issues:")
        print("1. Image doesn't contain clear text")
        print("2. Tesseract OCR not installed properly")
        print("3. Image format not supported")

if __name__ == "__main__":
    test_ocr()