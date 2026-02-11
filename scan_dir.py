import os
import time
from datetime import datetime

# ==========================================
# CONFIGURATION
# ==========================================
TARGET_DIR = "/home/gyanendra/Desktop/ABC/"

# Stop descending after this level of depth
MAX_DEPTH = 3

# Max files to list per folder (prevents flooding screen)
MAX_FILES_PER_DIR = 10

# Folders to completely ignore
IGNORE_DIRS = {
    '.git', '__pycache__', 'node_modules', 'venv', '.idea', '.vscode', 'build', 'dist'
}

# Only list files with these extensions? (Set to None to list ALL files)
# Example: {'.py', '.txt', '.md', '.csv', '.json'}
IMPORTANT_EXTENSIONS = None 

# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_readable_size(size_in_bytes):
    """Converts bytes to human readable string (KB, MB, GB)."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size_in_bytes < 1024.0:
            return f"{size_in_bytes:.2f} {unit}"
        size_in_bytes /= 1024.0
    return f"{size_in_bytes:.2f} PB"

def get_file_details(filepath):
    """Returns a formatted string of file details."""
    try:
        stats = os.stat(filepath)
        size = get_readable_size(stats.st_size)
        mod_time = datetime.fromtimestamp(stats.st_mtime).strftime('%Y-%m-%d %H:%M')
        return f"[{size} | {mod_time}]"
    except Exception:
        return "[Error getting details]"

def print_tree(directory, prefix='', depth=0):
    """Recursive function to print the tree structure."""
    
    # Check depth limit
    if depth > MAX_DEPTH:
        print(f"{prefix}└── ... (Max depth reached)")
        return

    # Get entries from directory
    try:
        entries = os.listdir(directory)
    except PermissionError:
        print(f"{prefix}└── [Permission Denied]")
        return
    except FileNotFoundError:
        print(f"Error: Directory '{directory}' not found.")
        return

    # Filter and Sort: Directories first, then files
    dirs = []
    files = []
    
    for entry in entries:
        full_path = os.path.join(directory, entry)
        
        # Skip ignored directories and hidden files
        if entry in IGNORE_DIRS or entry.startswith('.'):
            continue
            
        if os.path.isdir(full_path):
            dirs.append(entry)
        else:
            # Check extension filter
            if IMPORTANT_EXTENSIONS is None:
                files.append(entry)
            else:
                _, ext = os.path.splitext(entry)
                if ext in IMPORTANT_EXTENSIONS:
                    files.append(entry)

    dirs.sort()
    files.sort()

    # Combine dirs and files for processing
    all_entries = dirs + files
    count = len(all_entries)

    # Process Directories
    for i, d in enumerate(dirs):
        is_last_entry = (i == count - 1)
        connector = "└── " if is_last_entry and not files else "├── "
        
        print(f"{prefix}{connector}{d}/")
        
        # Calculate new prefix for recursion
        new_prefix = prefix + ("    " if is_last_entry and not files else "│   ")
        print_tree(os.path.join(directory, d), new_prefix, depth + 1)

    # Process Files
    files_shown = 0
    for i, f in enumerate(files):
        # Truncation logic for too many files
        if files_shown >= MAX_FILES_PER_DIR:
            remaining = len(files) - files_shown
            connector = "└── " 
            print(f"{prefix}{connector}... ({remaining} more files)")
            break

        is_last_entry = (i == len(files) - 1)
        connector = "└── " if is_last_entry else "├── "
        
        full_path = os.path.join(directory, f)
        details = get_file_details(full_path)
        
        print(f"{prefix}{connector}{f}  {details}")
        files_shown += 1

# ==========================================
# EXECUTION
# ==========================================

if __name__ == "__main__":
    print(f"Directory Structure for: {TARGET_DIR}")
    print("=" * 60)
    
    if os.path.exists(TARGET_DIR):
        print_tree(TARGET_DIR)
    else:
        print(f"❌ The path {TARGET_DIR} does not exist.")