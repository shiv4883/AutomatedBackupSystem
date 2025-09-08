#!/usr/bin/env python3
"""
Screenshot Backup and Cleanup Tool
Automatically backs up and organizes screenshots from Desktop to Documents/screenshots
"""

import os
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
import datetime
import re
from threading import Thread
import time

class ScreenshotBackupTool:
    def __init__(self, root):
        self.root = root
        self.root.title("Screenshot Backup & Cleanup Tool")
        self.root.geometry("700x500")
        self.root.resizable(True, True)
        
        # Default paths
        self.desktop_path = Path.home() / "Desktop"
        self.backup_path = Path.home() / "Documents" / "screenshots"
        
        # Screenshot patterns (common macOS screenshot naming)
        self.screenshot_patterns = [
            r'Screenshot.*\.png$',
            r'Screen Shot.*\.png$',
            r'CleanShot.*\.png$',
            r'.*screenshot.*\.png$',
        ]
        
        self.running = False
        self.auto_backup_enabled = False
        
        self.setup_ui()
        self.setup_backup_directory()
        
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="Screenshot Backup Tool", 
                               font=("Helvetica", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Source folder selection
        ttk.Label(main_frame, text="Source Folder:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.source_var = tk.StringVar(value=str(self.desktop_path))
        source_entry = ttk.Entry(main_frame, textvariable=self.source_var, width=50)
        source_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(main_frame, text="Browse", 
                  command=self.browse_source).grid(row=1, column=2, padx=(5, 0))
        
        # Destination folder selection
        ttk.Label(main_frame, text="Backup Folder:").grid(row=2, column=0, sticky=tk.W, pady=5)
        self.dest_var = tk.StringVar(value=str(self.backup_path))
        dest_entry = ttk.Entry(main_frame, textvariable=self.dest_var, width=50)
        dest_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=(5, 5))
        ttk.Button(main_frame, text="Browse", 
                  command=self.browse_destination).grid(row=2, column=2, padx=(5, 0))
        
        # Options frame
        options_frame = ttk.LabelFrame(main_frame, text="Options", padding="10")
        options_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        options_frame.columnconfigure(1, weight=1)
        
        # Organize by date option
        self.organize_by_date = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Organize by date (YYYY-MM-DD folders)", 
                       variable=self.organize_by_date).grid(row=0, column=0, sticky=tk.W)
        
        # Delete after backup option
        self.delete_after_backup = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Delete original files after backup", 
                       variable=self.delete_after_backup).grid(row=1, column=0, sticky=tk.W)
        
        # Auto backup option
        self.auto_backup_var = tk.BooleanVar(value=False)
        auto_check = ttk.Checkbutton(options_frame, text="Enable auto-backup (every 5 minutes)", 
                                   variable=self.auto_backup_var,
                                   command=self.toggle_auto_backup)
        auto_check.grid(row=2, column=0, sticky=tk.W)
        
        # Control buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=20)
        
        # Backup button
        self.backup_btn = ttk.Button(button_frame, text="Backup Screenshots Now", 
                                   command=self.backup_screenshots, style="Accent.TButton")
        self.backup_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Preview button
        ttk.Button(button_frame, text="Preview Files", 
                  command=self.preview_files).pack(side=tk.LEFT, padx=(0, 10))
        
        # Open backup folder button
        ttk.Button(button_frame, text="Open Backup Folder", 
                  command=self.open_backup_folder).pack(side=tk.LEFT)
        
        # Status frame
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding="10")
        status_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        status_frame.columnconfigure(0, weight=1)
        status_frame.rowconfigure(0, weight=1)
        
        # Log text area
        self.log_text = tk.Text(status_frame, height=10, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(status_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # Initial log message
        self.log_message("Screenshot Backup Tool initialized")
        self.log_message(f"Source: {self.desktop_path}")
        self.log_message(f"Backup: {self.backup_path}")
        
    def browse_source(self):
        folder = filedialog.askdirectory(title="Select Source Folder")
        if folder:
            self.source_var.set(folder)
            self.desktop_path = Path(folder)
            self.log_message(f"Source folder changed to: {folder}")
    
    def browse_destination(self):
        folder = filedialog.askdirectory(title="Select Backup Folder")
        if folder:
            self.dest_var.set(folder)
            self.backup_path = Path(folder)
            self.log_message(f"Backup folder changed to: {folder}")
            self.setup_backup_directory()
    
    def setup_backup_directory(self):
        """Create backup directory if it doesn't exist"""
        try:
            self.backup_path.mkdir(parents=True, exist_ok=True)
            self.log_message(f"Backup directory ready: {self.backup_path}")
        except Exception as e:
            self.log_message(f"Error creating backup directory: {e}")
    
    def is_screenshot(self, filename):
        """Check if file matches screenshot patterns"""
        for pattern in self.screenshot_patterns:
            if re.match(pattern, filename, re.IGNORECASE):
                return True
        return False
    
    def get_screenshot_files(self):
        """Get list of screenshot files from source directory"""
        screenshots = []
        try:
            for file_path in self.desktop_path.iterdir():
                if file_path.is_file() and self.is_screenshot(file_path.name):
                    screenshots.append(file_path)
        except Exception as e:
            self.log_message(f"Error scanning source directory: {e}")
        return screenshots
    
    def get_backup_folder(self, file_path):
        """Get backup folder path based on organization settings"""
        if self.organize_by_date.get():
            # Get file creation date
            creation_time = datetime.datetime.fromtimestamp(file_path.stat().st_ctime)
            date_folder = creation_time.strftime("%Y-%m-%d")
            return self.backup_path / date_folder
        else:
            return self.backup_path
    
    def backup_screenshots(self):
        """Backup screenshots in a separate thread"""
        if self.running:
            return
            
        thread = Thread(target=self._backup_screenshots_worker)
        thread.daemon = True
        thread.start()
    
    def _backup_screenshots_worker(self):
        """Worker method for backing up screenshots"""
        self.running = True
        self.progress.start()
        self.backup_btn.config(state='disabled')
        
        try:
            screenshots = self.get_screenshot_files()
            
            if not screenshots:
                self.log_message("No screenshots found in source directory")
                return
            
            self.log_message(f"Found {len(screenshots)} screenshot(s) to backup")
            backed_up = 0
            
            for screenshot in screenshots:
                try:
                    # Determine backup folder
                    backup_folder = self.get_backup_folder(screenshot)
                    backup_folder.mkdir(parents=True, exist_ok=True)
                    
                    # Create backup path
                    backup_file = backup_folder / screenshot.name
                    
                    # Handle file name conflicts
                    counter = 1
                    original_backup_file = backup_file
                    while backup_file.exists():
                        name_parts = screenshot.stem, counter, screenshot.suffix
                        backup_file = backup_folder / f"{name_parts[0]}_{name_parts[1]}{name_parts[2]}"
                        counter += 1
                    
                    # Copy file
                    shutil.copy2(screenshot, backup_file)
                    self.log_message(f"Backed up: {screenshot.name} → {backup_file}")
                    backed_up += 1
                    
                    # Delete original if option is enabled
                    if self.delete_after_backup.get():
                        screenshot.unlink()
                        self.log_message(f"Deleted original: {screenshot.name}")
                
                except Exception as e:
                    self.log_message(f"Error backing up {screenshot.name}: {e}")
            
            self.log_message(f"Backup completed! {backed_up} file(s) processed")
            
        except Exception as e:
            self.log_message(f"Backup error: {e}")
        finally:
            self.running = False
            self.progress.stop()
            self.backup_btn.config(state='normal')
    
    def preview_files(self):
        """Preview files that would be backed up"""
        screenshots = self.get_screenshot_files()
        
        if not screenshots:
            messagebox.showinfo("Preview", "No screenshots found in source directory")
            return
        
        preview_text = f"Found {len(screenshots)} screenshot(s):\n\n"
        for screenshot in screenshots[:20]:  # Show first 20
            backup_folder = self.get_backup_folder(screenshot)
            preview_text += f"• {screenshot.name}\n  → {backup_folder}\n\n"
        
        if len(screenshots) > 20:
            preview_text += f"... and {len(screenshots) - 20} more files"
        
        # Create preview window
        preview_window = tk.Toplevel(self.root)
        preview_window.title("File Preview")
        preview_window.geometry("600x400")
        
        text_widget = tk.Text(preview_window, wrap=tk.WORD, padx=10, pady=10)
        scrollbar = ttk.Scrollbar(preview_window, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        text_widget.insert(tk.END, preview_text)
        text_widget.config(state=tk.DISABLED)
    
    def open_backup_folder(self):
        """Open backup folder in Finder"""
        try:
            os.system(f'open "{self.backup_path}"')
        except Exception as e:
            self.log_message(f"Error opening backup folder: {e}")
    
    def toggle_auto_backup(self):
        """Toggle auto backup functionality"""
        if self.auto_backup_var.get():
            self.auto_backup_enabled = True
            self.start_auto_backup()
            self.log_message("Auto-backup enabled (5 minute intervals)")
        else:
            self.auto_backup_enabled = False
            self.log_message("Auto-backup disabled")
    
    def start_auto_backup(self):
        """Start auto backup in background"""
        def auto_backup_worker():
            while self.auto_backup_enabled:
                time.sleep(300)  # Wait 5 minutes
                if self.auto_backup_enabled and not self.running:
                    self.log_message("Auto-backup triggered")
                    self._backup_screenshots_worker()
        
        thread = Thread(target=auto_backup_worker)
        thread.daemon = True
        thread.start()
    
    def log_message(self, message):
        """Add message to log with timestamp"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.root.update_idletasks()

def main():
    root = tk.Tk()
    
    # Set application icon (if available)
    try:
        # For macOS, you might want to add an icon file
        pass
    except:
        pass
    
    app = ScreenshotBackupTool(root)
    
    # Handle window closing
    def on_closing():
        app.auto_backup_enabled = False
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()