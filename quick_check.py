# quick_check.py - Save this in MAIN FOLDER (same as main.py)
import sys
import os

# Add current directory to Python path
sys.path.append(os.path.dirname(__file__))

from core.ocr_engine import OCREngine

ocr = OCREngine()
text = ocr.extract_text("test_image.jpg.png")

print("First 10 words from extracted text:")
words = text.split()[:10]
for i, word in enumerate(words, 1):
    print(f"{i}. '{word}'")

print(f"\nSearch for any of these words in your main application!")