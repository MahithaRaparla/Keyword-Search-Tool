# install_dependencies.py
import subprocess
import sys
import os

def install_dependencies():
    """Install required Python packages"""
    requirements = [
        "pytesseract==0.3.10",
        "Pillow==10.0.1", 
        "whoosh==2.7.4",
        "PyPDF2==3.0.1",
        "python-docx==1.1.0"
    ]
    
    print("Installing dependencies...")
    
    for package in requirements:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"✅ Installed {package}")
        except subprocess.CalledProcessError:
            print(f"❌ Failed to install {package}")
    
    print("\n📝 Note: You also need to install Tesseract OCR:")
    print("Download from: https://github.com/UB-Mannheim/tesseract/wiki")
    print("Default installation path: C:\\Program Files\\Tesseract-OCR\\tesseract.exe")

if __name__ == "__main__":
    install_dependencies()