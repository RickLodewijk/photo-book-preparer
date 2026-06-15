# -*- coding: utf-8 -*-
"""
Compressed PowerPoint Photo Book Generator

This script scans a source folder for images, determines their capture date using
filename patterns or EXIF metadata, sorts them chronologically, optimizes/compresses 
the images to a standard portrait dimension, and populates a PowerPoint (.pptx) presentation.
Images missing a valid date are automatically isolated into a separate directory for review.
"""

import os
import re
import shutil
import argparse
from datetime import datetime
from PIL import Image, ImageOps
from PIL.ExifTags import TAGS
from pptx import Presentation
from pptx.util import Mm, Pt
from pptx.dml.color import RGBColor

def get_photo_date_and_text(file_path):
    """
    Extracts the photo date. 
    Strategy 1: Search for a date pattern in the filename (e.g., IMG-20250202-WA0062).
    Strategy 2: Fallback to camera EXIF metadata.
    Returns a sorting string and a human-readable English date string.
    """
    months_en = {
        1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
        7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December"
    }
    filename = os.path.basename(file_path)
    
    # Strategy 1: Match date pattern in filename (YYYYMMDD)
    date_match = re.search(r'(20\d{2})(\d{2})(\d{2})', filename)
    if date_match:
        year = int(date_match.group(1))
        month = int(date_match.group(2))
        day = int(date_match.group(3))
        if 1 <= month <= 12 and 1 <= day <= 31:
            sort_value = f"{year}:{month:02d}:{day:02d} 12:00:00"
            return sort_value, f"{day} {months_en[month]} {year}"

    # Strategy 2: Fallback to EXIF metadata
    try:
        with Image.open(file_path) as img:
            exif = img._getexif()
            if exif:
                for tag, value in exif.items():
                    if TAGS.get(tag, tag) == 'DateTimeOriginal':
                        date_part = value.split(' ')[0]
                        year_e, month_e, day_e = map(int, date_part.split(':'))
                        return value, f"{day_e} {months_en[month_e]} {year_e}"
    except Exception:
        pass

    # Return None if no date could be extracted
    return None, None

def process_and_compress_photo(file_path, target_width=216, target_height=303):
    """
    Opens an image, auto-corrects orientation, ensures portrait mode, 
    crops it perfectly to the target aspect ratio, and scales it down to compress file size.
    """
    img = Image.open(file_path)
    img = ImageOps.exif_transpose(img)
    if img.mode != 'RGB':
        img = img.convert('RGB')
    
    # Auto-rotate landscape photos to portrait
    if img.size[0] > img.size[1]:
        img = img.rotate(90, expand=True)
        
    max_height = 1500
    max_width = int(max_height * (target_width / target_height))
    
    cropped_img = ImageOps.fit(img, (max_width, max_height), Image.Resampling.LANCZOS)
    return cropped_img

def create_compressed_pptx_photobook(source_dir, output_pptx, temp_dir, review_dir):
    """
    Main execution pipeline to scan, filter, sort, compress, and compile images into PPTX.
    """
    supported_formats = ('.jpg', '.jpeg', '.png', '.webp')
    all_photos = []
    unidentified_counter = 0

    if not os.path.exists(review_dir):
        os.makedirs(review_dir)

    print("1. Scanning photos and verifying capture dates...")
    for root, _, files in os.walk(source_dir):
        for file in files:
            if file.lower().endswith(supported_formats):
                full_path = os.path.join(root, file)
                sort_date, readable_date = get_photo_date_and_text(full_path)
                
                if sort_date and readable_date:
                    all_photos.append({
                        'path': full_path,
                        'sort_value': sort_date,
                        'date_text': readable_date
                    })
                else:
                    # No date found -> Isolate to the review folder
                    unidentified_counter += 1
                    shutil.copy2(full_path, os.path.join(review_dir, file))

    print(f"--> Found {len(all_photos)} photos with valid dates for the PowerPoint.")
    print(f"--> Isolated {unidentified_counter} photos without dates to: {review_dir}\n")

    if not all_photos:
        print("No photos with a valid date format were found. PowerPoint generation halted.")
        return

    # Sort photos chronologically
    all_photos.sort(key=lambda x: x['sort_value'])

    if not os.path.exists(temp_dir):
        os.makedirs(temp_dir)

    # Initialize PowerPoint Presentation
    prs = Presentation()
    prs.slide_width = Mm(216)
    prs.slide_height = Mm(303)
    blank_layout = prs.slide_layouts[6] # Blank slide layout

    print(f"2. Building PowerPoint presentation (Total: {len(all_photos)} pages)...")
    for index, photo in enumerate(all_photos, start=1):
        try:
            slide = prs.slides.add_slide(blank_layout)
            
            # Process and save a compressed temporary version of the image
            compressed_img = process_and_compress_photo(photo['path'], 216, 303)
            temp_path = os.path.join(temp_dir, f"pptx_comp_{index}.jpg")
            compressed_img.save(temp_path, "JPEG", quality=85)
            
            # Add full-page background image
            slide.shapes.add_picture(temp_path, Mm(0), Mm(0), width=Mm(216), height=Mm(303))
            
            # Add text box overlay for the date
            tx_box = slide.shapes.add_textbox(Mm(15), Mm(270), Mm(186), Mm(20))
            tf = tx_box.text_frame
            tf.word_wrap = True
            
            p = tf.paragraphs[0]
            p.text = photo['date_text']
            p.alignment = 1 # Center alignment
            
            p.font.name = 'Arial'
            p.font.size = Pt(16)
            p.font.bold = True
            p.font.color.rgb = RGBColor(255, 255, 255) # White text
            
            print(f"[{index}/{len(all_photos)}] Added page for: {photo['date_text']}")
        except Exception as e:
            print(f"Error handling photo at index {index}: {e}")

    # Save presentation
    prs.save(output_pptx)
    print(f"\nSuccess! Your organized PowerPoint presentation is ready at: {output_pptx}")
    if unidentified_counter > 0:
        print(f"Reminder: Please review the {unidentified_counter} undated photos in '{review_dir}'!")

if __name__ == '__main__':
    # Default pipeline paths (Cleaned and anonymized for GitHub)
    DEFAULT_SOURCE = "./source_images"
    DEFAULT_OUTPUT_PPTX = "./output_presentation.pptx"
    DEFAULT_TEMP = "./temp_pptx"
    DEFAULT_REVIEW = "manual_review_needed"

    parser = argparse.ArgumentParser(description="Generate a sorted, optimized portrait photo book in PowerPoint format.")
    parser.add_argument('--src', type=str, default=DEFAULT_SOURCE, help="Main directory with source images")
    parser.add_argument('--out', type=str, default=DEFAULT_OUTPUT_PPTX, help="Target path for output .pptx file")
    parser.add_argument('--temp', type=str, default=DEFAULT_TEMP, help="Directory for temporary compressed images")
    parser.add_argument('--review', type=str, default=DEFAULT_REVIEW, help="Directory to move undated images into")
    
    args = parser.parse_args()
    
    create_compressed_pptx_photobook(args.src, args.out, args.temp, args.review)