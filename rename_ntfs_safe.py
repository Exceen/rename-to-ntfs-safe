#!/usr/bin/env python3
"""
Script to rename files in a directory by replacing NTFS-illegal characters with underscores.
NTFS-illegal characters: < > : " / \ | ? *
"""

import os
import sys
import re
from pathlib import Path


def is_ntfs_safe(filename):
    """Check if filename contains NTFS-illegal characters or invalid spacing/periods."""
    illegal_chars = r'[<>:"/\\|?*]'
    # Check for illegal characters
    if re.search(illegal_chars, filename):
        return False
    # Check for leading/trailing spaces or trailing periods
    if filename != filename.lstrip(' ').rstrip(' .'):
        return False
    return True


def make_ntfs_safe(filename):
    """
    Replace NTFS-illegal characters with underscores and remove trailing spaces/periods.
    NTFS restrictions:
    - Illegal characters: < > : " / \ | ? *
    - Cannot end with space or period
    - Cannot start with space
    """
    illegal_chars = r'[<>:"/\\|?*]'
    safe_name = re.sub(illegal_chars, '_', filename)

    # Remove leading spaces
    safe_name = safe_name.lstrip(' ')

    # Remove trailing spaces and periods
    safe_name = safe_name.rstrip(' .')

    # If the name becomes empty after stripping, use a default name
    if not safe_name:
        safe_name = 'unnamed'

    return safe_name


def rename_files_in_directory(directory_path):
    """
    Iterate through all files in directory and rename those with NTFS-illegal characters.

    Args:
        directory_path: Path to the directory to process
    """
    directory = Path(directory_path)

    if not directory.exists():
        print(f"Error: Directory '{directory_path}' does not exist.")
        return

    if not directory.is_dir():
        print(f"Error: '{directory_path}' is not a directory.")
        return

    renamed_count = 0
    error_count = 0

    # Walk through directory recursively
    for root, dirs, files in os.walk(directory):
        root_path = Path(root)

        # Process files
        for filename in files:
            if not is_ntfs_safe(filename):
                old_path = root_path / filename
                new_filename = make_ntfs_safe(filename)
                new_path = root_path / new_filename

                # Handle potential conflicts
                if new_path.exists():
                    base, ext = os.path.splitext(new_filename)
                    counter = 1
                    while new_path.exists():
                        new_filename = f"{base}_{counter}{ext}"
                        new_path = root_path / new_filename
                        counter += 1

                try:
                    old_path.rename(new_path)
                    print(f"Renamed: {old_path} -> {new_path}")
                    renamed_count += 1
                except Exception as e:
                    print(f"Error renaming {old_path}: {e}")
                    error_count += 1

        # Process directory names
        for dirname in dirs:
            if not is_ntfs_safe(dirname):
                old_path = root_path / dirname
                new_dirname = make_ntfs_safe(dirname)
                new_path = root_path / new_dirname

                # Handle potential conflicts
                if new_path.exists():
                    counter = 1
                    while new_path.exists():
                        new_dirname = f"{make_ntfs_safe(dirname)}_{counter}"
                        new_path = root_path / new_dirname
                        counter += 1

                try:
                    old_path.rename(new_path)
                    print(f"Renamed directory: {old_path} -> {new_path}")
                    renamed_count += 1
                except Exception as e:
                    print(f"Error renaming directory {old_path}: {e}")
                    error_count += 1

    print(f"\nSummary:")
    print(f"  Files/directories renamed: {renamed_count}")
    print(f"  Errors: {error_count}")


def main():
    if len(sys.argv) != 2:
        print("Usage: python rename_ntfs_safe.py <directory_path>")
        sys.exit(1)

    directory_path = sys.argv[1]
    rename_files_in_directory(directory_path)


if __name__ == "__main__":
    main()
