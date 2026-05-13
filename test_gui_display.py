# test_gui_display.py
import tkinter as tk
from main import ForensicTool

def test_gui_display():
    """Test if GUI can display results"""
    print("🖥️ TESTING GUI DISPLAY")
    print("=" * 50)
    
    root = tk.Tk()
    app = ForensicTool(root)
    
    # Simulate some results
    test_results = [
        {
            'filename': 'test1.txt',
            'path': '/path/to/test1.txt',
            'content': 'This is a test file',
            'ocr_text': '',
            'filetype': '.txt',
            'has_ocr': False
        },
        {
            'filename': 'test2.pdf', 
            'path': '/path/to/test2.pdf',
            'content': 'Another test document',
            'ocr_text': '',
            'filetype': '.pdf',
            'has_ocr': False
        }
    ]
    
    print("Testing GUI display with sample results...")
    app._process_search_results(test_results, "Test Search")
    
    # Check if results are in treeview
    item_count = len(app.results_tree.get_children())
    print(f"Items in treeview: {item_count}")
    
    if item_count > 0:
        print("✅ GUI display is working!")
        # Show first item values
        first_item = app.results_tree.get_children()[0]
        values = app.results_tree.item(first_item)['values']
        print(f"First item: {values}")
    else:
        print("❌ GUI display failed - no items in treeview")
    
    root.destroy()

if __name__ == "__main__":
    test_gui_display()