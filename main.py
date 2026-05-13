# main.py
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
import sys
import traceback
import re
from datetime import datetime, timedelta

# Add the current directory to Python path so it can find the core module
sys.path.append(os.path.dirname(__file__))

try:
    from core.scanner import DriveScanner
    from core.suspicious import SuspiciousWordDetector
except ImportError as e:
    print(f"Import error: {e}")
    print("Please make sure all core modules are available")
    # Create fallback classes to prevent crash
    class DriveScanner:
        def __init__(self, *args, **kwargs): pass
        def scan_drive(self, *args, **kwargs): pass
    class SuspiciousWordDetector:
        def __init__(self, *args, **kwargs): pass
        def detect_suspicious_words(self, *args, **kwargs): return {}

class ForensicTool:
    def __init__(self, root):
        self.root = root
        self.root.title("🔍 Advanced Digital Forensics Keyword Search Tool")
        self.root.geometry("1600x900")
        self.root.configure(bg='#2c3e50')
        
        # Configure style for modern look
        self.setup_styles()
        
        try:
            self.scanner = DriveScanner()
            self.suspicious_detector = SuspiciousWordDetector()
        except Exception as e:
            messagebox.showerror("Initialization Error", 
                               f"Failed to initialize components: {str(e)}\n\nPlease check if all dependencies are installed.")
            self.scanner = DriveScanner()  # Fallback
            self.suspicious_detector = SuspiciousWordDetector()  # Fallback
        
        self.total_files = 0
        self.scanned_files = 0
        self.is_scanning = False
        self.all_search_results = []  # Store all results for filtering
        self.current_filters = {}     # Store current filters
        
        self.setup_gui()
    
    def setup_styles(self):
        """Configure modern styles for widgets"""
        style = ttk.Style()
        
        # Configure theme
        style.theme_use('clam')
        
        # Configure colors
        style.configure('Title.TLabel', 
                       background='#2c3e50', 
                       foreground='#ecf0f1', 
                       font=('Arial', 16, 'bold'))
        
        style.configure('Subtitle.TLabel', 
                       background='#2c3e50', 
                       foreground='#bdc3c7', 
                       font=('Arial', 11))
        
        style.configure('Custom.TButton', 
                       background='#3498db', 
                       foreground='white',
                       font=('Arial', 10, 'bold'),
                       padding=(10, 6))
        
        style.configure('Progress.Horizontal.TProgressbar',
                       background='#27ae60',
                       troughcolor='#34495e')
        
        style.configure('Custom.Treeview',
                       background='#ecf0f1',
                       foreground='#2c3e50',
                       fieldbackground='#ecf0f1',
                       font=('Arial', 9))
        
        style.configure('Custom.Treeview.Heading',
                       background='#34495e',
                       foreground='white',
                       font=('Arial', 10, 'bold'))
    
    def setup_gui(self):
        # Main container with modern background
        main_container = ttk.Frame(self.root, padding="20")
        main_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Header Section
        header_frame = ttk.Frame(main_container)
        header_frame.grid(row=0, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 20))
        
        ttk.Label(header_frame, text="🔍 Advanced Digital Forensics Keyword Search Tool", 
                 style='Title.TLabel').grid(row=0, column=0, sticky=tk.W)
        
        ttk.Label(header_frame, text="Advanced Search with Filtering, Regex & Batch Processing", 
                 style='Subtitle.TLabel').grid(row=1, column=0, sticky=tk.W, pady=(5, 0))
        
        # Control Panel
        control_frame = ttk.LabelFrame(main_container, text=" Scan Controls ", padding="15")
        control_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Drive selection row
        ttk.Label(control_frame, text="Select Drive/Folder:", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.drive_var = tk.StringVar(value="C:\\")
        drive_combo = ttk.Combobox(control_frame, textvariable=self.drive_var, 
                                  values=["C:\\", "D:\\", "E:\\", "F:\\", "C:\\Users\\Dell\\OneDrive\\Desktop\\DF_FORENSIC_TOOL"],
                                  width=50, font=('Arial', 9))
        drive_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        
        browse_btn = ttk.Button(control_frame, text="📁 Browse", 
                               command=self.browse_folder, style='Custom.TButton')
        browse_btn.grid(row=0, column=2, padx=(0, 10))
        
        self.scan_btn = ttk.Button(control_frame, text="🚀 Scan Drive", 
                                  command=self.start_scan, style='Custom.TButton')
        self.scan_btn.grid(row=0, column=3, padx=(0, 10))
        
        # Stop scan button (initially hidden)
        self.stop_btn = ttk.Button(control_frame, text="⏹️ Stop Scan", 
                                  command=self.stop_scan, style='Custom.TButton')
        self.stop_btn.grid(row=0, column=4, padx=(0, 10))
        self.stop_btn.grid_remove()
        
        # Progress section
        progress_frame = ttk.Frame(control_frame)
        progress_frame.grid(row=1, column=0, columnspan=5, sticky=(tk.W, tk.E), pady=(15, 0))
        
        self.progress_label = ttk.Label(progress_frame, text="Ready to scan", 
                                       font=('Arial', 9))
        self.progress_label.grid(row=0, column=0, sticky=tk.W)
        
        self.progress = ttk.Progressbar(progress_frame, mode='determinate',
                                       style='Progress.Horizontal.TProgressbar')
        self.progress.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Search Section
        search_frame = ttk.LabelFrame(main_container, text=" Advanced Search & Analysis ", padding="15")
        search_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Search type selection
        ttk.Label(search_frame, text="Search Type:", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.search_type_var = tk.StringVar(value="basic")
        search_type_combo = ttk.Combobox(search_frame, textvariable=self.search_type_var, 
                                        values=["Basic Search", "Regex Search", "Batch Search"], 
                                        width=15, state="readonly", font=('Arial', 9))
        search_type_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 15))
        search_type_combo.bind('<<ComboboxSelected>>', self.on_search_type_change)
        
        ttk.Label(search_frame, text="Keywords:", 
                 font=('Arial', 10, 'bold')).grid(row=0, column=2, sticky=tk.W, padx=(20, 10))
        
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, 
                                     width=50, font=('Arial', 10))
        self.search_entry.grid(row=0, column=3, sticky=(tk.W, tk.E), padx=(0, 15))
        
        # Batch search text area (initially hidden)
        self.batch_text = tk.Text(search_frame, height=4, width=50, font=('Arial', 9))
        self.batch_text.grid(row=1, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=(10, 0))
        self.batch_text.grid_remove()
        self.batch_text.insert('1.0', "Enter multiple keywords (one per line):\nkeyword1\nkeyword2\nkeyword3")
        
        search_btn = ttk.Button(search_frame, text="🔍 Search", 
                               command=self.perform_search, style='Custom.TButton')
        search_btn.grid(row=0, column=4, padx=(0, 10))
        
        clear_btn = ttk.Button(search_frame, text="🗑️ Clear", 
                              command=self.clear_results, style='Custom.TButton')
        clear_btn.grid(row=0, column=5, padx=(0, 10))
        
        export_btn = ttk.Button(search_frame, text="💾 Export", 
                               command=self.export_results, style='Custom.TButton')
        export_btn.grid(row=0, column=6)
        
        # Advanced Filters Section
        filters_frame = ttk.LabelFrame(main_container, text=" Advanced Filters ", padding="15")
        filters_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # File Type Filter
        ttk.Label(filters_frame, text="File Type:", 
                 font=('Arial', 9, 'bold')).grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.file_type_var = tk.StringVar(value="all")
        file_types = ["all", "executable", "document", "image", "code", "archive", "audio", "video", "text", "config"]
        file_type_combo = ttk.Combobox(filters_frame, textvariable=self.file_type_var, 
                                      values=file_types, width=12, state="readonly", font=('Arial', 9))
        file_type_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 20))
        
        # Date Filter
        ttk.Label(filters_frame, text="Date Modified:", 
                 font=('Arial', 9, 'bold')).grid(row=0, column=2, sticky=tk.W, padx=(0, 10))
        
        self.date_filter_var = tk.StringVar(value="anytime")
        date_filters = ["anytime", "last 24 hours", "last 7 days", "last 30 days", "last year", "custom"]
        date_combo = ttk.Combobox(filters_frame, textvariable=self.date_filter_var, 
                                 values=date_filters, width=12, state="readonly", font=('Arial', 9))
        date_combo.grid(row=0, column=3, sticky=tk.W, padx=(0, 20))
        date_combo.bind('<<ComboboxSelected>>', self.on_date_filter_change)
        
        # Custom date entries (initially hidden)
        self.start_date_var = tk.StringVar()
        self.end_date_var = tk.StringVar()
        
        ttk.Label(filters_frame, text="From:", font=('Arial', 9)).grid(row=1, column=2, sticky=tk.W, padx=(0, 5))
        self.start_date_entry = ttk.Entry(filters_frame, textvariable=self.start_date_var, width=12, font=('Arial', 9))
        self.start_date_entry.grid(row=1, column=3, sticky=tk.W, padx=(0, 10))
        self.start_date_entry.grid_remove()
        
        ttk.Label(filters_frame, text="To:", font=('Arial', 9)).grid(row=1, column=4, sticky=tk.W, padx=(0, 5))
        self.end_date_entry = ttk.Entry(filters_frame, textvariable=self.end_date_var, width=12, font=('Arial', 9))
        self.end_date_entry.grid(row=1, column=5, sticky=tk.W, padx=(0, 10))
        self.end_date_entry.grid_remove()
        
        # Size Filter
        ttk.Label(filters_frame, text="File Size:", 
                 font=('Arial', 9, 'bold')).grid(row=0, column=6, sticky=tk.W, padx=(0, 10))
        
        self.size_filter_var = tk.StringVar(value="any")
        size_filters = ["any", "< 1 MB", "1-10 MB", "10-100 MB", "> 100 MB"]
        size_combo = ttk.Combobox(filters_frame, textvariable=self.size_filter_var, 
                                 values=size_filters, width=10, state="readonly", font=('Arial', 9))
        size_combo.grid(row=0, column=7, sticky=tk.W, padx=(0, 20))
        
        # Apply Filters Button
        apply_filters_btn = ttk.Button(filters_frame, text="🔍 Apply Filters", 
                                      command=self.apply_filters, style='Custom.TButton')
        apply_filters_btn.grid(row=0, column=8, padx=(10, 0))
        
        clear_filters_btn = ttk.Button(filters_frame, text="🗑️ Clear Filters", 
                                      command=self.clear_filters, style='Custom.TButton')
        clear_filters_btn.grid(row=0, column=9, padx=(5, 0))
        
        # Results Section
        results_frame = ttk.LabelFrame(main_container, text=" Search Results ", padding="10")
        results_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        
        # Results treeview with better styling
        columns = ("File", "Path", "Matches", "Suspicious", "Type", "Size", "Modified")
        self.results_tree = ttk.Treeview(results_frame, columns=columns, show="headings", 
                                        style='Custom.Treeview', height=15)
        
        # Configure columns with better widths
        self.results_tree.heading("File", text="📄 File", anchor=tk.W)
        self.results_tree.heading("Path", text="📁 Path", anchor=tk.W)
        self.results_tree.heading("Matches", text="🔢 Matches", anchor=tk.CENTER)
        self.results_tree.heading("Suspicious", text="⚠️ Suspicious", anchor=tk.W)
        self.results_tree.heading("Type", text="📊 Type", anchor=tk.CENTER)
        self.results_tree.heading("Size", text="📏 Size", anchor=tk.CENTER)
        self.results_tree.heading("Modified", text="📅 Modified", anchor=tk.CENTER)
        
        self.results_tree.column("File", width=180, anchor=tk.W)
        self.results_tree.column("Path", width=400, anchor=tk.W)
        self.results_tree.column("Matches", width=80, anchor=tk.CENTER)
        self.results_tree.column("Suspicious", width=150, anchor=tk.W)
        self.results_tree.column("Type", width=120, anchor=tk.CENTER)
        self.results_tree.column("Size", width=80, anchor=tk.CENTER)
        self.results_tree.column("Modified", width=120, anchor=tk.CENTER)
        
        self.results_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Add scrollbar to results
        scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_tree.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        
        # Status Bar
        status_frame = ttk.Frame(main_container)
        status_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E))
        
        self.status_var = tk.StringVar(value="🚀 Ready - Advanced Digital Forensics Tool Active")
        status_bar = ttk.Label(status_frame, textvariable=self.status_var, 
                              relief=tk.SUNKEN, style='Subtitle.TLabel', padding=(10, 5))
        status_bar.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        # Statistics label
        self.stats_var = tk.StringVar(value="Files scanned: 0 | Results: 0 | Filtered: 0")
        stats_label = ttk.Label(status_frame, textvariable=self.stats_var, 
                               style='Subtitle.TLabel', padding=(10, 5))
        stats_label.grid(row=0, column=1, sticky=tk.E)
        
        # Configure grid weights for responsiveness
        main_container.columnconfigure(0, weight=1)
        main_container.rowconfigure(4, weight=1)
        
        control_frame.columnconfigure(1, weight=1)
        search_frame.columnconfigure(3, weight=1)
        filters_frame.columnconfigure(0, weight=0)
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        status_frame.columnconfigure(0, weight=1)
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        # Bind Enter key to search
        self.search_entry.bind('<Return>', lambda event: self.perform_search())
        
        # Initialize results counter
        self.results_count = 0
        self.filtered_count = 0
    
    def on_search_type_change(self, event):
        """Handle search type changes"""
        search_type = self.search_type_var.get()
        if search_type == "Batch Search":
            self.batch_text.grid()
            self.search_entry.grid_remove()
        else:
            self.batch_text.grid_remove()
            self.search_entry.grid()
    
    def on_date_filter_change(self, event):
        """Show/hide custom date entries"""
        if self.date_filter_var.get() == "custom":
            self.start_date_entry.grid()
            self.end_date_entry.grid()
            # Set default dates
            self.start_date_var.set((datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d"))
            self.end_date_var.set(datetime.now().strftime("%Y-%m-%d"))
        else:
            self.start_date_entry.grid_remove()
            self.end_date_entry.grid_remove()
    
    def browse_folder(self):
        """Open folder browser dialog"""
        folder = filedialog.askdirectory()
        if folder:
            self.drive_var.set(folder)
    
    def start_scan(self):
        """Start drive scanning in separate thread"""
        drive_path = self.drive_var.get().strip()
        if not drive_path or not os.path.exists(drive_path):
            messagebox.showerror("Error", "❌ Please select a valid drive or folder path")
            return
        
        if self.is_scanning:
            messagebox.showwarning("Warning", "Scan is already in progress!")
            return
            
        self.is_scanning = True
        self.scan_btn.config(state='disabled')
        self.stop_btn.grid()
        self.progress['value'] = 0
        self.status_var.set("🔍 Scanning files...")
        self.clear_results()
        
        print(f"Starting scan of: {drive_path}")
        
        scan_thread = threading.Thread(target=self._scan_drive, args=(drive_path,))
        scan_thread.daemon = True
        scan_thread.start()
    
    def stop_scan(self):
        """Stop the current scan"""
        if self.is_scanning:
            self.is_scanning = False
            self.scanner.is_scanning = False
            self.status_var.set("⏹️ Scan stopped by user")
            self.scan_btn.config(state='normal')
            self.stop_btn.grid_remove()
            messagebox.showinfo("Scan Stopped", "Scan operation was stopped by user")
    
    def _scan_drive(self, drive_path):
        """Threaded drive scanning"""
        try:
            # Count total files first for progress tracking
            self.total_files = self.count_files(drive_path)
            print(f"Total files to scan: {self.total_files}")
            
            self.scanner.scan_drive(drive_path, self.update_progress)
            self.root.after(0, self._scan_complete)
            
        except Exception as e:
            error_msg = f"Scanning failed: {str(e)}"
            print(error_msg)
            print(traceback.format_exc())
            self.root.after(0, lambda: messagebox.showerror("Error", f"❌ {error_msg}"))
            self.root.after(0, self._scan_complete)
    
    def count_files(self, path):
        """Count total files for progress tracking"""
        count = 0
        try:
            for root, dirs, files in os.walk(path):
                if not self.is_scanning:
                    break
                count += len(files)
        except Exception as e:
            print(f"Error counting files: {e}")
        return count
    
    def update_progress(self, files_scanned):
        """Update progress in main thread"""
        if not self.is_scanning:
            return
            
        self.scanned_files = files_scanned
        self.root.after(0, self._update_progress_gui)
    
    def _update_progress_gui(self):
        """Update GUI elements in main thread"""
        if not self.is_scanning:
            return
            
        self.root.title(f"🔍 Digital Forensics Tool - Scanned: {self.scanned_files} files")
        
        # Update progress bar
        if self.total_files > 0:
            progress_percent = (self.scanned_files / self.total_files) * 100
            self.progress['value'] = progress_percent
            self.progress_label.config(text=f"📊 Progress: {self.scanned_files}/{self.total_files} files ({progress_percent:.1f}%)")
        else:
            self.progress_label.config(text=f"📊 Scanned {self.scanned_files} files")
        
        self.status_var.set(f"🔍 Scanning... {self.scanned_files} files processed")
        self.stats_var.set(f"Files scanned: {self.scanned_files} | Results: {self.results_count} | Filtered: {self.filtered_count}")
    
    def _scan_complete(self):
        """Called when scanning completes"""
        self.is_scanning = False
        self.scan_btn.config(state='normal')
        self.stop_btn.grid_remove()
        self.progress['value'] = 100
        self.status_var.set(f"✅ Scanning completed! Total files scanned: {self.scanned_files}")
        self.progress_label.config(text=f"✅ Scan complete! Processed {self.scanned_files} files")
        print("Scanning completed successfully!")
        messagebox.showinfo("Complete", f"✅ Drive scanning completed!\n\nScanned {self.scanned_files} files.\n\nYou can now search for keywords.")
    
    def perform_search(self):
        """Perform advanced search with different search types - COMPLETE FIXED VERSION"""
        search_type = self.search_type_var.get()
        print(f"🎯 SEARCH STARTED - Type: {search_type}")
    
        if search_type == "Basic Search":
            self._perform_basic_search()
        elif search_type == "Regex Search":
            self._perform_regex_search()
        elif search_type == "Batch Search":
            self._perform_batch_search()
        else:
            messagebox.showerror("Error", "❌ Unknown search type selected")
    
    def _perform_basic_search(self):
        """Perform basic keyword search - FIXED VERSION"""
        query = self.search_var.get().strip()
        if not query:
            messagebox.showwarning("Warning", "🔍 Please enter a search term")
            return
    
        self.status_var.set(f"🔍 Basic search: '{query}'")
        print(f"Basic search for: '{query}'")
    
        try:
            # Test the search first
            print("Testing search functionality...")
            results = self.scanner.indexer.search(query)
            print(f"Raw results count: {len(results)}")
        
            if not results:
                print("No results found. Checking index...")
                # Check if index has any documents
                all_docs = self.scanner.indexer.search_wildcard(limit=5)
                print(f"Total documents in index: {len(all_docs)}")
            
                if not all_docs:
                    messagebox.showwarning("No Index", "❌ No documents in index. Please scan files first.")
                    return
                else:
                    print("Sample documents in index:")
                    for doc in all_docs[:3]:
                        print(f"  - {doc.get('filename')}: {doc.get('content', '')[:50]}...")
        
            self._process_search_results(results, f"Basic: '{query}'")
            
        except Exception as e:
            error_msg = f"Basic search failed: {e}"
            print(error_msg)
            print(traceback.format_exc())
            self.status_var.set("❌ Search error")
            messagebox.showerror("Error", f"❌ {error_msg}")
    
    def _get_all_indexed_documents(self):
        """Get all documents from the index for regex searching"""
        try:
            print("📁 Fetching all documents from index...")
            all_docs = self.scanner.indexer.search_wildcard()
            print(f"📊 Retrieved {len(all_docs)} documents from index")
            return all_docs
        except Exception as e:
            print(f"❌ Error getting all documents: {e}")
            import traceback
            traceback.print_exc()
            return []
        
    def _perform_regex_search(self):
        """Perform regular expression search - COMPLETE FIXED VERSION"""
        pattern = self.search_var.get().strip()
        if not pattern:
            messagebox.showwarning("Warning", "🔍 Please enter a regular expression pattern")
            return
    
        # Test if pattern is valid
        try:
            compiled_pattern = re.compile(pattern, re.IGNORECASE)
            print(f"✅ Regex pattern compiled: '{pattern}'")
        except re.error as e:
            messagebox.showerror("Regex Error", f"❌ Invalid regular expression: {e}")
            return
    
        self.status_var.set(f"🔍 Regex search: '{pattern}'")
        print(f"🔍 Starting regex search for pattern: '{pattern}'")
    
        try:    
            # Get all indexed documents
            print("📁 Getting all documents for regex search...")
            all_docs = self._get_all_indexed_documents()
        
            if not all_docs:
                messagebox.showwarning("No Data", "❌ No documents in index. Please scan files first.")
                return
        
            print(f"📊 Searching through {len(all_docs)} documents...")
            regex_results = []
            match_count = 0
        
            for i, doc in enumerate(all_docs):
                # Combine content and OCR text
                content = doc.get('content', '')
                ocr_text = doc.get('ocr_text', '')
                filename = doc.get('filename', '')
                combined_text = (content + ' ' + ocr_text).strip()
            
                # Search in combined text
                text_match = compiled_pattern.search(combined_text)
                # Search in filename
                filename_match = compiled_pattern.search(filename)
            
                if text_match or filename_match:
                    regex_results.append(doc)
                    match_count += 1
                
                    # Log first 10 matches
                    if match_count <= 10:
                        if text_match:
                            print(f"   ✅ Match {match_count}: {filename} (content)")
                        else:
                            print(f"   ✅ Match {match_count}: {filename} (filename)")
            
                # Progress update every 100 files
                if (i + 1) % 100 == 0:
                    print(f"   🔍 Processed {i + 1}/{len(all_docs)} files...")
        
            print(f"🎯 Regex search completed: {len(regex_results)} matches found")
            self._process_search_results(regex_results, f"Regex: '{pattern}'")
            
        except Exception as e:
            error_msg = f"Regex search failed: {e}"
            print(error_msg)
            import traceback
            traceback.print_exc()
            self.status_var.set("❌ Regex search error")
            messagebox.showerror("Error", f"❌ {error_msg}")
    
    def _perform_batch_search(self):
        """Perform batch search with multiple keywords - FIXED VERSION"""
        batch_text = self.batch_text.get('1.0', tk.END).strip()
    
        # Remove the placeholder text if present
        if batch_text.startswith("Enter multiple keywords"):
            lines = batch_text.split('\n')[1:]  # Skip first line
            batch_text = '\n'.join(lines).strip()
    
        if not batch_text:
            messagebox.showwarning("Warning", "🔍 Please enter multiple keywords (one per line)")
            return
    
        keywords = [line.strip() for line in batch_text.split('\n') if line.strip()]
    
        if not keywords:
            messagebox.showwarning("Warning", "🔍 Please enter valid keywords")
            return
    
        print(f"📋 Batch search with {len(keywords)} keywords: {keywords}")
        self.status_var.set(f"🔍 Batch search: {len(keywords)} keywords")
    
        try:
            all_results = []
            found_files = set()
        
            for keyword in keywords:
                print(f"   🔍 Searching for: '{keyword}'")
                results = self.scanner.indexer.search(keyword)
                print(f"   ✅ Found {len(results)} results for '{keyword}'")
            
                for result in results:
                    # Mark which keyword matched
                    result['matched_keyword'] = keyword
                    file_path = result['path']
                
                    if file_path not in found_files:
                        found_files.add(file_path)
                        all_results.append(result)
                        if len(all_results) <= 5:
                            print(f"      📄 {result.get('filename')}")
        
            print(f"🎯 Total unique files matched: {len(all_results)}")
        
            # Process batch results with special handling
            self._process_batch_search_results(all_results, f"Batch: {len(keywords)} keywords")
            
        except Exception as e:
            error_msg = f"Batch search failed: {e}"
            print(error_msg)
            import traceback
            traceback.print_exc()
            self.status_var.set("❌ Batch search error")
            messagebox.showerror("Error", f"❌ {error_msg}")
    
    def _process_search_results(self, results, search_info):
        """Process and display search results - FIXED VERSION"""
        print(f"🔄 Processing {len(results)} results for {search_info}")
    
        # Clear previous results
        self.clear_results()
    
        # Store all results for filtering
        self.all_search_results = results
    
        # Add new results
        if results:
            print(f"📝 Adding {len(results)} results to GUI...")
            for i, result in enumerate(results):
                self._add_result_to_tree(result)
            
                # Debug: Show first 3 results being added
                if i < 3:
                    print(f"   {i+1}. Adding: {result.get('filename')}")
        
            self.results_count = len(results)
            self.filtered_count = len(results)
            self.status_var.set(f"✅ Found {len(results)} results for {search_info}")
            self.stats_var.set(f"Files scanned: {self.scanned_files} | Results: {self.results_count} | Filtered: {self.filtered_count}")
            print(f"✅ Displayed {len(results)} results in GUI")
        
            # Force GUI update
            self.root.update()
        else:
            self.status_var.set(f"❌ No results found for {search_info}")
            self.results_tree.insert("", "end", values=(
                "No results found", "", "0", "None", "❌", "N/A", "N/A"
            ))
            print("❌ No results found for the search query")
    
    def _process_batch_search_results(self, results, search_info):
        """Process batch search results with keyword tracking"""
        print(f"🔄 Processing {len(results)} batch results for {search_info}")
    
        # Clear previous results
        self.clear_results()
    
        # Store all results for filtering
        self.all_search_results = results
    
        # Group by file to show all matched keywords
        file_keywords = {}
        for result in results:
            file_path = result['path']
            keyword = result.get('matched_keyword', 'Unknown')
            if file_path not in file_keywords:
                file_keywords[file_path] = []
            file_keywords[file_path].append(keyword)
    
        # Add results to GUI
        if results:
            print(f"📝 Adding {len(results)} batch results to GUI...")
            for result in results:
                file_path = result['path']
                matched_keywords = file_keywords[file_path]
            
                # Add keyword info to result for display
                result['matched_keywords'] = matched_keywords
                self._add_result_to_tree(result)
        
            self.results_count = len(results)
            self.filtered_count = len(results)
            self.status_var.set(f"✅ Found {len(results)} results for {search_info}")
            self.stats_var.set(f"Files scanned: {self.scanned_files} | Results: {self.results_count} | Filtered: {self.filtered_count}")
            print(f"✅ Displayed {len(results)} batch results in GUI")
        else:
            self.status_var.set(f"❌ No results found for {search_info}")
            self.results_tree.insert("", "end", values=(
                "No results found", "", "0", "None", "❌", "N/A", "N/A"
            ))

    def _add_result_to_tree(self, result):
        """Add a single result to the results tree - FIXED VERSION"""
        try:
            # Combine content and OCR text
            content = result.get('content', '')
            ocr_text = result.get('ocr_text', '')
            combined_text = (content + ' ' + ocr_text).strip()
        
            # Get current search query for match counting
            current_query = self.search_var.get().strip()
        
            # Calculate match count based on search type
            match_count = 0
            suspicious_text = "None"
        
            # Handle different search types
            if self.search_type_var.get() == "Regex Search":
                # For regex, we can't easily count matches, show 1 for presence
                match_count = 1 if combined_text else 0
                suspicious_text = "Regex match"
            
            elif self.search_type_var.get() == "Batch Search":
                # For batch search, show matched keywords
                if 'matched_keywords' in result:
                    match_count = len(result['matched_keywords'])
                    suspicious_text = f"Keywords: {', '.join(result['matched_keywords'])}"
                elif 'matched_keyword' in result:
                    match_count = 1
                    suspicious_text = f"Keyword: {result['matched_keyword']}"
                else:
                    match_count = 1
                    suspicious_text = "Batch match"
                
            else:  # Basic Search
                # Count actual occurrences
                if current_query and combined_text:
                    match_count = combined_text.lower().count(current_query.lower())
                suspicious_findings = self.suspicious_detector.detect_suspicious_words(combined_text)
                suspicious_text = ", ".join([
                    f"{cat}: {', '.join(words)}" 
                    for cat, words in suspicious_findings.items()
                ]) if suspicious_findings else "None"
        
            # Get file info for size and date
            file_path = result.get('path', '')
            file_size = "N/A"
            modified_date = "N/A"
        
            try:
                if os.path.exists(file_path):
                    stat = os.stat(file_path)
                    file_size = self._format_file_size(stat.st_size)
                    modified_date = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
            except:
                pass
        
            # Determine file type with emoji
            file_ext = result.get('filetype', '').lower()
            has_ocr = result.get('has_ocr', False)
            file_type = self._get_file_type_emoji(file_ext, has_ocr)
        
            # Insert into treeview
            self.results_tree.insert("", "end", values=(
                result.get('filename', 'Unknown'),
                result.get('path', 'Unknown'),
                match_count,
                suspicious_text,
                file_type,
                file_size,
                modified_date
            ))
        
        except Exception as e:
            print(f"❌ Error adding result to tree: {e}")
            # Add basic info even if there's an error
            self.results_tree.insert("", "end", values=(
                result.get('filename', 'Error'),
                result.get('path', 'Error'),
                "0", "Error", "❌", "N/A", "N/A"
            ))
    
    def _get_file_type_emoji(self, file_ext, has_ocr):
        """Get file type with emoji"""
        if has_ocr:
            return "🖼️ Image (OCR)"
        elif file_ext in ['.exe', '.dll', '.msi', '.com', '.scr']:
            return "⚙️ Executable"
        elif file_ext in ['.bat', '.cmd', '.ps1']:
            return "⚙️ Script"
        elif file_ext in ['.pdf']:
            return "📄 PDF"
        elif file_ext in ['.doc', '.docx', '.rtf', '.odt']:
            return "📄 Word"
        elif file_ext in ['.xls', '.xlsx', '.ods']:
            return "📊 Excel"
        elif file_ext in ['.ppt', '.pptx', '.odp']:
            return "📊 PowerPoint"
        elif file_ext in ['.py']:
            return "💻 Python"
        elif file_ext in ['.java']:
            return "💻 Java"
        elif file_ext in ['.cpp', '.c', '.h']:
            return "💻 C/C++"
        elif file_ext in ['.js']:
            return "💻 JavaScript"
        elif file_ext in ['.html', '.htm']:
            return "🌐 HTML"
        elif file_ext in ['.css']:
            return "🎨 CSS"
        elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp']:
            return "🖼️ Image"
        elif file_ext in ['.zip', '.rar', '.7z', '.tar', '.gz']:
            return "📦 Archive"
        elif file_ext in ['.mp3', '.wav', '.flac', '.aac']:
            return "🎵 Audio"
        elif file_ext in ['.mp4', '.avi', '.mkv', '.mov', '.wmv']:
            return "🎥 Video"
        elif file_ext in ['.txt', '.log']:
            return "📝 Text"
        elif file_ext in ['.md']:
            return "📖 Markdown"
        elif file_ext in ['.xml', '.json', '.yaml', '.yml']:
            return "📋 Data"
        elif file_ext in ['.sql']:
            return "🗃️ SQL"
        elif file_ext in ['.ini', '.cfg', '.conf']:
            return "⚙️ Config"
        elif not file_ext:
            return "📄 File"
        else:
            return f"📄 {file_ext.upper()}"
    
    def _format_file_size(self, size_bytes):
        """Format file size in human-readable format"""
        if size_bytes == 0:
            return "0 B"
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names)-1:
            size_bytes /= 1024.0
            i += 1
        return f"{size_bytes:.1f} {size_names[i]}"
    
    def apply_filters(self):
        """Apply advanced filters to current results"""
        if not self.all_search_results:
            messagebox.showwarning("Warning", "❌ No search results to filter")
            return
        
        filtered_results = self.all_search_results.copy()
        
        # File Type Filter
        file_type_filter = self.file_type_var.get()
        if file_type_filter != "all":
            filtered_results = [r for r in filtered_results if self._matches_file_type(r, file_type_filter)]
        
        # Date Filter
        date_filter = self.date_filter_var.get()
        if date_filter != "anytime":
            filtered_results = [r for r in filtered_results if self._matches_date_filter(r, date_filter)]
        
        # Size Filter
        size_filter = self.size_filter_var.get()
        if size_filter != "any":
            filtered_results = [r for r in filtered_results if self._matches_size_filter(r, size_filter)]
        
        # Update display
        self.clear_results()
        for result in filtered_results:
            self._add_result_to_tree(result)
        
        self.filtered_count = len(filtered_results)
        self.status_var.set(f"✅ Applied filters: {len(filtered_results)} results")
        self.stats_var.set(f"Files scanned: {self.scanned_files} | Results: {self.results_count} | Filtered: {self.filtered_count}")
    
    def _matches_file_type(self, result, file_type):
        """Check if result matches file type filter"""
        file_ext = result.get('filetype', '').lower()
        has_ocr = result.get('has_ocr', False)
        
        type_categories = {
            'executable': ['.exe', '.dll', '.msi', '.com', '.scr', '.bat', '.cmd'],
            'document': ['.pdf', '.doc', '.docx', '.rtf', '.odt', '.xls', '.xlsx', '.ppt', '.pptx'],
            'image': ['.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.webp'],
            'code': ['.py', '.java', '.cpp', '.c', '.h', '.js', '.html', '.css', '.php', '.sql'],
            'archive': ['.zip', '.rar', '.7z', '.tar', '.gz'],
            'audio': ['.mp3', '.wav', '.flac', '.aac'],
            'video': ['.mp4', '.avi', '.mkv', '.mov', '.wmv'],
            'text': ['.txt', '.log', '.md'],
            'config': ['.ini', '.cfg', '.conf', '.xml', '.json', '.yaml', '.yml']
        }
        
        if file_type in type_categories:
            return any(file_ext == ext for ext in type_categories[file_type]) or has_ocr
        return True
    
    def _matches_date_filter(self, result, date_filter):
        """Check if result matches date filter"""
        file_path = result.get('path', '')
        if not os.path.exists(file_path):
            return False
        
        try:
            stat = os.stat(file_path)
            file_time = datetime.fromtimestamp(stat.st_mtime)
            now = datetime.now()
            
            if date_filter == "last 24 hours":
                return (now - file_time) <= timedelta(hours=24)
            elif date_filter == "last 7 days":
                return (now - file_time) <= timedelta(days=7)
            elif date_filter == "last 30 days":
                return (now - file_time) <= timedelta(days=30)
            elif date_filter == "last year":
                return (now - file_time) <= timedelta(days=365)
            elif date_filter == "custom":
                try:
                    start_date = datetime.strptime(self.start_date_var.get(), "%Y-%m-%d")
                    end_date = datetime.strptime(self.end_date_var.get(), "%Y-%m-%d")
                    return start_date <= file_time <= end_date
                except:
                    return True
        except:
            return False
        
        return True
    
    def _matches_size_filter(self, result, size_filter):
        """Check if result matches size filter"""
        file_path = result.get('path', '')
        if not os.path.exists(file_path):
            return False
        
        try:
            file_size = os.path.getsize(file_path)
            
            if size_filter == "< 1 MB":
                return file_size < 1024 * 1024
            elif size_filter == "1-10 MB":
                return 1024 * 1024 <= file_size < 10 * 1024 * 1024
            elif size_filter == "10-100 MB":
                return 10 * 1024 * 1024 <= file_size < 100 * 1024 * 1024
            elif size_filter == "> 100 MB":
                return file_size >= 100 * 1024 * 1024
        except:
            return False
        
        return True
    
    def clear_filters(self):
        """Clear all filters and show original results"""
        self.file_type_var.set("all")
        self.date_filter_var.set("anytime")
        self.size_filter_var.set("any")
        self.start_date_entry.grid_remove()
        self.end_date_entry.grid_remove()
        
        if self.all_search_results:
            self.clear_results()
            for result in self.all_search_results:
                self._add_result_to_tree(result)
            self.filtered_count = len(self.all_search_results)
            self.stats_var.set(f"Files scanned: {self.scanned_files} | Results: {self.results_count} | Filtered: {self.filtered_count}")
            self.status_var.set("✅ Filters cleared")
    
    def clear_results(self):
        """Clear all search results"""
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        self.results_count = 0
        self.filtered_count = 0
        self.status_var.set("🗑️ Results cleared")
        self.stats_var.set(f"Files scanned: {self.scanned_files} | Results: {self.results_count} | Filtered: {self.filtered_count}")
    
    def export_results(self):
        """Export search results to CSV"""
        import csv
        from tkinter import filedialog
        from datetime import datetime
        
        if not self.results_tree.get_children():
            messagebox.showwarning("Warning", "❌ No results to export")
            return
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        default_filename = f"advanced_forensic_search_results_{timestamp}.csv"
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=default_filename
        )
        
        if filename:
            try:
                with open(filename, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.writer(file)
                    # Write header
                    writer.writerow(['File', 'Path', 'Matches', 'Suspicious Words', 'File Type', 'Size', 'Modified Date', 'Export Date'])
                    
                    # Write data
                    for item in self.results_tree.get_children():
                        values = self.results_tree.item(item)['values']
                        writer.writerow(values + [datetime.now().strftime("%Y-%m-%d %H:%M:%S")])
                
                messagebox.showinfo("Export Complete", f"✅ Results exported to:\n{filename}")
                self.status_var.set(f"💾 Exported {self.filtered_count} results to CSV")
                
            except Exception as e:
                messagebox.showerror("Export Error", f"❌ Failed to export: {str(e)}")

if __name__ == "__main__":
    try:
        root = tk.Tk()
        app = ForensicTool(root)
        root.mainloop()
    except Exception as e:
        print(f"Application failed to start: {e}")
        print(traceback.format_exc())
        input("Press Enter to exit...")