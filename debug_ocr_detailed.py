# debug_ocr_detailed.py
import sys
import os
sys.path.append(os.path.dirname(__file__))

from core.ocr_engine import OCREngine

def test_ocr_detailed():
    ocr = OCREngine()
    image_path = "test_image.jpg.png"
    
    if not os.path.exists(image_path):
        print("❌ test_image.jpg not found!")
        return
    
    print(f"🖼️ Testing OCR on: {image_path}")
    print(f"📁 File exists: {os.path.exists(image_path)}")
    print(f"📊 File size: {os.path.getsize(image_path)} bytes")
    
    # Test direct OCR without our engine first
    try:
        import pytesseract
        from PIL import Image
        
        print("\n🔍 Testing direct pytesseract...")
        img = Image.open(image_path)
        direct_text = pytesseract.image_to_string(img)
        print(f"Direct OCR result: '{direct_text}'")
        print(f"Direct OCR length: {len(direct_text)}")
        
    except Exception as e:
        print(f"❌ Direct OCR failed: {e}")
    
    print("\n🔍 Testing with our OCR engine...")
    text = ocr.extract_text(image_path)
    
    print("\n" + "="*60)
    print("DETAILED ANALYSIS:")
    print("="*60)
    print(f"Raw text: '{text}'")
    print(f"Text length: {len(text)}")
    print(f"Text stripped: '{text.strip()}'")
    print(f"Stripped length: {len(text.strip())}")
    
    # Check character by character
    if text:
        print(f"First 10 characters as codes: {[ord(c) for c in text[:10]]}")
    
    # Try to find any words
    words = text.split()
    print(f"Words found: {words}")
    print(f"Number of words: {len(words)}")
    
    if words:
        print("✅ Words to search for:")
        for i, word in enumerate(words[:10], 1):
            print(f"   {i}. '{word}'")
    else:
        print("❌ No words extracted - possible issues:")
        print("   1. Image has no text")
        print("   2. Text is too small/blurry")
        print("   3. Wrong image format")
        print("   4. Tesseract language issue")

if __name__ == "__main__":
    test_ocr_detailed()