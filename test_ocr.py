# test_ocr.py
import sys
import os
sys.path.append(os.path.dirname(__file__))

from core.ocr_engine import OCREngine

ocr = OCREngine()
text = ocr.extract_text("test_image.jpg.png")
print("OCR Extracted Text:")
print("=" * 50)
print(text)
print("=" * 50)