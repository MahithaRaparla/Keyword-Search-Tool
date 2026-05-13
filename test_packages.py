# test_packages.py
try:
    from docx import Document
    print("✅ python-docx works")
except ImportError as e:
    print(f"❌ python-docx failed: {e}")

try:
    import PyPDF2
    print("✅ PyPDF2 works")
except ImportError as e:
    print(f"❌ PyPDF2 failed: {e}")

try:
    import lxml
    print("✅ lxml works")
except ImportError as e:
    print(f"❌ lxml failed: {e}")