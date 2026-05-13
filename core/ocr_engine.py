# core/ocr_engine.py
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter
import os

class OCREngine:
    def __init__(self):
        self.supported_formats = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif'}
        
        # Try to auto-detect tesseract path on Windows
        possible_paths = [
            r'C:\Program Files\Tesseract-OCR\tesseract.exe',
            r'C:\Program Files (x86)\Tesseract-OCR\tesseract.exe',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                print(f"✅ Tesseract found at: {path}")
                break
        else:
            print("⚠️  Tesseract not found in default locations. Make sure it's installed and in PATH")
    
    def preprocess_image(self, image_path):
        """Enhanced image for better OCR accuracy but KEEP SPACES"""
        try:
            img = Image.open(image_path)
            
            # Convert to RGB if needed
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Only resize if image is too small
            if img.width < 400 or img.height < 400:
                img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
            
            # Convert to grayscale (this preserves spaces)
            img = img.convert('L')
            
            # Mild contrast enhancement (don't overdo it)
            enhancer = ImageEnhance.Contrast(img)
            img = enhancer.enhance(1.5)
            
            # Mild sharpness enhancement
            enhancer = ImageEnhance.Sharpness(img)
            img = enhancer.enhance(1.5)
            
            return img
        except Exception as e:
            print(f"Image preprocessing failed: {e}")
            return Image.open(image_path)
    
    def extract_text(self, image_path):
        """Extract text from image with better preprocessing"""
        try:
            if not os.path.exists(image_path):
                print(f"❌ Image not found: {image_path}")
                return ""
            
            print(f"🖼️  Processing image: {os.path.basename(image_path)}")
            
            # Use simpler preprocessing to preserve spaces
            img = self.preprocess_image(image_path)
            
            # Use default configuration that preserves spaces
            config = r'--oem 3 --psm 6'
            
            text = pytesseract.image_to_string(img, config=config)
            
            if text.strip():
                print(f"✅ OCR SUCCESS: Extracted {len(text)} characters with spaces")
                # Show preview with spaces
                preview = text[:100].replace('\n', ' ')
                print(f"📝 Preview: '{preview}...'")
            else:
                print("❌ OCR FAILED: No text extracted")
                
            return text.strip()
            
        except Exception as e:
            print(f"❌ OCR failed for {image_path}: {e}")
            return ""