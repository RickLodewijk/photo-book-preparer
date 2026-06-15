# -*- coding: utf-8 -*-
"""
Photo Sorter & Preparer for Photo Books

This script scans a source directory for images, extracts their original creation 
date (via EXIF or file metadata), sorts them chronologically, rotates landscape 
images to portrait, and saves them sequentially. It also generates a text file 
containing all sorted dates for easy reference.
"""

import os
import argparse
from datetime import datetime
from PIL import Image, ImageOps
from PIL.ExifTags import TAGS

def get_photo_date_and_text(file_path):
    """
    Extracts the original creation date from EXIF data or file metadata.
    Returns a sorting string and a human-readable date string (in English).
    """
    months_en = {
        1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
        7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
    }
    try:
        with Image.open(file_path) as img:
            exif = img._getexif()
            if exif:
                for tag, value in exif.items():
                    if TAGS.get(tag, tag) == 'DateTimeOriginal':
                        date_part = value.split(' ')[0]
                        year, month, day = map(int, date_part.split(':'))
                        return value, f"{day} {months_en[month]} {year}"
    except Exception:
        pass

    try:
        timestamp = os.path.getmtime(file_path)
        dt = datetime.fromtimestamp(timestamp)
        return dt.strftime('%Y:%m:%d %H:%M:%S'), f"{dt.day} {months_en[dt.month]} {dt.year}"
    except Exception:
        return os.path.basename(file_path), ""

def sort_and_prepare_photos(source_dir, target_dir):
    """
    Scans the source directory, sorts images chronologically, 
    rotates landscape images to portrait, and saves them sequentially.
    """
    supported_formats = ('.jpg', '.jpeg', '.png', '.webp')
    all_photos = []
    
    if not os.path.exists(target_dir):
        os.makedirs(target_dir)
        
    print(f"Scanning for photos in: {source_dir}...")
    for root, _, files in os.walk(source_dir):
        for file in files:
            if file.lower().endswith(supported_formats):
                full_path = os.path.join(root, file)
                sort_date, readable_date = get_photo_date_and_text(full_path)
                all_photos.append({
                    'old_path': full_path,
                    'sort_value': sort_date,
                    'date_text': readable_date
                })
                
    if not all_photos:
        print("No photos found!")
        return
        
    # Sort chronologically
    all_photos.sort(key=lambda x: x['sort_value'])
    
    manifest_path = os.path.join(target_dir, "00_DATE_LIST.txt")
    
    print(f"Processing and adjusting photos to: {target_dir}...")
    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write("DATE LIST FOR YOUR PHOTO BOOK:\n")
        f.write("==================================================================\n\n")
        
        for index, photo in enumerate(all_photos, start=1):
            new_name = f"photo_{index:03d}.jpg"
            new_path = os.path.join(target_dir, new_name)
            
            try:
                with Image.open(photo['old_path']) as img:
                    img = ImageOps.exif_transpose(img)
                    if img.mode != 'RGB':
                        img = img.convert('RGB')
                    
                    # Automatically rotate landscape photos 90 degrees for portrait book
                    if img.size[0] > img.size[1]:
                        img = img.rotate(90, expand=True)
                        
                    img.save(new_path, "JPEG", quality=95)
                    
                f.write(f"Page {index} ({new_name}): {photo['date_text']}\n")
                print(f"Processed photo {index}/{len(all_photos)}.")
            except Exception as e:
                print(f"Error processing {photo['old_path']}: {e}")
                
    print(f"\nDone! All photos are successfully processed and numbered in: {target_dir}")
    print(f"Open 00_DATE_LIST.txt in that folder to view the chronological dates.")

if __name__ == '__main__':
    # Default paths (update these or pass them via command line)
    DEFAULT_SOURCE = "SOURCE_FOLDER_PATH"  # Replace with your actual source folder path
    DEFAULT_OUTPUT = "OUTPUT_FOLDER_PATH"  # Replace with your actual output folder path

    parser = argparse.ArgumentParser(description="Sort and rotate photos chronologically for a photo book.")
    parser.add_argument('--src', type=str, default=DEFAULT_SOURCE, help="The main folder containing the photos to sort")
    parser.add_argument('--out', type=str, default=DEFAULT_OUTPUT, help="The target folder for the processed photos")
    
    args = parser.parse_args()
    sort_and_prepare_photos(args.src, args.out)